#!/usr/bin/env python3
"""N/T/R with calendar-day windows (density-robust variant).

N_D(j) = mean_{i: t_j-D <= t_i < t_j} KL(theta_j || theta_i); T_D mirrored forward;
R = N - T. Same cumsum trick as ntr.py but with variable window boundaries from
dates (searchsorted). Speeches must be date-sorted (they are, by construction).

Usage: ntr_days.py THETA IDS DATES OUT [--days 3,14,60] [--groups FILE]
DATES: one YYYY-MM-DD per line aligned with theta rows.

NB: --groups (chamber labels) is REQUIRED for multi-chamber corpora. Without it the
calendar windows mix chambers, because two houses sitting on the same day interleave
in the sequence. Outputs produced before this option existed are invalid for
multi-chamber corpora (GB, PL, TR50, JP, ZA).
"""
import argparse, gzip
import numpy as np
from ntr import load_theta

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theta"); ap.add_argument("ids"); ap.add_argument("dates")
    ap.add_argument("out"); ap.add_argument("--days", default="3,14,60")
    ap.add_argument("--groups", default=None,
                    help="chamber label per row; windows never cross groups")
    args = ap.parse_args()
    days = [int(x) for x in args.days.split(",")]
    theta = load_theta(args.theta)
    ids = [l.strip() for l in open(args.ids)]
    dates = np.array([np.datetime64(l.strip()) for l in open(args.dates)])
    n, K = theta.shape
    assert len(ids) == n == len(dates)
    groups = None
    if args.groups:
        groups = np.array([l.strip() for l in open(args.groups)])
        assert len(groups) == n

    def compute(theta, dates):
        """Compute calendar windows on one chronologically ordered sequence."""
        dnum = dates.astype("datetime64[D]").astype(np.int64)
        if np.any(dnum[1:] < dnum[:-1]):
            raise ValueError("dates must be nondecreasing within each sequence")
        logt = np.log2(theta)
        negH = np.einsum("ij,ij->i", theta, logt)
        csum = np.vstack([np.zeros((1, K)), np.cumsum(logt, axis=0)])
        out = {}
        for D in days:
            # past: speeches from [t_j - D] up to j itself (incl. earlier same-day rows)
            s = np.searchsorted(dnum, dnum - D, side="left")
            idx = np.arange(len(theta))
            cnt = idx - s
            N = np.full(len(theta), np.nan)
            j = np.nonzero(cnt > 0)[0]
            S = csum[j] - csum[s[j]]
            N[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / cnt[j]
            # future: rows after j through t_j + D (incl. later same-day rows)
            e2 = np.searchsorted(dnum, dnum + D, side="right")
            cnt2 = e2 - (idx + 1)
            T = np.full(len(theta), np.nan)
            j = np.nonzero(cnt2 > 0)[0]
            S = csum[e2[j]] - csum[j + 1]
            T[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / cnt2[j]
            out[D] = (N, T, cnt, cnt2)
        return out

    out = {}
    if groups is None:
        out = compute(theta, dates)
    else:
        out = {D: (np.full(n, np.nan), np.full(n, np.nan),
                   np.zeros(n, dtype=int), np.zeros(n, dtype=int)) for D in days}
        for g in np.unique(groups):
            m = np.flatnonzero(groups == g)
            sub = compute(theta[m], dates[m])
            for D in days:
                N, T, c1, c2 = sub[D]
                out[D][0][m], out[D][1][m] = N, T
                out[D][2][m], out[D][3][m] = c1, c2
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
