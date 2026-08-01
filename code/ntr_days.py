#!/usr/bin/env python3
"""N/T/R with calendar-day windows (density-robust variant).

N_D(j) = mean_{i: t_j-D <= t_i < t_j} KL(theta_j || theta_i); T_D mirrored forward;
R = N - T. Same cumsum trick as ntr.py but with variable window boundaries from
dates (searchsorted). Speeches must be date-sorted (they are, by construction).

Usage: ntr_days.py THETA IDS DATES OUT [--days 3,14,60]
DATES: one YYYY-MM-DD per line aligned with theta rows.
"""
import argparse, gzip
import numpy as np
from ntr import load_theta

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theta"); ap.add_argument("ids"); ap.add_argument("dates")
    ap.add_argument("out"); ap.add_argument("--days", default="3,14,60")
    args = ap.parse_args()
    days = [int(x) for x in args.days.split(",")]
    theta = load_theta(args.theta)
    ids = [l.strip() for l in open(args.ids)]
    dates = np.array([np.datetime64(l.strip()) for l in open(args.dates)])
    n, K = theta.shape
    assert len(ids) == n == len(dates)
    dnum = dates.astype("datetime64[D]").astype(np.int64)

    logt = np.log2(theta)
    negH = np.einsum("ij,ij->i", theta, logt)
    csum = np.vstack([np.zeros((1, K)), np.cumsum(logt, axis=0)])
    out = {}
    for D in days:
        # past: speeches from [t_j - D] up to j itself (incl. earlier same-day rows)
        s = np.searchsorted(dnum, dnum - D, side="left")
        idx = np.arange(n)
        cnt = idx - s
        N = np.full(n, np.nan)
        j = np.nonzero(cnt > 0)[0]
        S = csum[j] - csum[s[j]]
        N[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / cnt[j]
        # future: rows after j through t_j + D (incl. later same-day rows)
        e2 = np.searchsorted(dnum, dnum + D, side="right")
        cnt2 = e2 - (idx + 1)
        T = np.full(n, np.nan)
        j = np.nonzero(cnt2 > 0)[0]
        S = csum[e2[j]] - csum[j + 1]
        T[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / cnt2[j]
        out[D] = (N, T, cnt, cnt2)
    with gzip.open(args.out, "wt") as f:
        cols = ["ID"]
        for D in days:
            cols += [f"Nd{D}", f"Td{D}", f"Rd{D}", f"npast{D}", f"nfut{D}"]
        f.write("\t".join(cols) + "\n")
        for i in range(n):
            row = [ids[i]]
            for D in days:
                N, T, c1, c2 = out[D]
                row += [f"{N[i]:.6f}", f"{T[i]:.6f}", f"{N[i]-T[i]:.6f}",
                        str(c1[i]), str(c2[i])]
            f.write("\t".join(row) + "\n")
    print("wrote", args.out)

if __name__ == "__main__":
    main()
