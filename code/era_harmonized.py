#!/usr/bin/env python3
"""Era-level Gamma on harmonized (>=50 in-vocab token) speech sequences.

*** SUPERSEDED by code/null_and_ci.py — use that instead. ***
This script reports Gamma over ALL speeches including chairpersons, which is a
defect: chair share varies across eras and excluding chairs changes Gamma levels
substantially (e.g. Greece post-junta 0.339 -> 0.571). It also provides no
permutation null, so it cannot separate the sequence-dependent part of Gamma from
the mechanical part implied by Gamma = 1 - beta(T|N). Retained only so earlier
numbers in notes/findings_*.md can be traced.
"""
import csv, os
import numpy as np
import pandas as pd

BASE = os.path.expanduser("~/ALL_PARL")
W = 36
ERAS = {
 "RS": [(1997, 2000, "1_Milosevic"), (2001, 2012, "2_Democratization"),
        (2013, 2019, "3_SNS_consolid"), (2020, 2022, "4_Boycott")],
 "UA": [(2002, 2004, "1_Kuchma"), (2005, 2009, "2_Orange"), (2010, 2013, "3_Yanukovych"),
        (2014, 2018, "4_PostMaidan"), (2019, 2021, "5_Zelensky"), (2022, 2023, "6_War")],
 "GRDEEP": [(1989, 1992, "1_PostJunta"), (1993, 2003, "2_PASOK"),
            (2004, 2009, "3_ND_precrisis"), (2010, 2014, "4_Bailout"),
            (2015, 2019, "5_SYRIZA"), (2020, 2020, "6_Covid")],
 "TR": [(2011, 2014, "1_AKP_predom"), (2015, 2017, "2_Crisis_coup"),
        (2018, 2022, "3_Presidential")],
 "TR50": [(1950, 1960, "1_DP_era"), (1961, 1979, "2_Coup_cycles"), (1980, 1982, "3_Junta"),
          (1983, 2001, "4_Restoration"), (2002, 2013, "5_AKP_rise"),
          (2014, 2023, "6_Erdogan_consolid")],
 "HU": [(2014, 2017, "1_Fidesz3"), (2018, 2021, "2_Fidesz4"), (2022, 2023, "3_Fidesz5")],
 "PL": [(2015, 2019, "1_PiS_I"), (2020, 2022, "2_PiS_II")],
 "GB": [(2015, 2016, "1_Cameron"), (2017, 2019, "2_Brexit_wars"),
        (2020, 2022, "3_Johnson_COVID")],
 "HR": [(2003, 2011, "1_HDZ"), (2012, 2015, "2_SDP"), (2016, 2022, "3_HDZ_Plenkovic")],
 "ZA": [(2000, 2008, "1_Mbeki"), (2009, 2017, "2_Zuma"), (2018, 2026, "3_Ramaphosa")],
 "IL": [(1992, 1995, "1_Oslo"), (1996, 2008, "2_Alternation"), (2009, 2018, "3_Netanyahu"),
        (2019, 2022, "4_Deadlock"), (2023, 2023, "5_Judicial_reform")],
 "HK": [(1985, 1996, "1_Colonial"), (1997, 2013, "2_SAR_early"),
        (2014, 2019, "3_Umbrella_protests"), (2020, 2025, "4_NSL_era")],
}

def slope(x, y, minn=300):
    m = np.isfinite(x) & np.isfinite(y)
    return np.polyfit(x[m], y[m], 1)[0] if m.sum() >= minn else np.nan

def main():
    for cc, eras in ERAS.items():
        fp = f"{BASE}/results/{cc}/ntr_h50.tsv.gz"
        if not os.path.exists(fp):
            print(f"{cc}: no h50 yet")
            continue
        d = pd.read_csv(fp, sep="\t", usecols=["ID", f"N{W}", f"T{W}", f"R{W}"])
        meta = pd.read_csv(f"{BASE}/corpora/{cc}/speeches.tsv.gz", sep="\t",
                           usecols=["ID", "Date"], dtype=str, quoting=csv.QUOTE_NONE)
        d = d.merge(meta, on="ID", how="left")
        d["House"] = (d["ID"].str.replace(r"\.u\d+$", "", regex=True)
                      .str.replace(r"^ParlaMint-[A-Z-]+_", "", regex=True)
                      .str.replace(r"[0-9-]+", "", regex=True))
        d = d[d["House"] == d["House"].value_counts().idxmax()]
        d["year"] = pd.to_datetime(d["Date"], errors="coerce").dt.year

        def era_of(y):
            for a, b, n in eras:
                if a <= y <= b:
                    return n
            return None
        d["era"] = d["year"].map(era_of)
        print(f"=== {cc} (harmonized, >=50 tokens)")
        for era, g in d.dropna(subset=["era"]).groupby("era"):
            gam = slope(g[f"N{W}"].to_numpy(), g[f"R{W}"].to_numpy())
            print(f"   {era:20s} n={len(g):7d}  gamma={gam:.3f}  meanN={g[f'N{W}'].mean():.3f}")


if __name__ == "__main__":
    main()
