#!/usr/bin/env python3
"""Sequence-aware novelty and uptake by parliamentary speaker type.

The script extends Barron et al.'s category-level z(N), z(R), and excess
resonance to government/opposition roles.  It also estimates directed
source-to-recipient resonance and matched within-day order nulls.

Unknown power labels remain in the conversational context but are not treated
as government or opposition observations.  Chairs, undated speeches, and
short documents are removed before neighborhoods are constructed.  No context
or permutation crosses a corpus group.  The UK target is the Commons.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from ntr import load_theta


POWER = ("Coalition", "Opposition")
MISSING = {"", "-", "NA", "N/A", "nan", "None"}
CHAMBER_OVERRIDES = {"GB": "commons"}
METRICS = (
    "novelty_z",
    "resonance_z",
    "excess_resonance",
    "directed_to_coalition_z",
    "directed_to_opposition_z",
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def usable(values: pd.Series | np.ndarray) -> np.ndarray:
    x = pd.Series(values, copy=False).fillna("").astype(str).str.strip()
    return ~x.isin(MISSING).to_numpy()


def ntr_precomputed(theta: np.ndarray, log_theta: np.ndarray,
                    neg_entropy: np.ndarray, window: int) -> tuple[np.ndarray, np.ndarray]:
    n, topics = theta.shape
    novelty = np.full(n, np.nan)
    transience = np.full(n, np.nan)
    if n <= window:
        return novelty, transience
    cumulative = np.vstack((np.zeros((1, topics)), np.cumsum(log_theta, axis=0)))
    idx = np.arange(window, n)
    prior = cumulative[idx] - cumulative[idx - window]
    novelty[idx] = neg_entropy[idx] - np.einsum("ij,ij->i", theta[idx], prior) / window
    idx = np.arange(0, n - window)
    future = cumulative[idx + window + 1] - cumulative[idx + 1]
    transience[idx] = neg_entropy[idx] - np.einsum("ij,ij->i", theta[idx], future) / window
    return novelty, transience


def directed_resonance(theta: np.ndarray, log_theta: np.ndarray,
                       neg_entropy: np.ndarray, target: np.ndarray,
                       window: int, minimum_target: int) -> np.ndarray:
    """Past-minus-future KL to one recipient type inside a position horizon."""
    n, topics = theta.shape
    out = np.full(n, np.nan)
    if n <= window:
        return out
    weights = target.astype(float)
    weighted_log = log_theta * weights[:, None]
    csum = np.vstack((np.zeros((1, topics)), np.cumsum(weighted_log, axis=0)))
    ccount = np.r_[0.0, np.cumsum(weights)]
    idx = np.arange(window, n - window)
    prior_count = ccount[idx] - ccount[idx - window]
    future_count = ccount[idx + window + 1] - ccount[idx + 1]
    valid = (prior_count >= minimum_target) & (future_count >= minimum_target)
    idx = idx[valid]
    if not len(idx):
        return out
    prior = csum[idx] - csum[idx - window]
    future = csum[idx + window + 1] - csum[idx + 1]
    n_target = neg_entropy[idx] - np.einsum("ij,ij->i", theta[idx], prior) / prior_count[valid]
    t_target = neg_entropy[idx] - np.einsum("ij,ij->i", theta[idx], future) / future_count[valid]
    out[idx] = n_target - t_target
    return out


def cell_standardize(raw: dict[str, np.ndarray], groups: np.ndarray,
                     years: np.ndarray, minimum_cell: int) -> dict[str, np.ndarray]:
    n = len(years)
    result = {name: np.full(n, np.nan) for name in METRICS}
    frame = pd.DataFrame({"group": groups, "year": years})
    for index in frame.groupby(["group", "year"], sort=False).indices.values():
        index = np.asarray(index)
        n_raw, r_raw = raw["novelty"][index], raw["resonance"][index]
        valid = np.isfinite(n_raw) & np.isfinite(r_raw)
        if int(valid.sum()) >= minimum_cell:
            use = index[valid]
            nz = (n_raw[valid] - n_raw[valid].mean()) / n_raw[valid].std(ddof=0)
            rz = (r_raw[valid] - r_raw[valid].mean()) / r_raw[valid].std(ddof=0)
            result["novelty_z"][use] = nz
            result["resonance_z"][use] = rz
            denom = float(np.dot(nz, nz))
            beta = float(np.dot(nz, rz) / denom) if denom > 0 else np.nan
            result["excess_resonance"][use] = rz - beta * nz
        for target_name, result_name in (
            ("directed_coalition", "directed_to_coalition_z"),
            ("directed_opposition", "directed_to_opposition_z"),
        ):
            values = raw[target_name][index]
            good = np.isfinite(values)
            if int(good.sum()) >= minimum_cell:
                use = index[good]
                sd = values[good].std(ddof=0)
                if sd > 0:
                    result[result_name][use] = (values[good] - values[good].mean()) / sd
    return result


def compute_metrics(theta: np.ndarray, groups: np.ndarray, years: np.ndarray,
                    power: np.ndarray, window: int, minimum_target: int,
                    minimum_cell: int) -> dict[str, np.ndarray]:
    n = len(theta)
    raw = {name: np.full(n, np.nan) for name in
           ("novelty", "resonance", "directed_coalition", "directed_opposition")}
    log_theta = np.log2(theta)
    neg_entropy = np.einsum("ij,ij->i", theta, log_theta)
    for group in pd.unique(groups):
        index = np.flatnonzero(groups == group)
        local_theta = theta[index]
        local_log = log_theta[index]
        local_entropy = neg_entropy[index]
        novelty, transience = ntr_precomputed(
            local_theta, local_log, local_entropy, window)
        raw["novelty"][index] = novelty
        raw["resonance"][index] = novelty - transience
        raw["directed_coalition"][index] = directed_resonance(
            local_theta, local_log, local_entropy,
            power[index] == "Coalition", window, minimum_target)
        raw["directed_opposition"][index] = directed_resonance(
            local_theta, local_log, local_entropy,
            power[index] == "Opposition", window, minimum_target)
    return cell_standardize(raw, groups, years, minimum_cell)


def within_day_order(groups: np.ndarray, dates: np.ndarray,
                     rng: np.random.Generator) -> np.ndarray:
    order = np.arange(len(dates))
    cells = pd.DataFrame({"group": groups, "date": dates}).groupby(
        ["group", "date"], sort=False, dropna=False).indices
    for index in cells.values():
        order[index] = rng.permutation(index)
    return order


def gap_by_cells(values: np.ndarray, power: np.ndarray, groups: np.ndarray,
                 years: np.ndarray, minimum_type: int) -> float:
    frame = pd.DataFrame({"group": groups, "year": years})
    gaps = []
    for index in frame.groupby(["group", "year"], sort=False).indices.values():
        index = np.asarray(index)
        means = []
        for label in POWER:
            keep = index[(power[index] == label) & np.isfinite(values[index])]
            means.append(float(values[keep].mean()) if len(keep) >= minimum_type else np.nan)
        if np.isfinite(means).all():
            gaps.append(means[1] - means[0])
    return float(np.mean(gaps)) if gaps else np.nan


def cross_direction_gap(metrics: dict[str, np.ndarray], power: np.ndarray,
                        groups: np.ndarray, years: np.ndarray,
                        minimum_type: int) -> float:
    """Opposition->government minus government->opposition resonance."""
    frame = pd.DataFrame({"group": groups, "year": years})
    gaps = []
    for index in frame.groupby(["group", "year"], sort=False).indices.values():
        index = np.asarray(index)
        og = index[(power[index] == "Opposition") &
                   np.isfinite(metrics["directed_to_coalition_z"][index])]
        go = index[(power[index] == "Coalition") &
                   np.isfinite(metrics["directed_to_opposition_z"][index])]
        if len(og) >= minimum_type and len(go) >= minimum_type:
            gaps.append(float(metrics["directed_to_coalition_z"][og].mean() -
                              metrics["directed_to_opposition_z"][go].mean()))
    return float(np.mean(gaps)) if gaps else np.nan


def innovation_reward_cells(metrics: dict[str, np.ndarray], power: np.ndarray,
                            groups: np.ndarray, years: np.ndarray,
                            minimum_type: int) -> pd.DataFrame:
    """Role-specific resonance-on-novelty slope in each group-year."""
    frame = pd.DataFrame({"group": groups, "year": years})
    rows = []
    for (group, year), index in frame.groupby(
            ["group", "year"], sort=False).indices.items():
        index = np.asarray(index)
        for label in POWER:
            keep = index[(power[index] == label) &
                         np.isfinite(metrics["novelty_z"][index]) &
                         np.isfinite(metrics["resonance_z"][index])]
            if len(keep) < minimum_type:
                continue
            x = metrics["novelty_z"][keep]
            y = metrics["resonance_z"][keep]
            x = x - x.mean()
            y = y - y.mean()
            denominator = float(np.dot(x, x))
            if denominator <= 0:
                continue
            rows.append({
                "group": group, "year": int(year), "Party_status": label,
                "innovation_reward_slope": float(np.dot(x, y) / denominator),
                "n_speeches": int(len(keep)),
            })
    return pd.DataFrame(rows)


def annualize_innovation_reward(cells: pd.DataFrame) -> pd.DataFrame:
    if cells.empty:
        return pd.DataFrame(columns=[
            "year", "Party_status", "innovation_reward_slope",
            "n_speeches", "n_groups"])
    return cells.groupby(["year", "Party_status"], as_index=False).agg(
        innovation_reward_slope=("innovation_reward_slope", "mean"),
        n_speeches=("n_speeches", "sum"),
        n_groups=("group", "nunique"),
    )


def innovation_reward_gap(cells: pd.DataFrame) -> float:
    if cells.empty:
        return np.nan
    wide = cells.pivot(index=["group", "year"], columns="Party_status",
                       values="innovation_reward_slope")
    if not set(POWER).issubset(wide.columns):
        return np.nan
    gap = wide["Opposition"] - wide["Coalition"]
    return float(gap.mean()) if gap.notna().any() else np.nan


def aggregate_rows(code: str, metrics: dict[str, np.ndarray],
                   null_metrics: dict[str, np.ndarray], metadata: pd.DataFrame,
                   groups: np.ndarray, years: np.ndarray, level: str,
                   minimum: int) -> pd.DataFrame:
    data = metadata.copy()
    data["group"] = groups
    data["year"] = years
    if level == "power":
        keys = ["year", "Party_status"]
        label = "Party_status"
    elif level == "party":
        keys = ["year", "Speaker_party", "Party_status"]
        label = "Speaker_party"
    elif level == "speaker":
        keys = ["year", "speaker_key", "Party_status"]
        label = "speaker_key"
    elif level == "minister":
        keys = ["year", "Speaker_minister", "Party_status"]
        label = "Speaker_minister"
    elif level == "orientation":
        keys = ["year", "orientation_binary", "Party_status"]
        label = "orientation_binary"
    elif level == "mp":
        keys = ["year", "Speaker_MP", "Party_status"]
        label = "Speaker_MP"
    elif level == "gender":
        keys = ["year", "Speaker_gender", "Party_status"]
        label = "Speaker_gender"
    else:
        raise ValueError(level)
    frames = []
    valid_label = usable(data[label])
    valid_power = data["Party_status"].isin(POWER).to_numpy()
    subset = data.loc[valid_label & valid_power]
    for key, index in subset.groupby(keys, sort=True).groups.items():
        index = np.asarray(index, dtype=int)
        if len(index) < minimum:
            continue
        row = {"cc": code, "n_speeches": len(index)}
        if not isinstance(key, tuple):
            key = (key,)
        row.update(dict(zip(keys, key)))
        row["n_groups"] = int(pd.Series(groups[index]).nunique())
        for name in METRICS:
            obs = metrics[name][index]
            nul = null_metrics[name][index]
            row[name] = float(np.nanmean(obs)) if np.isfinite(obs).any() else np.nan
            row[name + "_null"] = float(np.nanmean(nul)) if np.isfinite(nul).any() else np.nan
            excess = obs - nul
            row[name + "_sequence_excess"] = (
                float(np.nanmean(excess)) if np.isfinite(excess).any() else np.nan)
            row[name + "_n"] = int(np.isfinite(obs).sum())
        frames.append(row)
    return pd.DataFrame(frames)


def load_population(base: Path, code: str, minimum_length: int,
                    chamber: str | None) -> tuple[dict[str, object], list[Path]]:
    corpus, result = base / "corpora" / code, base / "results" / code
    paths = {
        "documents": corpus / "documents.txt",
        "ids": corpus / "speech_ids.txt",
        "groups": corpus / "speech_groups.txt",
        "theta": result / "lda" / "theta.txt",
        "metadata": corpus / "speeches.tsv.gz",
    }
    if not paths["metadata"].exists():
        paths["metadata"] = corpus / "analysis_metadata.tsv.gz"
    missing = [str(path) for path in paths.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing inputs: " + ", ".join(missing))
    lengths = np.asarray([int(line.split(" ", 2)[1]) for line in paths["documents"].open()])
    ids = np.asarray([line.rstrip("\n") for line in paths["ids"].open()])
    groups = np.asarray([line.rstrip("\n") for line in paths["groups"].open()])
    theta = load_theta(str(paths["theta"]))
    required_columns = [
        "ID", "Date", "Speaker_role", "Speaker_ID", "Speaker_name",
        "Speaker_party", "Speaker_party_name", "Party_status",
    ]
    optional_columns = [
        "Speaker_MP", "Speaker_minister", "Party_orientation", "Speaker_gender",
    ]
    available_columns = pd.read_csv(
        paths["metadata"], sep="\t", dtype=str, quoting=csv.QUOTE_NONE,
        nrows=0,
    ).columns.tolist()
    missing_required = sorted(set(required_columns) - set(available_columns))
    if missing_required:
        raise ValueError(
            f"{code}: metadata lacks required columns: {', '.join(missing_required)}")
    read_columns = required_columns + [
        column for column in optional_columns if column in available_columns]
    metadata = pd.read_csv(paths["metadata"], sep="\t", dtype=str,
                           quoting=csv.QUOTE_NONE, usecols=read_columns)
    for column in optional_columns:
        if column not in metadata:
            metadata[column] = ""
    if metadata.ID.duplicated().any():
        raise ValueError(f"{code}: duplicate metadata IDs")
    metadata = metadata.set_index("ID").reindex(ids)
    if not (len(lengths) == len(ids) == len(groups) == len(theta) == len(metadata)):
        raise ValueError(f"{code}: documents/IDs/groups/theta/metadata misaligned")
    dates = metadata.Date.fillna("").str[:10].to_numpy()
    valid_date = np.asarray([len(value) == 10 and value[:4].isdigit() for value in dates])
    selected = (lengths >= minimum_length) & valid_date & metadata.Speaker_role.ne(
        "Chairperson").to_numpy()
    target = chamber or CHAMBER_OVERRIDES.get(code)
    if target is not None:
        if target not in groups[selected]:
            raise ValueError(f"{code}: requested group {target!r} absent")
        selected &= groups == target
    metadata = metadata.loc[selected].reset_index()
    speaker = metadata.Speaker_ID.fillna("").astype(str).str.strip()
    fallback = metadata.Speaker_name.fillna("").astype(str).str.strip()
    metadata["speaker_key"] = speaker.where(~speaker.isin(MISSING), fallback)
    party = metadata.Speaker_party.fillna("").astype(str).str.strip()
    party_fallback = metadata.Speaker_party_name.fillna("").astype(str).str.strip()
    metadata["Speaker_party"] = party.where(~party.isin(MISSING), party_fallback)
    orientation = metadata.Party_orientation.fillna("").astype(str).str.lower()
    has_left = orientation.str.contains("left")
    has_right = orientation.str.contains("right")
    metadata["orientation_binary"] = np.where(
        has_left & ~has_right, "Left",
        np.where(has_right & ~has_left, "Right", ""))
    selected_groups = groups[selected]
    selected_dates = dates[selected]
    years = np.asarray([int(value[:4]) for value in selected_dates])
    backsteps = int(sum(np.sum(selected_dates[selected_groups == group][1:] <
                               selected_dates[selected_groups == group][:-1])
                        for group in pd.unique(selected_groups)))
    if backsteps:
        raise ValueError(f"{code}: {backsteps} within-group date reversals")
    return {
        "theta": theta[selected], "groups": selected_groups,
        "dates": selected_dates, "years": years, "metadata": metadata,
        "n_modeled": len(theta), "n_selected": int(selected.sum()),
        "target_group": target,
        "metadata_source": str(paths["metadata"].relative_to(base)),
        "metadata_columns_available": available_columns,
        "metadata_columns_missing_optional": sorted(
            set(optional_columns) - set(available_columns)),
        "first_date": str(selected_dates[0]),
        "last_date": str(selected_dates[-1]),
    }, list(paths.values())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("code")
    parser.add_argument("--base", default=".")
    parser.add_argument("--window", type=int, default=36)
    parser.add_argument("--minlen", type=int, default=50)
    parser.add_argument("--minimum-target", type=int, default=3)
    parser.add_argument("--minimum-cell", type=int, default=100)
    parser.add_argument("--minimum-type", type=int, default=30)
    parser.add_argument("--nperm", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20260802)
    parser.add_argument("--chamber")
    parser.add_argument("--outdir", default="results/speaker_identity")
    parser.add_argument("--hash-inputs", action="store_true")
    args = parser.parse_args()
    if args.nperm < 1:
        parser.error("--nperm must be positive")
    base = Path(args.base).expanduser().resolve()
    data, inputs = load_population(base, args.code, args.minlen, args.chamber)
    theta = data.pop("theta")
    groups = data.pop("groups")
    dates = data.pop("dates")
    years = data.pop("years")
    metadata = data.pop("metadata")
    power = metadata.Party_status.fillna("").to_numpy()
    observed = compute_metrics(theta, groups, years, power, args.window,
                               args.minimum_target, args.minimum_cell)
    null_sum = {name: np.zeros(len(theta)) for name in METRICS}
    null_count = {name: np.zeros(len(theta), dtype=np.int32) for name in METRICS}
    observed_reward_cells = innovation_reward_cells(
        observed, power, groups, years, args.minimum_type)
    observed_reward_annual = annualize_innovation_reward(observed_reward_cells)
    gap_names = list(METRICS) + ["cross_direction", "innovation_reward_slope"]
    observed_gaps = {
        name: (cross_direction_gap(observed, power, groups, years, args.minimum_type)
               if name == "cross_direction" else
               innovation_reward_gap(observed_reward_cells)
               if name == "innovation_reward_slope" else
               gap_by_cells(observed[name], power, groups, years, args.minimum_type))
        for name in gap_names
    }
    gap_draws = {name: np.full(args.nperm, np.nan) for name in gap_names}
    reward_null_sum: defaultdict[tuple[int, str], float] = defaultdict(float)
    reward_null_count: defaultdict[tuple[int, str], int] = defaultdict(int)
    rng = np.random.default_rng(args.seed)
    for replicate in range(args.nperm):
        order = within_day_order(groups, dates, rng)
        permuted = compute_metrics(theta[order], groups, years, power[order],
                                   args.window, args.minimum_target,
                                   args.minimum_cell)
        for name in METRICS:
            values = permuted[name]
            good = np.isfinite(values)
            original = order[good]
            null_sum[name][original] += values[good]
            null_count[name][original] += 1
            gap_draws[name][replicate] = gap_by_cells(
                values, power[order], groups, years, args.minimum_type)
        gap_draws["cross_direction"][replicate] = cross_direction_gap(
            permuted, power[order], groups, years, args.minimum_type)
        permuted_reward_cells = innovation_reward_cells(
            permuted, power[order], groups, years, args.minimum_type)
        gap_draws["innovation_reward_slope"][replicate] = (
            innovation_reward_gap(permuted_reward_cells))
        for row in annualize_innovation_reward(permuted_reward_cells).itertuples():
            key = (int(row.year), str(row.Party_status))
            reward_null_sum[key] += float(row.innovation_reward_slope)
            reward_null_count[key] += 1
        if (replicate + 1) % 10 == 0:
            print(f"{args.code}: permutation {replicate + 1}/{args.nperm}", flush=True)
    null_mean = {}
    for name in METRICS:
        null_mean[name] = np.divide(null_sum[name], null_count[name],
                                    out=np.full(len(theta), np.nan),
                                    where=null_count[name] > 0)

    outdir = base / args.outdir
    outdir.mkdir(parents=True, exist_ok=True)
    stems = {}
    for level, minimum in (("power", args.minimum_type), ("party", 10),
                           ("speaker", 5), ("minister", args.minimum_type),
                           ("orientation", args.minimum_type),
                           ("mp", args.minimum_type), ("gender", args.minimum_type)):
        frame = aggregate_rows(args.code, observed, null_mean, metadata,
                               groups, years, level, minimum)
        path = outdir / f"{args.code}_w{args.window}_h{args.minlen}_{level}_annual.tsv.gz"
        frame.to_csv(path, sep="\t", index=False, compression={"method": "gzip", "mtime": 0})
        stems[level] = path

    reward_rows = []
    for row in observed_reward_annual.itertuples():
        key = (int(row.year), str(row.Party_status))
        count = reward_null_count[key]
        null = reward_null_sum[key] / count if count else np.nan
        reward_rows.append({
            "cc": args.code, "year": int(row.year),
            "Party_status": str(row.Party_status),
            "n_speeches": int(row.n_speeches), "n_groups": int(row.n_groups),
            "innovation_reward_slope": float(row.innovation_reward_slope),
            "innovation_reward_slope_null": null,
            "innovation_reward_slope_sequence_excess": (
                float(row.innovation_reward_slope) - null),
            "nperm": count,
        })
    reward_path = outdir / (
        f"{args.code}_w{args.window}_h{args.minlen}_reward_annual.tsv.gz")
    pd.DataFrame(reward_rows).to_csv(
        reward_path, sep="\t", index=False,
        compression={"method": "gzip", "mtime": 0})
    stems["reward"] = reward_path

    gap_rows = []
    for name in gap_names:
        draws = gap_draws[name]
        draws = draws[np.isfinite(draws)]
        value = observed_gaps[name]
        gap_rows.append({
            "cc": args.code, "metric": name, "opposition_minus_coalition": value,
            "null_mean": float(draws.mean()) if len(draws) else np.nan,
            "sequence_excess": value - float(draws.mean()) if len(draws) else np.nan,
            "null_lo": float(np.percentile(draws, 2.5)) if len(draws) else np.nan,
            "null_hi": float(np.percentile(draws, 97.5)) if len(draws) else np.nan,
            "p_greater": float(((draws >= value).sum() + 1) / (len(draws) + 1))
            if len(draws) and np.isfinite(value) else np.nan,
            "p_less": float(((draws <= value).sum() + 1) / (len(draws) + 1))
            if len(draws) and np.isfinite(value) else np.nan,
            "nperm": len(draws),
        })
    gaps_path = outdir / f"{args.code}_w{args.window}_h{args.minlen}_gaps.tsv"
    pd.DataFrame(gap_rows).to_csv(gaps_path, sep="\t", index=False)
    manifest = {
        "schema": "allparl-speaker-identity-v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "args": vars(args), "population": data,
        "power_counts": pd.Series(power).value_counts(dropna=False).to_dict(),
        "script_sha256": sha256(Path(__file__)),
        "dependency_sha256": {"code/ntr.py": sha256(Path(__file__).with_name("ntr.py"))},
        "inputs": {str(path.relative_to(base)): {
            "size": path.stat().st_size,
            **({"sha256": sha256(path)} if args.hash_inputs else {})}
            for path in inputs},
        "outputs": {level: str(path.relative_to(base)) for level, path in stems.items()},
        "gap_output": str(gaps_path.relative_to(base)),
        "interpretation": {
            "novelty": "within-group-year standardized departure from the preceding window",
            "excess_resonance": "Barron-style z(R) residual after z(N), within group-year",
            "directed": "past-minus-future KL to one labeled recipient type inside the position window",
            "sequence_excess": "observed value minus within-group-day speech-order null mean",
            "boundary": "published transcript dependence; not persuasion, listening, or policy influence",
        },
    }
    manifest_path = outdir / f"{args.code}_w{args.window}_h{args.minlen}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(pd.DataFrame(gap_rows).to_string(index=False))
    print(f"wrote {manifest_path}")


if __name__ == "__main__":
    main()
