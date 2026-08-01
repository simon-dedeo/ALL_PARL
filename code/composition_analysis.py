#!/usr/bin/env python3
"""Descriptive speaker/party decomposition of parliamentary NTR slopes.

This is a composition diagnostic, not a substitute for the sequence-aware
randomization and block bootstrap in research_robust.py.  It computes NTR on
the same largest-chamber, non-chair chronological sequence, then compares the
ordinary era slope with slopes after demeaning N and R within recurring
speakers or parties.  The latter absorb time-invariant level differences among
the observed speakers/parties in an era; they do not identify a causal effect.
"""
import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_robust as rr  # noqa: E402
from ntr import load_theta  # noqa: E402


META_COLUMNS = [
    "ID", "Date", "Speaker_role", "Speaker_ID", "Speaker_name",
    "Speaker_party", "Speaker_party_name", "Party_status",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def usable_label(series):
    x = series.fillna("").astype(str).str.strip()
    return ~x.isin(["", "-", "NA", "N/A", "nan", "None"])


def within_slope(x, y, labels, min_group=5, minimum=300):
    frame = pd.DataFrame({"x": x, "y": y, "label": labels})
    good = np.isfinite(frame.x) & np.isfinite(frame.y) & usable_label(frame.label)
    frame = frame.loc[good]
    sizes = frame.groupby("label", sort=False).size()
    frame = frame[frame.label.isin(sizes[sizes >= min_group].index)]
    if len(frame) < minimum or frame.label.nunique() < 2:
        return np.nan, len(frame), int(frame.label.nunique())
    xr = frame.x - frame.groupby("label", sort=False).x.transform("mean")
    yr = frame.y - frame.groupby("label", sort=False).y.transform("mean")
    denom = float(np.dot(xr, xr))
    value = float(np.dot(xr, yr) / denom) if denom > 0 else np.nan
    return value, len(frame), int(frame.label.nunique())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--base", default=os.environ.get(
        "ALLPARL_BASE", os.path.expanduser("~/ALL_PARL")))
    ap.add_argument("--minlen", type=int, default=50)
    ap.add_argument("--w", type=int, default=36)
    ap.add_argument("--min-group", type=int, default=5)
    ap.add_argument("--outdir", default=None)
    args = ap.parse_args()
    base = os.path.abspath(os.path.expanduser(args.base))
    cdir = os.path.join(base, "corpora", args.cc)
    rdir = os.path.join(base, "results", args.cc)
    metadata_path = os.path.join(cdir, "analysis_metadata.tsv.gz")
    if not os.path.exists(metadata_path):
        metadata_path = os.path.join(cdir, "speeches.tsv.gz")

    docs_path = os.path.join(cdir, "documents.txt")
    ids_path = os.path.join(cdir, "speech_ids.txt")
    groups_path = os.path.join(cdir, "speech_groups.txt")
    theta_path = os.path.join(rdir, "lda", "theta.txt")
    lens = np.array([int(x.split(" ", 2)[1]) for x in open(docs_path)])
    ids = np.array([x.strip() for x in open(ids_path)])
    groups = np.array([x.strip() for x in open(groups_path)])
    theta = load_theta(theta_path)
    meta = pd.read_csv(metadata_path, sep="\t", usecols=META_COLUMNS,
                       dtype=str, quoting=csv.QUOTE_NONE).set_index("ID").reindex(ids)
    if not (len(lens) == len(ids) == len(groups) == len(theta) == len(meta)):
        raise ValueError("documents, IDs, groups, theta, and metadata are misaligned")

    keep = lens >= args.minlen
    vals, counts = np.unique(groups[keep], return_counts=True)
    main_group = vals[np.argmax(counts)]
    chairs = meta.Speaker_role.eq("Chairperson").to_numpy()
    mask = keep & (groups == main_group) & ~chairs
    xmeta = meta.loc[mask].reset_index()
    xtheta = theta[mask]
    years = pd.to_numeric(xmeta.Date.str[:4], errors="coerce").fillna(-1).astype(int).to_numpy()
    eras = rr.era_labels(years, args.cc)
    n, t = rr.ntr_seq(xtheta, args.w)
    r = n - t

    rows = []
    for era in pd.unique(eras[pd.notna(eras)]):
        m = eras == era
        speaker = xmeta.loc[m, "Speaker_ID"].copy()
        missing_speaker = ~usable_label(speaker)
        speaker.loc[missing_speaker] = xmeta.loc[m, "Speaker_name"].loc[missing_speaker]
        party = xmeta.loc[m, "Speaker_party"].copy()
        missing_party = ~usable_label(party)
        party.loc[missing_party] = xmeta.loc[m, "Speaker_party_name"].loc[missing_party]
        sg, sn, ns = within_slope(n[m], r[m], speaker.to_numpy(), args.min_group)
        pg, pn, nparty = within_slope(n[m], r[m], party.to_numpy(), args.min_group)
        valid = np.isfinite(n[m]) & np.isfinite(r[m])
        day_sizes = xmeta.loc[m, "Date"].fillna("").str[:10].value_counts()
        rows.append({
            "cc": args.cc, "era": era, "n_nonchair": int(m.sum()),
            "n_slope": int(valid.sum()), "gamma": rr.slope(n[m], r[m]),
            "gamma_within_speaker": sg, "speaker_n": sn,
            "speaker_groups": ns, "speaker_coverage": sn / max(1, valid.sum()),
            "gamma_within_party": pg, "party_n": pn,
            "party_groups": nparty, "party_coverage": pn / max(1, valid.sum()),
            "n_days": int(len(day_sizes)),
            "median_speeches_per_day": float(day_sizes.median()),
            "singleton_day_share": float((day_sizes == 1).mean()),
            "speech_permutable_share": float(day_sizes[day_sizes > 1].sum() / max(1, m.sum())),
            "mean_novelty": float(np.nanmean(n[m])),
            "mean_resonance": float(np.nanmean(r[m])),
        })

    outdir = args.outdir or os.path.join(base, "results", "composition")
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.join(outdir, f"{args.cc}_w{args.w}_h{args.minlen}_composition")
    pd.DataFrame(rows).to_csv(stem + ".tsv", sep="\t", index=False)
    record = {
        "created_utc": datetime.now(timezone.utc).isoformat(), "args": vars(args),
        "main_group": str(main_group), "script_sha256": sha256(__file__),
        "inputs": {os.path.relpath(p, base): sha256(p) for p in
                   (docs_path, ids_path, groups_path, metadata_path, theta_path)},
        "interpretation": "Descriptive within-era demeaning; not causal inference.",
    }
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"wrote {stem}.tsv")


if __name__ == "__main__":
    main()
