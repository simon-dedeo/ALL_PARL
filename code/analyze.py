#!/usr/bin/env python3
"""Join NTR scores with speech metadata and produce first-pass analyses.

Usage: analyze.py CC [--w 36] [--eras "1997-2000:Milosevic,2001-2012:Democratization,..."]
Reads corpora/CC/{speeches.tsv.gz,speech_ids.txt}, results/CC/ntr.tsv.gz.
Writes results/CC/analysis/*.tsv and a summary to stdout.
Z-scores are computed within calendar year to remove secular drift (Goet 2019
caution), and also globally (reported separately).
"""
import argparse, csv, gzip, os, sys
import numpy as np
import pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--w", type=int, default=36)
    ap.add_argument("--eras", default="")
    ap.add_argument("--base", default=os.path.expanduser("~/ALL_PARL"))
    args = ap.parse_args()
    w = args.w
    d = os.path.join(args.base, "corpora", args.cc)
    rdir = os.path.join(args.base, "results", args.cc)
    adir = os.path.join(rdir, "analysis")
    os.makedirs(adir, exist_ok=True)

    ntr = pd.read_csv(os.path.join(rdir, "ntr.tsv.gz"), sep="\t")
    meta = pd.read_csv(os.path.join(d, "speeches.tsv.gz"), sep="\t",
                       usecols=["ID", "Date", "Speaker_role", "Speaker_party",
                                "Party_status", "Party_orientation", "Speaker_ID",
                                "Speaker_name", "Speaker_gender", "Speaker_birth"],
                       dtype=str, quoting=csv.QUOTE_NONE)
    df = ntr.merge(meta, on="ID", how="left")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["year"] = df["Date"].dt.year
    # chamber from ID file-stem (e.g. -commons/-lords, sejm/senat); '' if unicameral
    df["House"] = (df["ID"].str.replace(r"\.u\d+$", "", regex=True)
                   .str.replace(r"^ParlaMint-[A-Z-]+_", "", regex=True)
                   .str.replace(r"[0-9-]+", "", regex=True))
    houses = df["House"].value_counts()
    print("houses:", dict(houses))
    if len(houses) > 1:
        main_house = houses.idxmax()
        print(f"group tables restricted to largest house: {main_house!r}")
        df = df[df["House"] == main_house]
    N, T, R = f"N{w}", f"T{w}", f"R{w}"
    df = df.dropna(subset=[N, T])
    nchair = (df["Speaker_role"] == "Chairperson").sum()
    print(f"note: {nchair} chair speeches "
          f"({100*nchair/len(df):.1f}%) excluded from group tables below")
    # z-scores: global and within-year
    for col in (N, R):
        df["zg_" + col] = (df[col] - df[col].mean()) / df[col].std()
        df["zy_" + col] = df.groupby("year")[col].transform(
            lambda x: (x - x.mean()) / (x.std() if x.std() > 0 else 1))
    print(f"=== {args.cc}: {len(df)} speeches with NTR at w={w}, "
          f"{df['Date'].min().date()}..{df['Date'].max().date()}")
    print(f"corr(N,T)={df[N].corr(df[T]):.3f}  global slope R~N (Gamma)="
          f"{np.polyfit(df[N], df[R], 1)[0]:.3f}")

    # yearly aggregates incl. per-year Gamma
    def gamma(g):
        return np.polyfit(g[N], g[R], 1)[0] if len(g) > 200 else np.nan
    yr = df.groupby("year").apply(
        lambda g: pd.Series({"n": len(g), "meanN": g[N].mean(), "meanR": g[R].mean(),
                             "stdN": g[N].std(), "gamma": gamma(g),
                             "n_speakers": g["Speaker_ID"].nunique()}),
        include_groups=False)
    yr.to_csv(os.path.join(adir, f"yearly_w{w}.tsv"), sep="\t")
    print("\n--- yearly (n, meanN, gamma):")
    print(yr[["n", "meanN", "stdN", "gamma"]].round(3).to_string())

    # party status / orientation (within-year z to remove drift); chairs excluded
    reg = df[df["Speaker_role"] != "Chairperson"]
    for col in ["Party_status", "Party_orientation", "Speaker_gender", "Speaker_role"]:
        src = df if col == "Speaker_role" else reg
        agg = src.groupby(col).agg(n=(N, "size"), zN=("zy_" + N, "mean"),
                                   zR=("zy_" + R, "mean")).sort_values("n", ascending=False)
        agg.to_csv(os.path.join(adir, f"by_{col}_w{w}.tsv"), sep="\t")
        print(f"\n--- by {col}:")
        print(agg.head(10).round(3).to_string())

    # per-party per-era if eras given
    if args.eras:
        eras = []
        for tok in args.eras.split(","):
            span, name = tok.split(":")
            y0, y1 = span.split("-")
            eras.append((int(y0), int(y1), name))
        def era_of(y):
            for y0, y1, name in eras:
                if y0 <= y <= y1:
                    return name
            return "other"
        df["era"] = df["year"].map(era_of)
        agg = df.groupby(["era", "Party_status"]).agg(
            n=(N, "size"), zN=("zy_" + N, "mean"), zR=("zy_" + R, "mean"))
        agg.to_csv(os.path.join(adir, f"era_status_w{w}.tsv"), sep="\t")
        print("\n--- era x party status:")
        print(agg.round(3).to_string())
        eg = df.groupby("era").apply(
            lambda g: pd.Series({"n": len(g), "gamma": gamma(g),
                                 "meanN": g[N].mean(), "stdN": g[N].std()}),
            include_groups=False)
        eg.to_csv(os.path.join(adir, f"era_gamma_w{w}.tsv"), sep="\t")
        print("\n--- era gamma:")
        print(eg.round(3).to_string())

    # top parties
    agg = df.groupby("Speaker_party").agg(
        n=(N, "size"), zN=("zy_" + N, "mean"), zR=("zy_" + R, "mean"))
    agg = agg[agg["n"] > 1000].sort_values("zR", ascending=False)
    agg.to_csv(os.path.join(adir, f"by_party_w{w}.tsv"), sep="\t")
    print("\n--- parties (n>1000) by zR:")
    print(agg.round(3).to_string())

    # top speakers by resonance (min 200 speeches)
    agg = df.groupby(["Speaker_name", "Speaker_party"]).agg(
        n=(N, "size"), zN=("zy_" + N, "mean"), zR=("zy_" + R, "mean"))
    agg = agg[agg["n"] >= 200].sort_values("zR", ascending=False)
    agg.to_csv(os.path.join(adir, f"by_speaker_w{w}.tsv"), sep="\t")
    print("\n--- top 15 speakers by zR (n>=200):")
    print(agg.head(15).round(3).to_string())
    print("\n--- bottom 10 speakers by zR:")
    print(agg.tail(10).round(3).to_string())

    df.to_pickle(os.path.join(adir, f"joined_w{w}.pkl"))

if __name__ == "__main__":
    main()
