#!/usr/bin/env python3
"""Era Gamma with block-bootstrap confidence intervals.

Speeches within a sitting day are not independent (same agenda, same speakers,
overlapping NTR windows), so we bootstrap whole SITTING DAYS with replacement
within each era. Reports Gamma, 95% CI, and a two-sided bootstrap p-value for the
difference between the first and last era of each corpus.

Usage: era_ci.py [--boot 400] [--w 36] [CC ...]
"""
import argparse, csv, os, sys
import numpy as np
import pandas as pd

BASE = os.path.expanduser("~/ALL_PARL")
sys.path.insert(0, os.path.join(BASE, "code"))
from era_harmonized import ERAS  # noqa: E402

def gamma(n, r):
    return np.polyfit(n, r, 1)[0]

def boot_gamma(df, ncol, rcol, nboot, rng):
    """Block bootstrap over sitting days."""
    days = df["Date"].to_numpy()
    uniq, inv = np.unique(days, return_inverse=True)
    idx_by_day = [np.nonzero(inv == k)[0] for k in range(len(uniq))]
    n = df[ncol].to_numpy()
    r = df[rcol].to_numpy()
    out = np.empty(nboot)
    for b in range(nboot):
        pick = rng.integers(0, len(uniq), len(uniq))
        sel = np.concatenate([idx_by_day[k] for k in pick])
        out[b] = gamma(n[sel], r[sel])
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ccs", nargs="*")
    ap.add_argument("--boot", type=int, default=400)
    ap.add_argument("--w", type=int, default=36)
    args = ap.parse_args()
    W = args.w
    rng = np.random.default_rng(7)
    targets = args.ccs or list(ERAS)
    for cc in targets:
        fp = f"{BASE}/results/{cc}/ntr_h50.tsv.gz"
        if not os.path.exists(fp) or cc not in ERAS:
            continue
        d = pd.read_csv(fp, sep="\t", usecols=["ID", f"N{W}", f"R{W}"])
        meta = pd.read_csv(f"{BASE}/corpora/{cc}/speeches.tsv.gz", sep="\t",
                           usecols=["ID", "Date"], dtype=str, quoting=csv.QUOTE_NONE)
        d = d.merge(meta, on="ID", how="left").dropna(subset=[f"N{W}", f"R{W}", "Date"])
        d["House"] = (d["ID"].str.replace(r"\.u\d+$", "", regex=True)
                      .str.replace(r"^ParlaMint-[A-Z-]+_", "", regex=True)
                      .str.replace(r"[0-9-]+", "", regex=True))
        d = d[d["House"] == d["House"].value_counts().idxmax()]
        d["year"] = pd.to_datetime(d["Date"], errors="coerce").dt.year

        def era_of(y, eras=ERAS[cc]):
            for a, b, nm in eras:
                if a <= y <= b:
                    return nm
            return None
        d["era"] = d["year"].map(era_of)
        d = d.dropna(subset=["era"])
        print(f"=== {cc} (block bootstrap over sitting days, B={args.boot})")
        draws = {}
        for era, g in d.groupby("era"):
            if len(g) < 500:
                print(f"   {era:20s} n={len(g):7d}  (too small)")
                continue
            bs = boot_gamma(g, f"N{W}", f"R{W}", args.boot, rng)
            draws[era] = bs
            pt = gamma(g[f"N{W}"].to_numpy(), g[f"R{W}"].to_numpy())
            lo, hi = np.percentile(bs, [2.5, 97.5])
            print(f"   {era:20s} n={len(g):7d}  gamma={pt:.3f}  95% CI [{lo:.3f}, {hi:.3f}]"
                  f"  ndays={g['Date'].nunique()}")
        keys = sorted(draws)
        if len(keys) >= 2:
            a, b = keys[0], keys[-1]
            diff = draws[b] - draws[a]
            p = 2 * min((diff <= 0).mean(), (diff >= 0).mean())
            print(f"   Δ({b} − {a}) = {diff.mean():+.3f}  "
                  f"95% CI [{np.percentile(diff,2.5):+.3f}, {np.percentile(diff,97.5):+.3f}]"
                  f"  p={max(p, 1/args.boot):.3f}")

if __name__ == "__main__":
    main()
