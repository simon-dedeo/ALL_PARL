#!/usr/bin/env python3
"""Cross-country synthesis: assemble per-country yearly Gamma / novelty series and
group asymmetries into one table.

Reads results/*/analysis/{yearly_w36.tsv, by_Party_status_w36.tsv,
by_Speaker_gender_w36.tsv, era_gamma_w36.tsv} and writes
results/cross_country/{yearly_gamma.tsv, asymmetries.tsv} plus a text summary.
"""
import glob, os
import pandas as pd

BASE = os.path.expanduser("~/ALL_PARL")
OUT = os.path.join(BASE, "results", "cross_country")
os.makedirs(OUT, exist_ok=True)

rows_year, rows_asym = [], []
for ydir in sorted(glob.glob(os.path.join(BASE, "results", "*", "analysis"))):
    cc = ydir.split(os.sep)[-2]
    try:
        yr = pd.read_csv(os.path.join(ydir, "yearly_w36.tsv"), sep="\t")
        yr["cc"] = cc
        rows_year.append(yr)
    except FileNotFoundError:
        continue
    asym = {"cc": cc}
    try:
        st = pd.read_csv(os.path.join(ydir, "by_Party_status_w36.tsv"), sep="\t",
                         index_col=0)
        for k in ("Coalition", "Opposition"):
            if k in st.index:
                asym[f"zN_{k}"] = st.loc[k, "zN"]
                asym[f"zR_{k}"] = st.loc[k, "zR"]
    except FileNotFoundError:
        pass
    try:
        g = pd.read_csv(os.path.join(ydir, "by_Speaker_gender_w36.tsv"), sep="\t",
                        index_col=0)
        for k in ("M", "F"):
            if k in g.index:
                asym[f"zN_{k}"] = g.loc[k, "zN"]
    except FileNotFoundError:
        pass
    rows_asym.append(asym)

yearly = pd.concat(rows_year, ignore_index=True)
yearly.to_csv(os.path.join(OUT, "yearly_gamma.tsv"), sep="\t", index=False)
asym = pd.DataFrame(rows_asym)
asym["opp_minus_gov_zN"] = asym.get("zN_Opposition") - asym.get("zN_Coalition")
asym["F_minus_M_zN"] = asym.get("zN_F") - asym.get("zN_M")
asym.to_csv(os.path.join(OUT, "asymmetries.tsv"), sep="\t", index=False)

print("=== Gamma by country-year (pivot) ===")
piv = yearly.pivot_table(index="year", columns="cc", values="gamma")
print(piv.round(3).to_string())
print("\n=== Asymmetries ===")
cols = [c for c in ["cc", "zN_Coalition", "zN_Opposition", "opp_minus_gov_zN",
                    "zR_Coalition", "zR_Opposition", "zN_M", "zN_F", "F_minus_M_zN"]
        if c in asym.columns]
print(asym[cols].round(3).to_string(index=False))
