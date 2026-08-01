#!/usr/bin/env python3
"""Compute Novelty/Transience/Resonance from LDA topic mixtures.

N_w(j) = (1/w) sum_{d=1..w} KL(theta_j || theta_{j-d});  T_w = time-reversed;
R_w = N_w - T_w.  Uses KL(p||q) = -H(p) - p.log q, so a cumulative sum of
log-theta gives all windows in O(nK) each.  Rows of theta must be in
chronological speech order. Values are NaN where the window is incomplete.

Usage: ntr.py THETA_FILE OUT_TSV_GZ [--windows 1,5,36,100,500,1000] [--ids speech_ids.txt]
THETA_FILE: whitespace-separated doc-topic probabilities, one doc per row
(optionally gzipped; rows normalized here; zero-safe via floor 1e-12).
"""
import argparse, gzip, sys
import numpy as np

def load_theta(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        first = f.readline().split()
    if len(first) == 3:
        # temporal_lda long format: doc_id topic_id prob
        import pandas as pd
        raw = pd.read_csv(path, sep=r"\s+", header=None,
                          names=["d", "k", "p"], dtype={"d": np.int64, "k": np.int32,
                                                        "p": np.float64})
        K = int(raw["k"].max()) + 1
        n = int(raw["d"].max()) + 1
        th = np.zeros((n, K))
        th[raw["d"].to_numpy(), raw["k"].to_numpy()] = raw["p"].to_numpy()
    else:
        # wide format, possibly with leading non-numeric columns
        skip = 0
        for tok in first:
            try:
                float(tok); break
            except ValueError:
                skip += 1
        th = np.loadtxt(path, dtype=np.float64, usecols=range(skip, len(first)))
    th = np.where(np.isfinite(th), th, 0.0)  # NaN rows -> uniform after floor
    th = np.maximum(th, 1e-12)
    th /= th.sum(axis=1, keepdims=True)
    return th

def ntr(theta, windows):
    n, K = theta.shape
    logt = np.log2(theta)  # bits, matching Barron et al.
    negH = np.einsum("ij,ij->i", theta, logt)          # -H(theta_j)
    csum = np.vstack([np.zeros((1, K)), np.cumsum(logt, axis=0)])  # csum[i] = sum logt[0..i-1]
    out = {}
    for w in windows:
        N = np.full(n, np.nan)
        T = np.full(n, np.nan)
        if w < n:
            # novelty: mean over previous w docs
            j = np.arange(w, n)
            S = csum[j] - csum[j - w]                  # sum of logt[j-w .. j-1]
            N[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / w
            # transience: mean over next w docs
            j = np.arange(0, n - w)
            S = csum[j + w + 1] - csum[j + 1]          # sum of logt[j+1 .. j+w]
            T[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / w
        out[w] = (N, T)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theta")
    ap.add_argument("out")
    ap.add_argument("--windows", default="1,5,36,100,500,1000")
    ap.add_argument("--ids", default=None)
    ap.add_argument("--groups", default=None,
                    help="file with one group label per row; NTR computed within group "
                         "(e.g. chamber), never across")
    args = ap.parse_args()
    windows = [int(x) for x in args.windows.split(",")]
    theta = load_theta(args.theta)
    print(f"theta: {theta.shape[0]} docs x {theta.shape[1]} topics", file=sys.stderr)
    if args.groups:
        import numpy as _np
        groups = _np.array([l.strip() for l in open(args.groups)])
        assert len(groups) == theta.shape[0]
        res = {w: (_np.full(theta.shape[0], _np.nan),
                   _np.full(theta.shape[0], _np.nan)) for w in windows}
        for g in _np.unique(groups):
            m = _np.nonzero(groups == g)[0]
            sub = ntr(theta[m], windows)
            for w in windows:
                res[w][0][m], res[w][1][m] = sub[w]
            print(f"group {g!r}: {len(m)} docs", file=sys.stderr)
    else:
        res = ntr(theta, windows)
    ids = None
    if args.ids:
        ids = [l.strip() for l in open(args.ids)]
        assert len(ids) == theta.shape[0], f"ids {len(ids)} != docs {theta.shape[0]}"
    with gzip.open(args.out, "wt") as f:
        cols = ["ID"] if ids else ["row"]
        for w in windows:
            cols += [f"N{w}", f"T{w}", f"R{w}"]
        f.write("\t".join(cols) + "\n")
        for i in range(theta.shape[0]):
            row = [ids[i] if ids else str(i)]
            for w in windows:
                N, T = res[w]
                row += [f"{N[i]:.6f}", f"{T[i]:.6f}", f"{N[i]-T[i]:.6f}"]
            f.write("\t".join(row) + "\n")
    print(f"wrote {args.out}", file=sys.stderr)

if __name__ == "__main__":
    main()
