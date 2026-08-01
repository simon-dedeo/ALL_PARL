#!/usr/bin/env python3
"""Validate ntr.py against the original FRevNCA data: reproduce the paper's
speaker-level z-scored novelty/resonance at w=36 (Robespierre, Maury, Petion...).
Presidential speeches are excluded from surrounding windows in the paper; here we
simply drop President==True speeches from the sequence entirely (close variant),
and also report the no-exclusion variant.
"""
import gzip, sys
import numpy as np
sys.path.insert(0, "/home/simon/ALL_PARL/code")
from ntr import ntr

DATA = "/home/simon/ALL_PARL/code/FRevNCA_CuratedData/"
W = 36

theta = np.loadtxt(DATA + "FRevNCA_ProcessedVocabText_topicmixtures.gz")
theta = np.where(np.isfinite(theta), theta, 0.0)  # 40 NaN rows in source -> uniform
theta = np.maximum(theta, 1e-12)
theta /= theta.sum(axis=1, keepdims=True)

surnames, president = [], []
with gzip.open(DATA + "FRevNCA_speechdata.txt.gz", "rt", encoding="utf-8") as f:
    hdr = f.readline().rstrip("\n").split("=+=")
    si, pi = hdr.index("Surname"), hdr.index("President")
    ai = hdr.index("Affiliation")
    affs = []
    for line in f:
        p = line.rstrip("\n").split("=+=")
        surnames.append(p[si]); president.append(p[pi] == "True"); affs.append(p[ai])
surnames = np.array(surnames); president = np.array(president); affs = np.array(affs)
assert len(surnames) == theta.shape[0], (len(surnames), theta.shape)

for label, mask in [("all speeches", np.ones(len(surnames), bool)),
                    ("excl. president", ~president)]:
    th, sn, af = theta[mask], surnames[mask], affs[mask]
    res = ntr(th, [W])
    N, T = res[W]
    R = N - T
    ok = ~np.isnan(N) & ~np.isnan(T)
    zN = (N - np.nanmean(N)) / np.nanstd(N)
    zR = (R - np.nanmean(R)) / np.nanstd(R)
    print(f"\n=== {label}: {mask.sum()} speeches, mean N={np.nanmean(N):.3f} bits, "
          f"corr(N,T)={np.corrcoef(N[ok], T[ok])[0,1]:.3f}, "
          f"slope R~N={np.polyfit(N[ok], R[ok], 1)[0]:.3f}")
    for who in ["Robespierre", "Maury", "Pétion de Villeneuve", "Barnave", "Mirabeau"]:
        m = (sn == who) & ok
        if m.sum():
            print(f"  {who:25s} n={m.sum():4d}  z(N)={zN[m].mean():+.3f}  z(R)={zR[m].mean():+.3f}")
    for a in ["g", "d"]:
        m = (af == a) & ok
        print(f"  affiliation={a:8s} n={m.sum():5d}  z(N)={zN[m].mean():+.3f}  z(R)={zR[m].mean():+.3f}")
