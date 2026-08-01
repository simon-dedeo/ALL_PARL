#!/usr/bin/env python3
"""Matched-population sequence tests for the full ALL_PARL corpus inventory.

This analysis has no hand-coded eras.  For each usable modeled corpus it
removes undated speeches and chairpersons before neighborhood construction,
computes global and annual novelty--resonance slopes, and compares
them with two complementary randomizations:

* speeches shuffled within sitting day (local conversational order);
* intact sitting days shuffled within calendar year (agenda chronology).

The ``speech_groups`` field is not semantically uniform across sources: it can
identify a chamber, legislative period, or proceeding type.  All groups are
therefore retained by default and NTR neighborhoods are constructed separately
inside each group.  The sole a-priori exception is the UK, where the target is
explicitly the House of Commons.  Permutations never move speeches across
groups.  Annual outputs use the same grouped full-sequence neighborhoods as the
global output.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ntr import load_theta  # noqa: E402


CHAMBER_OVERRIDES = {"GB": "commons"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def fingerprint(path: Path, with_hash: bool) -> dict[str, object]:
    stat = path.stat()
    record: dict[str, object] = {
        "path": str(path.resolve()), "size": stat.st_size, "mtime_ns": stat.st_mtime_ns
    }
    if with_hash:
        record["sha256"] = sha256(path)
    return record


def ntr_seq(theta: np.ndarray, window: int) -> tuple[np.ndarray, np.ndarray]:
    n, topics = theta.shape
    log_theta = np.log2(theta)
    negative_entropy = np.einsum("ij,ij->i", theta, log_theta)
    cumulative = np.vstack((np.zeros((1, topics)), np.cumsum(log_theta, axis=0)))
    novelty = np.full(n, np.nan)
    transience = np.full(n, np.nan)
    if n > window:
        idx = np.arange(window, n)
        prior = cumulative[idx] - cumulative[idx - window]
        novelty[idx] = negative_entropy[idx] - np.einsum(
            "ij,ij->i", theta[idx], prior
        ) / window
        idx = np.arange(0, n - window)
        future = cumulative[idx + window + 1] - cumulative[idx + 1]
        transience[idx] = negative_entropy[idx] - np.einsum(
            "ij,ij->i", theta[idx], future
        ) / window
    return novelty, transience


def slope(x: np.ndarray, y: np.ndarray, minimum: int = 300) -> float:
    valid = np.isfinite(x) & np.isfinite(y)
    if int(valid.sum()) < minimum:
        return np.nan
    xv, yv = x[valid], y[valid]
    centered = xv - xv.mean()
    denominator = float(np.dot(centered, centered))
    if denominator <= 0:
        return np.nan
    return float(np.dot(centered, yv - yv.mean()) / denominator)


def statistics(theta: np.ndarray, groups: np.ndarray, years: np.ndarray,
               window: int, report_years: np.ndarray) -> np.ndarray:
    """Pool slopes after constructing temporal context within each group."""
    novelty = np.full(len(theta), np.nan)
    transience = np.full(len(theta), np.nan)
    for group in pd.unique(groups):
        index = np.flatnonzero(groups == group)
        novelty[index], transience[index] = ntr_seq(theta[index], window)
    resonance = novelty - transience
    values = [slope(novelty, resonance)]
    values.extend(slope(novelty[years == year], resonance[years == year])
                  for year in report_years)
    return np.asarray(values, dtype=float)


def within_day_order(groups: np.ndarray, dates: np.ndarray,
                     rng: np.random.Generator) -> np.ndarray:
    """Shuffle speeches in place within group-date cells."""
    order = np.arange(len(dates))
    cells = pd.DataFrame({"group": groups, "date": dates}).groupby(
        ["group", "date"], sort=False, dropna=False).indices
    for index in cells.values():
        order[index] = rng.permutation(index)
    return order


def within_year_day_order(groups: np.ndarray, dates: np.ndarray,
                          years: np.ndarray,
                          rng: np.random.Generator) -> np.ndarray:
    """Shuffle intact days in place within each group-year stream."""
    order = np.arange(len(dates))
    cells = pd.DataFrame({"group": groups, "year": years}).groupby(
        ["group", "year"], sort=False, dropna=False).indices
    for index in cells.values():
        index = np.sort(index)
        local_dates = dates[index]
        starts = np.r_[0, np.flatnonzero(local_dates[1:] != local_dates[:-1]) + 1]
        day_blocks = np.split(index, starts[1:])
        shuffled = np.concatenate([day_blocks[j]
                                   for j in rng.permutation(len(day_blocks))])
        order[index] = shuffled
    return order


def permutation_summary(draws: np.ndarray, observed: np.ndarray) -> dict[str, np.ndarray]:
    means, lows, highs, p_greater, p_less, counts = [], [], [], [], [], []
    for column, value in enumerate(observed):
        sample = draws[:, column]
        sample = sample[np.isfinite(sample)]
        counts.append(len(sample))
        if not len(sample) or not np.isfinite(value):
            means.append(np.nan); lows.append(np.nan); highs.append(np.nan)
            p_greater.append(np.nan); p_less.append(np.nan)
            continue
        means.append(float(sample.mean()))
        lows.append(float(np.percentile(sample, 2.5)))
        highs.append(float(np.percentile(sample, 97.5)))
        p_greater.append(float(((sample >= value).sum() + 1) / (len(sample) + 1)))
        p_less.append(float(((sample <= value).sum() + 1) / (len(sample) + 1)))
    return {"mean": np.asarray(means), "lo": np.asarray(lows),
            "hi": np.asarray(highs), "p_greater": np.asarray(p_greater),
            "p_less": np.asarray(p_less), "n": np.asarray(counts, dtype=int)}


def load_population(base: Path, code: str, minimum_length: int,
                    chamber: str | None) -> tuple[dict[str, object], list[Path]]:
    corpus = base / "corpora" / code
    result = base / "results" / code
    document_path = corpus / "documents.txt"
    id_path = corpus / "speech_ids.txt"
    group_path = corpus / "speech_groups.txt"
    theta_path = result / "lda" / "theta.txt"
    metadata_path = corpus / "analysis_metadata.tsv.gz"
    if not metadata_path.exists():
        metadata_path = corpus / "speeches.tsv.gz"
    inputs = [document_path, id_path, group_path, metadata_path, theta_path]
    missing = [str(path) for path in inputs if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing inputs: " + ", ".join(missing))

    lengths = np.asarray([int(line.split(" ", 2)[1])
                          for line in document_path.open(encoding="utf-8")])
    ids = np.asarray([line.rstrip("\n") for line in id_path.open(encoding="utf-8")])
    groups = np.asarray([line.rstrip("\n") for line in group_path.open(encoding="utf-8")])
    theta = load_theta(str(theta_path))
    metadata = pd.read_csv(metadata_path, sep="\t", dtype=str, quoting=csv.QUOTE_NONE,
                           usecols=["ID", "Date", "Speaker_role"])
    if metadata["ID"].duplicated().any():
        raise ValueError(f"{code}: duplicate metadata IDs")
    metadata = metadata.set_index("ID").reindex(ids)
    if not (len(lengths) == len(ids) == len(groups) == len(theta)):
        raise ValueError(f"{code}: documents/IDs/groups/theta are not aligned")

    threshold = lengths >= minimum_length
    values, counts = np.unique(groups[threshold], return_counts=True)
    target = chamber or CHAMBER_OVERRIDES.get(code)
    if target is not None and target not in values:
        raise ValueError(f"{code}: requested group {target!r} is absent after filtering")
    dates_all = metadata["Date"].fillna("").str[:10].to_numpy()
    valid_date = np.asarray([len(value) == 10 and value[:4].isdigit()
                             for value in dates_all])
    roles = metadata["Speaker_role"].fillna("").to_numpy()
    chair = roles == "Chairperson"
    selected_before_date = threshold if target is None else threshold & (groups == target)
    selected = selected_before_date & valid_date & ~chair
    dates = dates_all[selected]
    selected_groups = groups[selected]
    years = np.asarray([int(value[:4]) for value in dates], dtype=int)
    backsteps = int(sum(np.sum(dates[selected_groups == group][1:] <
                               dates[selected_groups == group][:-1])
                        for group in pd.unique(selected_groups)))
    if backsteps:
        raise ValueError(f"{code}: {backsteps} within-group date reversals")
    day_counts = pd.DataFrame({"group": selected_groups, "date": dates}).groupby(
        ["group", "date"], sort=False, dropna=False).size().to_numpy()
    report_years = np.asarray(sorted(year for year in np.unique(years)
                                     if int((years == year).sum()) >= 300), dtype=int)
    record: dict[str, object] = {
        "code": code, "scope": "all_groups" if target is None else "selected_group",
        "target_group": target, "n_groups_at_threshold": int(len(values)),
        "group_counts_at_threshold": {str(v): int(n) for v, n in zip(values, counts)},
        "n_modeled": len(theta),
        "n_at_threshold_all_chambers": int(threshold.sum()),
        "n_target_before_date_role": int(selected_before_date.sum()),
        "n_missing_date_target": int((selected_before_date & ~valid_date).sum()),
        "n_chair_target_dated": int((selected_before_date & valid_date & chair).sum()),
        "n_analysis": int(selected.sum()), "role_missing_target": int(
            (selected_before_date & valid_date & (roles == "")).sum()),
        "first_date": str(dates[0]), "last_date": str(dates[-1]),
        "within_group_date_backsteps": backsteps, "n_group_days": int(len(day_counts)),
        "median_speeches_per_day": float(np.median(day_counts)),
        "singleton_day_share": float(np.mean(day_counts == 1)),
        "speech_permutable_share": float(day_counts[day_counts > 1].sum() / len(dates)),
        "report_years": report_years.tolist(),
        "theta": theta[selected], "groups": selected_groups,
        "dates": dates, "years": years,
    }
    return record, inputs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("code")
    parser.add_argument("--base", default=".")
    parser.add_argument("--window", type=int, default=36)
    parser.add_argument("--minlen", type=int, default=50)
    parser.add_argument("--nperm", type=int, default=500)
    parser.add_argument("--nperm-dayblocks", type=int, default=250)
    parser.add_argument("--seed", type=int, default=20260801)
    parser.add_argument("--chamber")
    parser.add_argument("--outdir", default="results/comparative_cognition")
    parser.add_argument("--hash-inputs", action="store_true")
    args = parser.parse_args()
    if args.nperm < 1 or args.nperm_dayblocks < 1:
        parser.error("both permutation counts must be positive")

    base = Path(args.base).expanduser().resolve()
    data, inputs = load_population(base, args.code, args.minlen, args.chamber)
    theta = data.pop("theta")
    groups = data.pop("groups")
    dates = data.pop("dates")
    years = data.pop("years")
    report_years = np.asarray(data["report_years"], dtype=int)
    observed = statistics(theta, groups, years, args.window, report_years)
    within_draws = np.full((args.nperm, len(observed)), np.nan)
    day_draws = np.full((args.nperm_dayblocks, len(observed)), np.nan)
    rng_within, rng_days = [np.random.default_rng(seed) for seed in
                            np.random.SeedSequence(args.seed).spawn(2)]
    for replicate in range(args.nperm):
        order = within_day_order(groups, dates, rng_within)
        within_draws[replicate] = statistics(theta[order], groups[order],
                                             years[order], args.window,
                                             report_years)
    for replicate in range(args.nperm_dayblocks):
        order = within_year_day_order(groups, dates, years, rng_days)
        day_draws[replicate] = statistics(theta[order], groups[order],
                                          years[order], args.window,
                                          report_years)
    within = permutation_summary(within_draws, observed)
    day = permutation_summary(day_draws, observed)

    labels: list[object] = ["ALL", *report_years.tolist()]
    rows = []
    for index, label in enumerate(labels):
        rows.append({
            "cc": args.code, "period": label,
            "n_speeches": data["n_analysis"] if label == "ALL" else int((years == label).sum()),
            "gamma": observed[index],
            "within_day_null_mean": within["mean"][index],
            "within_day_null_lo": within["lo"][index],
            "within_day_null_hi": within["hi"][index],
            "within_day_premium": observed[index] - within["mean"][index],
            "p_within_greater": within["p_greater"][index],
            "p_within_less": within["p_less"][index],
            "n_within": within["n"][index],
            "day_null_mean": day["mean"][index],
            "day_null_lo": day["lo"][index],
            "day_null_hi": day["hi"][index],
            "day_chronology_premium": observed[index] - day["mean"][index],
            "p_day_greater": day["p_greater"][index],
            "p_day_less": day["p_less"][index],
            "n_day": day["n"][index],
        })

    outdir = base / args.outdir
    outdir.mkdir(parents=True, exist_ok=True)
    stem = outdir / f"{args.code}_w{args.window}_h{args.minlen}"
    frame = pd.DataFrame(rows)
    frame.iloc[[0]].to_csv(f"{stem}.tsv", sep="\t", index=False)
    frame.iloc[1:].to_csv(f"{stem}_annual.tsv", sep="\t", index=False)
    script = Path(__file__)
    dependency = script.parent / "ntr.py"
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "args": vars(args), "dataset": data,
        "script": fingerprint(script, True),
        "dependencies": [fingerprint(dependency, True)],
        "estimands": {
            "within_day_premium": "observed Gamma minus mean after speech shuffles within date",
            "day_chronology_premium": "observed Gamma minus mean after intact-day shuffles within year",
        },
        "inputs": [fingerprint(path, args.hash_inputs) for path in inputs],
    }
    Path(f"{stem}.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(frame.to_string(index=False))
    print(f"wrote {stem}.tsv, {stem}_annual.tsv, and {stem}.json")


if __name__ == "__main__":
    main()
