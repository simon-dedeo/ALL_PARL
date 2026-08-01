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
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

BASE = os.environ.get("ALLPARL_BASE", os.path.expanduser("~/ALL_PARL"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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


def load_corpus(cc, minlen, chamber=None):
    cdir, rdir = f"{BASE}/corpora/{cc}", f"{BASE}/results/{cc}"
    lens = np.array([int(x.split(" ", 2)[1])
                     for x in open(f"{cdir}/documents.txt")])
    ids = np.array([x.strip() for x in open(f"{cdir}/speech_ids.txt")])
    theta = load_theta(f"{rdir}/lda/theta.txt")
    groups = np.array([x.strip() for x in open(f"{cdir}/speech_groups.txt")])
    metadata_path = (f"{cdir}/analysis_metadata.tsv.gz"
                     if os.path.exists(f"{cdir}/analysis_metadata.tsv.gz")
                     else f"{cdir}/speeches.tsv.gz")
    meta = pd.read_csv(
        metadata_path, sep="\t",
        usecols=["ID", "Date", "Speaker_role"], dtype=str,
        quoting=csv.QUOTE_NONE).set_index("ID").reindex(ids)
    assert len(lens) == len(ids) == len(theta) == len(groups)
    keep = lens >= minlen
    dates = meta["Date"].fillna("").str[:10].to_numpy()
    years = np.array([int(x[:4]) if x[:4].isdigit() else -1 for x in dates])
    chairs = (meta["Speaker_role"] == "Chairperson").to_numpy()
    # Keep the largest chamber, matching the existing project estimand.
    vals, counts = np.unique(groups[keep], return_counts=True)
    if chamber is None:
        main = vals[np.argmax(counts)]
    else:
        if chamber not in vals:
            raise ValueError(f"{cc}: requested chamber {chamber!r} has no retained speeches")
        main = chamber
    m = keep & (groups == main)
    selected_dates = dates[m]
    dated = selected_dates[selected_dates != ""]
    date_backsteps = int(np.sum(dated[1:] < dated[:-1]))
    if date_backsteps:
        raise ValueError(f"{cc}: selected speech sequence has {date_backsteps} date reversals")
    return dict(theta=theta[m], groups=groups[m], dates=dates[m], years=years[m],
                chairs=chairs[m], era=era_labels(years[m], cc), main=str(main),
                n_raw=int(len(theta)), n_keep=int(m.sum()),
                chair_share=float(chairs[m].mean()),
                missing_date_count=int(np.sum(selected_dates == "")),
                date_backsteps=date_backsteps)


def day_permutation(theta, dates, rng):
    # Input is one chamber in chronological order.  Each day's observations are
    # permuted, while the order of days remains fixed.
    keys = dates.astype(str)
    # Split contiguous runs, rather than assuming np.unique's first occurrence
    # is sufficient if malformed input repeats a date out of order.
    starts = np.flatnonzero(keys[1:] != keys[:-1]) + 1
    blocks = np.split(np.arange(len(theta)), starts)
    return np.concatenate([rng.permutation(b) for b in blocks])


def dayblock_year_permutation(dates, years, rng):
    """Shuffle intact sitting-day blocks within calendar year.

    This preserves within-day speech order and the annual collection of days,
    while destroying slower day-to-day agenda chronology.  Years remain in
    their original order, so the null does not exchange distant regimes.
    """
    order = np.arange(len(dates))
    year_starts = np.flatnonzero(years[1:] != years[:-1]) + 1
    year_runs = np.split(order, year_starts)
    out = []
    for run in year_runs:
        if len(run) == 0:
            continue
        run_dates = dates[run].astype(str)
        day_starts = np.flatnonzero(run_dates[1:] != run_dates[:-1]) + 1
        days = np.split(run, day_starts)
        for i in rng.permutation(len(days)):
            out.append(days[i])
    return np.concatenate(out)


def fingerprint(path, include_sha256=False):
    st = os.stat(path)
    out = {"path": os.path.abspath(path), "size": st.st_size,
           "mtime_ns": st.st_mtime_ns}
    if include_sha256:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
                h.update(chunk)
        out["sha256"] = h.hexdigest()
    return out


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
        if len(x) <= 2 * w + 300:
            continue
        # Compute NTR separately inside every sampled block.  Concatenating
        # blocks first would create artificial speech neighborhoods at joins;
        # pooling only block interiors avoids that boundary contamination.
        L = min(blocklen, max(2 * w + 300, len(x) // 3))
        L = min(L, len(x))
        starts = np.arange(0, max(1, len(x) - L + 1))
        interior = L - 2 * w
        nblocks = int(np.ceil(max(1, len(x) - 2 * w) / interior))
        for _ in range(nboot):
            chosen = rng.choice(starts, size=nblocks, replace=True)
            n_parts, r_parts = [], []
            for s in chosen:
                nb, tb = ntr_seq(x[s:s + L], w)
                ok = np.isfinite(nb) & np.isfinite(tb)
                n_parts.append(nb[ok])
                r_parts.append((nb - tb)[ok])
            draws[e].append(slope(np.concatenate(n_parts),
                                  np.concatenate(r_parts)))
    return draws


def main():
    global BASE
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--minlen", type=int, default=50)
    ap.add_argument("--w", type=int, default=36)
    ap.add_argument("--nperm", type=int, default=500)
    ap.add_argument("--nperm-dayblocks", type=int, default=0)
    ap.add_argument("--nboot", type=int, default=300)
    ap.add_argument("--blocklen", type=int, default=720)
    ap.add_argument("--seed", type=int, default=20260801)
    ap.add_argument("--chamber", default=None,
                    help="explicit chamber/group override for a fixed target population")
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--hash-inputs", action="store_true")
    args = ap.parse_args()
    BASE = os.path.abspath(os.path.expanduser(args.base))
    cc = args.cc
    d = load_corpus(cc, args.minlen, chamber=args.chamber)
    # Independent streams keep bootstrap draws invariant if a null's replicate
    # count changes, while retaining one reproducible master seed.
    rng_withinday, rng_dayblocks, rng_boot = [
        np.random.default_rng(s) for s in np.random.SeedSequence(args.seed).spawn(3)
    ]

    theta, dates, years = d["theta"], d["dates"], d["years"]
    era, chairs = d["era"], d["chairs"]
    all_obs = full_gamma(theta, dates, era, args.w)
    nochair_theta, nochair_dates = theta[~chairs], dates[~chairs]
    nochair_years, nochair_era = years[~chairs], era[~chairs]
    nc_obs = full_gamma(nochair_theta, nochair_dates, nochair_era, args.w)
    local_obs = local_gamma(theta, era, args.w, chairs=chairs)

    null = {e: [] for e in nc_obs}
    for _ in range(args.nperm):
        p = day_permutation(nochair_theta, nochair_dates, rng_withinday)
        g = full_gamma(nochair_theta[p], nochair_dates[p], nochair_era[p], args.w)
        for e in null:
            null[e].append(g.get(e, np.nan))

    null_dayblocks = {e: [] for e in nc_obs}
    for _ in range(args.nperm_dayblocks):
        p = dayblock_year_permutation(nochair_dates, nochair_years, rng_dayblocks)
        g = full_gamma(nochair_theta[p], nochair_dates[p], nochair_era[p], args.w)
        for e in null_dayblocks:
            null_dayblocks[e].append(g.get(e, np.nan))

    boot = bootstrap_local(theta, era, chairs, args.w, args.blocklen, args.nboot,
                           rng_boot)
    rows = []
    for e in sorted(nc_obs):
        nl = np.asarray(null[e], dtype=float)
        nl = nl[np.isfinite(nl)]
        bs = np.asarray(boot.get(e, []), dtype=float)
        bs = bs[np.isfinite(bs)]
        dl = np.asarray(null_dayblocks[e], dtype=float)
        dl = dl[np.isfinite(dl)]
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
            "null_dayblocks_mean": float(dl.mean()) if len(dl) else np.nan,
            "null_dayblocks_lo": float(np.percentile(dl, 2.5)) if len(dl) else np.nan,
            "null_dayblocks_hi": float(np.percentile(dl, 97.5)) if len(dl) else np.nan,
            "excess_dayblocks": nc_obs.get(e, np.nan) - (dl.mean() if len(dl) else np.nan),
            "p_dayblocks_greater": float(((dl >= nc_obs[e]).sum() + 1) / (len(dl) + 1))
                if len(dl) else np.nan,
            "boot_lo_local": float(np.percentile(bs, 2.5)) if len(bs) else np.nan,
            "boot_hi_local": float(np.percentile(bs, 97.5)) if len(bs) else np.nan,
            "n_perm": len(nl), "n_boot": len(bs),
            "n_perm_dayblocks": len(dl),
        })

    outdir = args.outdir or f"{BASE}/results/robust"
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, f"{cc}_w{args.w}_h{args.minlen}.tsv")
    pd.DataFrame(rows).to_csv(out, sep="\t", index=False)
    eras = sorted(nc_obs)
    contrasts = []
    for ia, a in enumerate(eras):
        for b in eras[ia + 1:]:
            ba = np.asarray(boot.get(a, []), dtype=float)
            bb = np.asarray(boot.get(b, []), dtype=float)
            nb = min(len(ba), len(bb))
            bd = bb[:nb] - ba[:nb]
            bd = bd[np.isfinite(bd)]
            na = np.asarray(null.get(a, []), dtype=float)
            nb_null = np.asarray(null.get(b, []), dtype=float)
            npair = min(len(na), len(nb_null))
            nd = nb_null[:npair] - na[:npair]
            nd = nd[np.isfinite(nd)]
            da = np.asarray(null_dayblocks.get(a, []), dtype=float)
            db = np.asarray(null_dayblocks.get(b, []), dtype=float)
            dpair = min(len(da), len(db))
            dd = db[:dpair] - da[:dpair]
            dd = dd[np.isfinite(dd)]
            full_diff = nc_obs[b] - nc_obs[a]
            local_diff = local_obs[b] - local_obs[a]
            null_diff = float(nd.mean()) if len(nd) else np.nan
            excess_diff = full_diff - null_diff
            contrasts.append({
                "cc": cc, "era_a": a, "era_b": b,
                "gamma_full_diff_b_minus_a": full_diff,
                "gamma_local_diff_b_minus_a": local_diff,
                "boot_lo_gamma_local_diff": float(np.percentile(bd, 2.5)) if len(bd) else np.nan,
                "boot_hi_gamma_local_diff": float(np.percentile(bd, 97.5)) if len(bd) else np.nan,
                "null_diff_mean": null_diff,
                "excess_diff_b_minus_a": excess_diff,
                "rand_lo_excess_diff": full_diff - float(np.percentile(nd, 97.5)) if len(nd) else np.nan,
                "rand_hi_excess_diff": full_diff - float(np.percentile(nd, 2.5)) if len(nd) else np.nan,
                "dayblocks_diff_mean": float(dd.mean()) if len(dd) else np.nan,
                "excess_dayblocks_diff_b_minus_a": (full_diff - float(dd.mean())) if len(dd) else np.nan,
                "rand_lo_excess_dayblocks_diff": full_diff - float(np.percentile(dd, 97.5)) if len(dd) else np.nan,
                "rand_hi_excess_dayblocks_diff": full_diff - float(np.percentile(dd, 2.5)) if len(dd) else np.nan,
                "n_boot_pairs": len(bd), "n_perm_pairs": len(nd),
                "n_perm_dayblocks_pairs": len(dd),
            })
    contrast_out = out.replace(".tsv", "_contrasts.tsv")
    pd.DataFrame(contrasts).to_csv(contrast_out, sep="\t", index=False)

    cdir, rdir = os.path.join(BASE, "corpora", cc), os.path.join(BASE, "results", cc)
    metadata_name = ("analysis_metadata.tsv.gz"
                     if os.path.exists(os.path.join(cdir, "analysis_metadata.tsv.gz"))
                     else "speeches.tsv.gz")
    inputs = [os.path.join(cdir, x) for x in
              ("documents.txt", "speech_ids.txt", "speech_groups.txt", metadata_name)]
    inputs.append(os.path.join(rdir, "lda", "theta.txt"))
    with open(out.replace(".tsv", ".json"), "w") as f:
        json.dump({"created_utc": datetime.now(timezone.utc).isoformat(),
                   "args": vars(args), "dataset": {k: v for k, v in d.items()
                   if k not in ("theta", "groups", "dates", "years", "chairs", "era")},
                   "script": fingerprint(__file__, include_sha256=True),
                   "bootstrap_method": ("overlapping moving blocks sampled within era; "
                                        "NTR computed separately per block and only "
                                        "complete-window interiors pooled"),
                   "inputs": [fingerprint(p, args.hash_inputs) for p in inputs]},
                  f, indent=2)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"wrote {out}")
    print(f"wrote {contrast_out}")


if __name__ == "__main__":
    main()
