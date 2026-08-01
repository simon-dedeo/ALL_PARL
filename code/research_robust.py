#!/usr/bin/env python3
"""Research-grade N/T/R sensitivity analysis.

Primary estimand: the slope of R on N for the substantive, non-chair speech
sequence, compared with an order-shuffled null within sitting day.  The script
also reports the all-role sequence, an era-local estimate, and sequence-aware
moving-block bootstrap intervals.  It deliberately keeps the full-context and
era-local estimands separate: neither should be silently substituted for the
other.

The bootstrap resamples blocks wholly inside each era and recomputes N/T/R.  It
therefore estimates uncertainty for the era-local estimand.  The permutation
null estimates the full-sequence estimand after destroying within-day order.
"""
import argparse
import csv
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

BASE = os.path.expanduser("~/ALL_PARL")
sys.path.insert(0, os.path.join(BASE, "code"))
from ntr import load_theta  # noqa: E402
from era_harmonized import ERAS  # noqa: E402


def ntr_seq(theta, w):
    n, k = theta.shape
    logt = np.log2(theta)
    neg_h = np.einsum("ij,ij->i", theta, logt)
    csum = np.vstack([np.zeros((1, k)), np.cumsum(logt, axis=0)])
    ntr_n = np.full(n, np.nan)
    ntr_t = np.full(n, np.nan)
    if n > w:
        j = np.arange(w, n)
        s = csum[j] - csum[j - w]
        ntr_n[j] = neg_h[j] - np.einsum("ij,ij->i", theta[j], s) / w
        j = np.arange(0, n - w)
        s = csum[j + w + 1] - csum[j + 1]
        ntr_t[j] = neg_h[j] - np.einsum("ij,ij->i", theta[j], s) / w
    return ntr_n, ntr_t


def slope(n, r, minimum=300):
    ok = np.isfinite(n) & np.isfinite(r)
    if ok.sum() < minimum:
        return np.nan
    return float(np.polyfit(n[ok], r[ok], 1)[0])


def era_labels(years, cc):
    out = np.full(len(years), None, dtype=object)
    for a, b, name in ERAS[cc]:
        out[(years >= a) & (years <= b)] = name
    return out


def load_corpus(cc, minlen):
    cdir, rdir = f"{BASE}/corpora/{cc}", f"{BASE}/results/{cc}"
    lens = np.array([int(x.split(" ", 2)[1])
                     for x in open(f"{cdir}/documents.txt")])
    ids = np.array([x.strip() for x in open(f"{cdir}/speech_ids.txt")])
    theta = load_theta(f"{rdir}/lda/theta.txt")
    groups = np.array([x.strip() for x in open(f"{cdir}/speech_groups.txt")])
    meta = pd.read_csv(
        f"{cdir}/speeches.tsv.gz", sep="\t",
        usecols=["ID", "Date", "Speaker_role"], dtype=str,
        quoting=csv.QUOTE_NONE).set_index("ID").reindex(ids)
    assert len(lens) == len(ids) == len(theta) == len(groups)
    keep = lens >= minlen
    dates = meta["Date"].fillna("").str[:10].to_numpy()
    years = np.array([int(x[:4]) if x[:4].isdigit() else -1 for x in dates])
    chairs = (meta["Speaker_role"] == "Chairperson").to_numpy()
    # Keep the largest chamber, matching the existing project estimand.
    vals, counts = np.unique(groups[keep], return_counts=True)
    main = vals[np.argmax(counts)]
    m = keep & (groups == main)
    return dict(theta=theta[m], groups=groups[m], dates=dates[m], years=years[m],
                chairs=chairs[m], era=era_labels(years[m], cc), main=str(main),
                n_raw=int(len(theta)), n_keep=int(m.sum()),
                chair_share=float(chairs[m].mean()))


def day_permutation(theta, dates, rng):
    # Input is one chamber in chronological order.  Each day's observations are
    # permuted, while the order of days remains fixed.
    keys = dates.astype(str)
    _, starts = np.unique(keys, return_index=True)
    blocks = np.split(np.arange(len(theta)), np.sort(starts)[1:])
    return np.concatenate([rng.permutation(b) for b in blocks])


def full_gamma(theta, dates, era, w):
    n, t = ntr_seq(theta, w)
    out = {}
    for e in pd.unique(era[pd.notna(era)]):
        m = era == e
        out[e] = slope(n[m], (n - t)[m])
    return out


def local_gamma(theta, era, w, chairs=None):
    out = {}
    for e in pd.unique(era[pd.notna(era)]):
        m = era == e
        if chairs is not None:
            m = m & ~chairs
        n, t = ntr_seq(theta[m], w)
        out[e] = slope(n, n - t)
    return out


def bootstrap_local(theta, era, chairs, w, blocklen, nboot, rng):
    draws = {e: [] for e in pd.unique(era[pd.notna(era)])}
    for e in draws:
        # Work on the population being estimated.  Chairs are removed before
        # NTR, so they cannot contaminate the non-chair neighborhood.
        m = (era == e) & (~chairs)
        x = theta[m]
        if len(x) <= w + 100:
            continue
        L = min(blocklen, max(w + 1, len(x) // 3))
        starts = np.arange(0, max(1, len(x) - L + 1))
        nblocks = int(np.ceil(len(x) / L))
        for _ in range(nboot):
            chosen = rng.choice(starts, size=nblocks, replace=True)
            sel = np.concatenate([np.arange(s, min(s + L, len(x))) for s in chosen])
            nb, tb = ntr_seq(x[sel], w)
            draws[e].append(slope(nb, nb - tb))
    return draws


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--minlen", type=int, default=50)
    ap.add_argument("--w", type=int, default=36)
    ap.add_argument("--nperm", type=int, default=500)
    ap.add_argument("--nboot", type=int, default=300)
    ap.add_argument("--blocklen", type=int, default=720)
    ap.add_argument("--seed", type=int, default=20260801)
    ap.add_argument("--outdir", default=None)
    args = ap.parse_args()
    cc = args.cc
    d = load_corpus(cc, args.minlen)
    rng = np.random.default_rng(args.seed)

    theta, dates, era, chairs = d["theta"], d["dates"], d["era"], d["chairs"]
    all_obs = full_gamma(theta, dates, era, args.w)
    nochair_theta, nochair_dates, nochair_era = theta[~chairs], dates[~chairs], era[~chairs]
    nc_obs = full_gamma(nochair_theta, nochair_dates, nochair_era, args.w)
    local_obs = local_gamma(theta, era, args.w, chairs=chairs)

    null = {e: [] for e in nc_obs}
    for _ in range(args.nperm):
        p = day_permutation(nochair_theta, nochair_dates, rng)
        g = full_gamma(nochair_theta[p], nochair_dates[p], nochair_era[p], args.w)
        for e in null:
            null[e].append(g.get(e, np.nan))

    boot = bootstrap_local(theta, era, chairs, args.w, args.blocklen, args.nboot, rng)
    rows = []
    for e in sorted(nc_obs):
        nl = np.asarray(null[e], dtype=float)
        nl = nl[np.isfinite(nl)]
        bs = np.asarray(boot.get(e, []), dtype=float)
        bs = bs[np.isfinite(bs)]
        rows.append({
            "cc": cc, "era": e, "n_all": int((era == e).sum()),
            "n_nonchair": int(((era == e) & ~chairs).sum()),
            "gamma_all_full": all_obs.get(e, np.nan),
            "gamma_nonchair_full": nc_obs.get(e, np.nan),
            "gamma_nonchair_local": local_obs.get(e, np.nan),
            "null_mean_nonchair_full": float(nl.mean()) if len(nl) else np.nan,
            "null_lo": float(np.percentile(nl, 2.5)) if len(nl) else np.nan,
            "null_hi": float(np.percentile(nl, 97.5)) if len(nl) else np.nan,
            "excess_full": nc_obs.get(e, np.nan) - (nl.mean() if len(nl) else np.nan),
            "p_perm_greater": float(((nl >= nc_obs[e]).sum() + 1) / (len(nl) + 1))
                if len(nl) else np.nan,
            "boot_lo_local": float(np.percentile(bs, 2.5)) if len(bs) else np.nan,
            "boot_hi_local": float(np.percentile(bs, 97.5)) if len(bs) else np.nan,
            "n_perm": len(nl), "n_boot": len(bs),
        })

    outdir = args.outdir or f"{BASE}/results/robust"
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, f"{cc}_w{args.w}_h{args.minlen}.tsv")
    pd.DataFrame(rows).to_csv(out, sep="\t", index=False)
    with open(out.replace(".tsv", ".json"), "w") as f:
        json.dump({"created_utc": datetime.now(timezone.utc).isoformat(),
                   "args": vars(args), "dataset": {k: v for k, v in d.items()
                   if k not in ("theta", "groups", "dates", "years", "chairs", "era")}},
                  f, indent=2)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
