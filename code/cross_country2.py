#!/usr/bin/env python3
"""Cross-country synthesis v2: multi-scale Gamma (conversational vs agenda),
group asymmetries, and a summary figure.

Gamma_conv  = OLS slope of R on N at w=36 speeches   (within-sitting timescale)
Gamma_agenda= OLS slope of R on N at D=14 days       (cross-sitting timescale)
Both computed per country and per country-year. Chairs excluded; largest chamber only.

Outputs results/cross_country/{gamma_table.tsv,yearly_multi.tsv,figure_gamma.png}
"""
import csv, glob, os
import numpy as np
import pandas as pd

BASE = os.path.expanduser("~/ALL_PARL")
OUT = os.path.join(BASE, "results", "cross_country")
os.makedirs(OUT, exist_ok=True)
W, D = 36, 14

def slope(x, y, minn=200):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < minn:
        return np.nan
    return np.polyfit(x[m], y[m], 1)[0]

rows, yearly = [], []
for rdir in sorted(glob.glob(os.path.join(BASE, "results", "*", "ntr.tsv.gz"))):
    cc = rdir.split(os.sep)[-2]
    if cc.endswith(".v1"):
        continue
    meta_fp = os.path.join(BASE, "corpora", cc, "speeches.tsv.gz")
    if not os.path.exists(meta_fp):
        continue
    ntr = pd.read_csv(rdir, sep="\t", usecols=["ID", f"N{W}", f"T{W}", f"R{W}"])
    meta = pd.read_csv(meta_fp, sep="\t", usecols=["ID", "Date", "Speaker_role",
                                                   "Speaker_party", "Party_status",
                                                   "Speaker_gender"],
                       dtype=str, quoting=csv.QUOTE_NONE)
    df = ntr.merge(meta, on="ID", how="left")
    df["House"] = (df["ID"].str.replace(r"\.u\d+$", "", regex=True)
                   .str.replace(r"^ParlaMint-[A-Z-]+_", "", regex=True)
                   .str.replace(r"[0-9-]+", "", regex=True))
    main = df["House"].value_counts().idxmax()
    df = df[df["House"] == main]
    df["year"] = pd.to_datetime(df["Date"], errors="coerce").dt.year
    dfd = None
    dfp = os.path.join(BASE, "results", cc, "ntr_days.tsv.gz")
    if os.path.exists(dfp):
        dfd = pd.read_csv(dfp, sep="\t", usecols=["ID", f"Nd{D}", f"Td{D}", f"Rd{D}"])
        df = df.merge(dfd, on="ID", how="left")
    reg = df[df["Speaker_role"] != "Chairperson"]

    rec = {"cc": cc, "n": len(df),
           "year_min": int(np.nanmin(df["year"])), "year_max": int(np.nanmax(df["year"])),
           "gamma_conv": slope(df[f"N{W}"].to_numpy(), df[f"R{W}"].to_numpy()),
           "corr_NT": df[f"N{W}"].corr(df[f"T{W}"])}
    if dfd is not None:
        rec["gamma_agenda"] = slope(df[f"Nd{D}"].to_numpy(), df[f"Rd{D}"].to_numpy())
    # group asymmetries on within-year z
    zN = reg.groupby("year")[f"N{W}"].transform(lambda x: (x - x.mean()) / (x.std() or 1))
    zR = reg.groupby("year")[f"R{W}"].transform(lambda x: (x - x.mean()) / (x.std() or 1))
    reg = reg.assign(zN=zN, zR=zR)
    st = reg.groupby("Party_status")[["zN", "zR"]].mean()
    for k, tag in (("Coalition", "gov"), ("Opposition", "opp")):
        if k in st.index:
            rec[f"zN_{tag}"] = st.loc[k, "zN"]
            rec[f"zR_{tag}"] = st.loc[k, "zR"]
    if "zN_opp" in rec and "zN_gov" in rec:
        rec["opp_minus_gov_zN"] = rec["zN_opp"] - rec["zN_gov"]
    g = reg.groupby("Speaker_gender")[["zN"]].mean()
    if "F" in g.index and "M" in g.index:
        rec["F_minus_M_zN"] = g.loc["F", "zN"] - g.loc["M", "zN"]
    rows.append(rec)

    for yr, gg in df.groupby("year"):
        if len(gg) < 200:
            continue
        y = {"cc": cc, "year": int(yr), "n": len(gg),
             "gamma_conv": slope(gg[f"N{W}"].to_numpy(), gg[f"R{W}"].to_numpy()),
             "meanN": gg[f"N{W}"].mean()}
        if dfd is not None:
            y["gamma_agenda"] = slope(gg[f"Nd{D}"].to_numpy(), gg[f"Rd{D}"].to_numpy())
        yearly.append(y)
    print(f"done {cc}", flush=True)

tab = pd.DataFrame(rows).sort_values("gamma_conv", ascending=False)
tab.to_csv(os.path.join(OUT, "gamma_table.tsv"), sep="\t", index=False)
yr = pd.DataFrame(yearly)
yr.to_csv(os.path.join(OUT, "yearly_multi.tsv"), sep="\t", index=False)
print("\n=== Country table ===")
cols = [c for c in ["cc", "n", "year_min", "year_max", "gamma_conv", "gamma_agenda",
                    "corr_NT", "zN_gov", "zN_opp", "opp_minus_gov_zN", "F_minus_M_zN"]
        if c in tab.columns]
print(tab[cols].round(3).to_string(index=False))
