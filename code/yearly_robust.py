#!/usr/bin/env python3
"""Annual matched-null NTR series and exploratory penalized change points."""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_robust as rr  # noqa: E402


def annual_gamma(theta, years, w, minimum):
    n, t = rr.ntr_seq(theta, w)
    r = n - t
    out = {}
    for year in np.unique(years[years > 0]):
        m = years == year
        out[int(year)] = rr.slope(n[m], r[m], minimum=minimum)
    return out


def changepoints(years, values, min_segment=4, penalty_mult=1.0):
    """Optimal partition of a short annual series under SSE + BIC-like penalty."""
    years = np.asarray(years, dtype=int)
    y = np.asarray(values, dtype=float)
    ok = np.isfinite(y)
    years, y = years[ok], y[ok]
    n = len(y)
    if n < 2 * min_segment:
        return {"years": years.tolist(), "break_years": [], "segments": []}
    cs = np.r_[0.0, np.cumsum(y)]
    cs2 = np.r_[0.0, np.cumsum(y * y)]

    def sse(i, j):
        count = j - i
        total = cs[j] - cs[i]
        return (cs2[j] - cs2[i]) - total * total / count

    variance = float(np.var(y, ddof=1)) if n > 1 else 0.0
    penalty = penalty_mult * np.log(n) * max(variance, 1e-12)
    dp = np.full(n + 1, np.inf)
    prev = np.full(n + 1, -1, dtype=int)
    dp[0] = -penalty
    for j in range(min_segment, n + 1):
        for i in range(0, j - min_segment + 1):
            if i and i < min_segment:
                continue
            if np.isfinite(dp[i]):
                cost = dp[i] + sse(i, j) + penalty
                if cost < dp[j]:
                    dp[j], prev[j] = cost, i
    ends, j = [], n
    while j > 0 and prev[j] >= 0:
        ends.append(j)
        j = prev[j]
    ends = sorted(ends)
    starts = [0] + ends[:-1]
    segments = [{"year_start": int(years[a]), "year_end": int(years[b - 1]),
                 "mean": float(np.mean(y[a:b])), "n_years": int(b - a)}
                for a, b in zip(starts, ends)]
    breaks = [int(years[e]) for e in ends[:-1]]
    return {"years": years.tolist(), "break_years": breaks,
            "segments": segments, "penalty": penalty,
            "penalty_rule": "multiplier * log(n_years) * annual variance",
            "min_segment": min_segment}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    global_base = os.environ.get("ALLPARL_BASE", os.path.expanduser("~/ALL_PARL"))
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--base", default=global_base)
    ap.add_argument("--w", type=int, default=36)
    ap.add_argument("--minlen", type=int, default=50)
    ap.add_argument("--minimum", type=int, default=300)
    ap.add_argument("--nperm", type=int, default=250)
    ap.add_argument("--seed", type=int, default=20260801)
    ap.add_argument("--min-segment", type=int, default=4)
    ap.add_argument("--penalty-mult", type=float, default=1.0)
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()
    rr.BASE = os.path.abspath(os.path.expanduser(args.base))
    d = rr.load_corpus(args.cc, args.minlen)
    theta, dates, years, chairs = d["theta"], d["dates"], d["years"], d["chairs"]
    theta, dates, years = theta[~chairs], dates[~chairs], years[~chairs]
    obs = annual_gamma(theta, years, args.w, args.minimum)
    null = {year: [] for year, value in obs.items() if np.isfinite(value)}
    rng = np.random.default_rng(np.random.SeedSequence(args.seed).spawn(1)[0])
    for _ in range(args.nperm):
        p = rr.day_permutation(theta, dates, rng)
        draw = annual_gamma(theta[p], years[p], args.w, args.minimum)
        for year in null:
            null[year].append(draw.get(year, np.nan))
    rows = []
    for year in sorted(null):
        draws = np.asarray(null[year], dtype=float)
        draws = draws[np.isfinite(draws)]
        mean = float(np.mean(draws))
        rows.append({"cc": args.cc, "year": year, "n_nonchair": int(np.sum(years == year)),
                     "gamma": obs[year], "null_mean": mean,
                     "excess": obs[year] - mean,
                     "null_lo": float(np.percentile(draws, 2.5)),
                     "null_hi": float(np.percentile(draws, 97.5)),
                     "p_greater": float(((draws >= obs[year]).sum() + 1) / (len(draws) + 1)),
                     "n_perm": len(draws)})
    frame = pd.DataFrame(rows)
    os.makedirs(args.outdir, exist_ok=True)
    stem = os.path.join(args.outdir, f"{args.cc}_yearly_w{args.w}_h{args.minlen}")
    frame.to_csv(stem + ".tsv", sep="\t", index=False)
    cps = {name: changepoints(frame.year, frame[name], args.min_segment, args.penalty_mult)
           for name in ("gamma", "excess")}
    cdir = os.path.join(rr.BASE, "corpora", args.cc)
    rdir = os.path.join(rr.BASE, "results", args.cc, "lda")
    inputs = [os.path.join(cdir, x) for x in
              ("documents.txt", "speech_ids.txt", "speech_groups.txt", "analysis_metadata.tsv.gz")]
    inputs.append(os.path.join(rdir, "theta.txt"))
    record = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "args": vars(args), "dataset": {k: v for k, v in d.items()
              if k not in ("theta", "groups", "dates", "years", "chairs", "era")},
              "change_points": cps, "script_sha256": sha256(__file__),
              "input_sha256": {os.path.relpath(p, rr.BASE): sha256(p) for p in inputs},
              "interpretation": "Exploratory mean-shift detection; era labels not used."}
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
        f.write("\n")
    print(frame.to_string(index=False))
    print(json.dumps(cps, indent=2))


if __name__ == "__main__":
    main()
