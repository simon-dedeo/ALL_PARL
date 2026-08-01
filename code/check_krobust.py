#!/usr/bin/env python3
"""Does the era ordering of Gamma survive different K and seeds?

Compares era-level Gamma from the main run (K=100, seed 42) against robustness
variants pulled from ORCHARD into results_robust/. Reports Spearman rank
correlation of era Gammas across specifications — the substantive claim is about
the ORDERING of eras, so rank stability is the right test.
"""
import csv, glob, os, re
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

BASE = os.path.expanduser("~/ALL_PARL")
import sys
sys.path.insert(0, os.path.join(BASE, "code"))
from era_harmonized import ERAS

def era_gammas(fp, cc):
    d = pd.read_csv(fp, sep="\t", usecols=["ID", "N36", "R36"]).dropna()
    meta = pd.read_csv(f"{BASE}/corpora/{cc}/speeches.tsv.gz", sep="\t",
                       usecols=["ID", "Date"], dtype=str, quoting=csv.QUOTE_NONE)
    d = d.merge(meta, on="ID", how="left")
    d["year"] = pd.to_datetime(d["Date"], errors="coerce").dt.year
    def era_of(y):
        for a, b, nm in ERAS[cc]:
            if a <= y <= b:
                return nm
        return None
    d["era"] = d["year"].map(era_of)
    out = {}
    for era, g in d.dropna(subset=["era"]).groupby("era"):
        if len(g) >= 500:
            out[era] = np.polyfit(g["N36"], g["R36"], 1)[0]
    return out

for cc in ("GRDEEP", "HR"):
    base_fp = f"{BASE}/results/{cc}/ntr_h50.tsv.gz"
    if not os.path.exists(base_fp):
        continue
    base = era_gammas(base_fp, cc)
    print(f"\n=== {cc}: era Gamma across specifications")
    rows = {"K100_s42 (main)": base}
    for fp in sorted(glob.glob(f"{BASE}/results_robust/{cc}_K*/ntr_h50.tsv.gz")):
        tag = re.search(rf"{cc}_(K\d+_s\d+)", fp).group(1)
        rows[tag] = era_gammas(fp, cc)
    eras = sorted(base)
    hdr = "  " + "era".ljust(20) + "".join(k.ljust(16) for k in rows)
    print(hdr)
    for e in eras:
        line = "  " + e.ljust(20)
        for k in rows:
            v = rows[k].get(e, np.nan)
            line += (f"{v:.3f}" if np.isfinite(v) else "  -  ").ljust(16)
        print(line)
    for k in list(rows)[1:]:
        common = [e for e in eras if e in rows[k]]
        if len(common) >= 3:
            rho = spearmanr([base[e] for e in common], [rows[k][e] for e in common]).statistic
            print(f"  rank corr with main ({k}): rho = {rho:+.3f}  (n_eras={len(common)})")
