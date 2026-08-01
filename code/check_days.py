#!/usr/bin/env python3
"""Era comparison using day-window NTR (density-robust check)."""
import numpy as np
import pandas as pd

ERAS = {"RS": [(1997, 2000, "Milosevic"), (2001, 2012, "Democratization"),
               (2013, 2019, "SNS"), (2020, 2022, "Boycott")],
        "UA": [(2002, 2004, "Kuchma"), (2005, 2009, "Orange"),
               (2010, 2013, "Yanukovych"), (2014, 2018, "PostMaidan"),
               (2019, 2021, "Zelensky"), (2022, 2023, "War")]}

for cc, eras in ERAS.items():
    try:
        d = pd.read_csv(f"results/{cc}/ntr_days.tsv.gz", sep="\t")
    except FileNotFoundError:
        print(cc, "not ready")
        continue
    d["year"] = d["ID"].str.extract(r"(\d{4})-")[0].astype(float)
    def era_of(y, eras=eras):
        for a, b, n in eras:
            if a <= y <= b:
                return n
        return "other"
    d["era"] = d["year"].map(era_of)
    print(f"=== {cc} day-window D=14:")
    dd = d.dropna(subset=["Nd14", "Td14"])
    for era, gg in dd.groupby("era", sort=False):
        gam = np.polyfit(gg["Nd14"], gg["Rd14"], 1)[0]
        print(f"  {era:16s} n={len(gg):6d} meanN={gg['Nd14'].mean():.3f} "
              f"gamma={gam:.3f}")
