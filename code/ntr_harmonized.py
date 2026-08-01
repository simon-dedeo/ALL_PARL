#!/usr/bin/env python3
"""Harmonized NTR: restrict the speech sequence to substantive speeches
(>= MINLEN in-vocab tokens) before computing novelty/transience.

WHY: cross-country Gamma is otherwise confounded by corpus composition. Corpora
differ hugely in how many short procedural utterances they include (4.9% of
speeches under 20 tokens in ParlSpeech-Sweden vs ~49% in the Greek and Turkish
corpora), and Gamma correlates -0.70 with that fraction across countries. Filtering
to a common substantive-speech definition makes Gamma comparable across corpora.
Uses the existing theta (no LDA re-run): NTR is a property of a chosen sequence.

Usage: ntr_harmonized.py CC [--minlen 50] [--windows 5,36,100]
Writes results/CC/ntr_h<MINLEN>.tsv.gz
"""
import argparse, gzip, os, sys
import numpy as np
from ntr import load_theta, ntr

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--minlen", type=int, default=50)
    ap.add_argument("--windows", default="5,36,100")
    ap.add_argument("--base", default=os.path.expanduser("~/ALL_PARL"))
    args = ap.parse_args()
    windows = [int(x) for x in args.windows.split(",")]
    cdir = os.path.join(args.base, "corpora", args.cc)
    rdir = os.path.join(args.base, "results", args.cc)

    lens = np.array([int(l.split(" ", 2)[1]) for l in open(os.path.join(cdir, "documents.txt"))])
    ids = np.array([l.strip() for l in open(os.path.join(cdir, "speech_ids.txt"))])
    theta = load_theta(os.path.join(rdir, "lda", "theta.txt"))
    assert len(lens) == len(ids) == theta.shape[0], (len(lens), len(ids), theta.shape)
    keep = lens >= args.minlen
    print(f"{args.cc}: {keep.sum()}/{len(keep)} speeches >= {args.minlen} tokens "
          f"({100*keep.mean():.1f}%)", file=sys.stderr)
    theta, ids = theta[keep], ids[keep]

    gfp = os.path.join(cdir, "speech_groups.txt")
    if os.path.exists(gfp):
        groups = np.array([l.strip() for l in open(gfp)])[keep]
    else:
        groups = np.zeros(len(ids), dtype=int)
    res = {w: (np.full(len(ids), np.nan), np.full(len(ids), np.nan)) for w in windows}
    for g in np.unique(groups):
        m = np.nonzero(groups == g)[0]
        sub = ntr(theta[m], windows)
        for w in windows:
            res[w][0][m], res[w][1][m] = sub[w]

    out = os.path.join(rdir, f"ntr_h{args.minlen}.tsv.gz")
    with gzip.open(out, "wt") as f:
        cols = ["ID"] + [f"{p}{w}" for w in windows for p in ("N", "T", "R")]
        f.write("\t".join(cols) + "\n")
        for i in range(len(ids)):
            row = [ids[i]]
            for w in windows:
                N, T = res[w]
                row += [f"{N[i]:.6f}", f"{T[i]:.6f}", f"{N[i]-T[i]:.6f}"]
            f.write("\t".join(row) + "\n")
    print("wrote", out, file=sys.stderr)

if __name__ == "__main__":
    main()
