#!/usr/bin/env python3
"""Comparative, switcher, crisis, and democratic-institutions synthesis."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests


CODES = "AT BA BE BG CZ DK ES ES-CT ES-GA ES-PV FI FR GB GR HR HU IT LV NL PL PT RS SI TR UA".split()
SUBNATIONAL = {"ES-CT", "ES-GA", "ES-PV"}
KNOWN_INVALID_POWER = {"HR"}
POWER = ("Coalition", "Opposition")
SPEECH_METRICS = (
    "novelty_z", "resonance_z", "excess_resonance",
    "directed_to_coalition_z", "directed_to_opposition_z",
)
PRIMARY_PANEL = ("novelty_z_gap", "reward_gap", "opp_to_gov", "cross_direction")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def bootstrap(values: np.ndarray, function, rng: np.random.Generator,
              draws: int = 20000) -> tuple[float, float]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if len(values) < 2:
        return np.nan, np.nan
    result = np.empty(draws)
    for start in range(0, draws, 1000):
        stop = min(start + 1000, draws)
        sample = rng.choice(values, size=(stop - start, len(values)), replace=True)
        result[start:stop] = function(sample, axis=1)
    return tuple(np.percentile(result, [2.5, 97.5]))


def comparative_summary(gaps: pd.DataFrame, seed: int) -> pd.DataFrame:
    rows = []
    for sample, keep in (
        ("all_legislatures", np.ones(len(gaps), dtype=bool)),
        ("primary_no_known_invalid", ~gaps.cc.isin(KNOWN_INVALID_POWER)),
        ("national_primary", ~gaps.cc.isin(SUBNATIONAL | KNOWN_INVALID_POWER)),
    ):
        for number, (metric, frame) in enumerate(gaps.loc[keep].groupby("metric")):
            x = frame.sequence_excess.dropna().to_numpy()
            lo, hi = bootstrap(x, np.median, np.random.default_rng(seed + number))
            positive = int((x > 0).sum())
            sign_p = stats.binomtest(positive, len(x), .5).pvalue if len(x) else np.nan
            two_sided = np.minimum(1.0, 2 * np.minimum(frame.p_greater, frame.p_less))
            rows.append({
                "sample": sample, "metric": metric, "n_systems": len(x),
                "median_sequence_excess": float(np.median(x)),
                "median_ci_lo": lo, "median_ci_hi": hi,
                "mean_sequence_excess": float(np.mean(x)),
                "positive_systems": positive, "negative_systems": int((x < 0).sum()),
                "sign_test_p": sign_p,
                "permutation_positive_p05": int(((frame.sequence_excess > 0) & (two_sided <= .05)).sum()),
                "permutation_negative_p05": int(((frame.sequence_excess < 0) & (two_sided <= .05)).sum()),
            })
    out = pd.DataFrame(rows)
    out["sign_test_p_holm_within_sample"] = np.nan
    for _, index in out.groupby("sample").groups.items():
        out.loc[index, "sign_test_p_holm_within_sample"] = multipletests(
            out.loc[index, "sign_test_p"], method="holm")[1]
    return out


def annual_role_panel(root: Path) -> pd.DataFrame:
    rows = []
    for code in CODES:
        power = pd.read_csv(
            root / f"results/speaker_identity/{code}_w36_h50_power_annual.tsv.gz",
            sep="\t")
        power = power[power.Party_status.isin(POWER)]
        for year, cell in power.groupby("year"):
            if set(cell.Party_status) != set(POWER):
                continue
            cell = cell.set_index("Party_status")
            row = {"cc": code, "year": int(year)}
            for metric in SPEECH_METRICS:
                column = metric + "_sequence_excess"
                row[metric + "_gap"] = (
                    cell.loc["Opposition", column] - cell.loc["Coalition", column])
            row["opp_to_gov"] = cell.loc[
                "Opposition", "directed_to_coalition_z_sequence_excess"]
            row["gov_to_opp"] = cell.loc[
                "Coalition", "directed_to_opposition_z_sequence_excess"]
            row["cross_direction"] = row["opp_to_gov"] - row["gov_to_opp"]
            row["labeled_speeches"] = int(cell.n_speeches.sum())
            rows.append(row)
        reward = pd.read_csv(
            root / f"results/speaker_identity/{code}_w36_h50_reward_annual.tsv.gz",
            sep="\t")
        reward = reward[reward.Party_status.isin(POWER)]
        reward_rows = []
        for year, cell in reward.groupby("year"):
            if set(cell.Party_status) != set(POWER):
                continue
            cell = cell.set_index("Party_status")
            reward_rows.append({
                "cc": code, "year": int(year),
                "reward_gap": cell.loc[
                    "Opposition", "innovation_reward_slope_sequence_excess"] -
                    cell.loc["Coalition", "innovation_reward_slope_sequence_excess"],
                "coalition_reward": cell.loc[
                    "Coalition", "innovation_reward_slope_sequence_excess"],
                "opposition_reward": cell.loc[
                    "Opposition", "innovation_reward_slope_sequence_excess"],
            })
        if reward_rows:
            reward_frame = pd.DataFrame(reward_rows).set_index(["cc", "year"])
            for row in rows:
                if row["cc"] != code:
                    continue
                key = (code, row["year"])
                if key in reward_frame.index:
                    row.update(reward_frame.loc[key].to_dict())
    return pd.DataFrame(rows).sort_values(["cc", "year"]).reset_index(drop=True)


def two_way_fe(frame: pd.DataFrame, outcome: str, entity: str,
               time: str) -> dict[str, float]:
    use = frame[[outcome, "is_opposition", entity, time]].dropna().copy()
    values = use[[outcome, "is_opposition"]].to_numpy(float)
    for _ in range(200):
        previous = values.copy()
        temp = pd.DataFrame(values, columns=["y", "d"], index=use.index)
        values -= temp.groupby(use[entity]).transform("mean").to_numpy()
        temp = pd.DataFrame(values, columns=["y", "d"], index=use.index)
        values -= temp.groupby(use[time]).transform("mean").to_numpy()
        if np.max(np.abs(values - previous)) < 1e-11:
            break
    y, d = values[:, 0], values[:, 1]
    denominator = float(np.dot(d, d))
    if denominator <= 1e-14:
        return {"estimate": np.nan, "se": np.nan, "p": np.nan}
    estimate = float(np.dot(d, y) / denominator)
    residual = y - estimate * d
    scores = pd.Series(d * residual).groupby(use[entity].to_numpy()).sum().to_numpy()
    clusters = len(scores)
    variance = (scores @ scores) / denominator ** 2
    if clusters > 1:
        variance *= clusters / (clusters - 1)
    se = float(np.sqrt(variance))
    p = float(2 * stats.t.sf(abs(estimate / se), clusters - 1)) if se > 0 else np.nan
    return {"estimate": estimate, "se": se, "p": p,
            "n_rows": len(use), "n_entities": use[entity].nunique(),
            "n_time_cells": use[time].nunique()}


def fixed_effect_regression(frame: pd.DataFrame, outcome: str, predictor: str,
                            effects: list[str], cluster: str,
                            rng: np.random.Generator,
                            bootstrap_draws: int = 9999) -> dict[str, float]:
    """One-regressor FE model with cluster sandwich and null-imposed wild p."""
    columns = list(dict.fromkeys([outcome, predictor, cluster] + effects))
    use = frame[columns].dropna().copy()
    values = use[[outcome, predictor]].to_numpy(float)
    for _ in range(200):
        previous = values.copy()
        for effect in effects:
            temp = pd.DataFrame(values, columns=["y", "x"], index=use.index)
            values -= temp.groupby(use[effect]).transform("mean").to_numpy()
        if np.max(np.abs(values - previous)) < 1e-11:
            break
    y, x = values[:, 0], values[:, 1]
    denominator = float(np.dot(x, x))
    if denominator <= 1e-14:
        return {"estimate": np.nan, "se": np.nan, "cluster_t_p": np.nan,
                "wild_cluster_p": np.nan, "ci_lo": np.nan, "ci_hi": np.nan}
    estimate = float(np.dot(x, y) / denominator)
    residual = y - estimate * x
    cluster_values = use[cluster].to_numpy()
    score = pd.Series(x * residual).groupby(cluster_values).sum()
    clusters = len(score)
    variance = float(score.to_numpy() @ score.to_numpy()) / denominator ** 2
    if clusters > 1:
        variance *= clusters / (clusters - 1)
    se = float(np.sqrt(variance))
    cluster_t_p = float(2 * stats.t.sf(abs(estimate / se), clusters - 1)) if se > 0 else np.nan
    critical = stats.t.ppf(.975, clusters - 1) if clusters > 1 else np.nan
    # Restricted (beta=0) score bootstrap with one Rademacher draw per system.
    null_score = pd.Series(x * y).groupby(cluster_values).sum().to_numpy()
    if not np.isfinite(null_score).all():
        raise FloatingPointError("non-finite restricted cluster score")
    signs = rng.choice((-1.0, 1.0), size=(bootstrap_draws, clusters))
    # An explicit reduction avoids platform BLAS instability observed for this
    # very short, wide-by-vector product on Apple Accelerate.
    null_draws = np.sum(signs * null_score[None, :], axis=1) / denominator
    if not np.isfinite(null_draws).all():
        raise FloatingPointError("non-finite wild-cluster coefficient draw")
    wild_p = float((1 + (np.abs(null_draws) >= abs(estimate)).sum()) /
                   (bootstrap_draws + 1))
    return {
        "estimate": estimate, "se": se, "cluster_t_p": cluster_t_p,
        "wild_cluster_p": wild_p, "ci_lo": estimate - critical * se,
        "ci_hi": estimate + critical * se, "n": len(use), "systems": clusters,
    }


def country_detrend(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    result = frame.copy()
    for column in columns:
        result[column + "_detrended"] = np.nan
    for _, index in result.groupby("cc").groups.items():
        index = np.asarray(index)
        year = result.loc[index, "year"].to_numpy(float)
        design = np.column_stack((np.ones(len(index)), year - year.mean()))
        for column in columns:
            values = result.loc[index, column].to_numpy(float)
            good = np.isfinite(values)
            if good.sum() < 3:
                continue
            coefficient = np.linalg.lstsq(design[good], values[good], rcond=None)[0]
            result.loc[index[good], column + "_detrended"] = (
                values[good] - design[good] @ coefficient)
    return result


def switcher_estimates(root: Path, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    summaries, entity_rows = [], []
    speaker_party = pd.read_csv(
        root / "data/derived/speaker_identity/speaker_party_classification.tsv.gz",
        sep="\t",
    )
    if speaker_party.duplicated(["cc", "speaker_key"]).any():
        raise ValueError("speaker-party classification is not one-to-one")
    for level, key, minimum_n in (("party", "Speaker_party", 20),
                                  ("speaker", "speaker_key", 10)):
        frames = []
        for code in CODES:
            if code in KNOWN_INVALID_POWER:
                continue
            path = root / f"results/speaker_identity/{code}_w36_h50_{level}_annual.tsv.gz"
            x = pd.read_csv(path, sep="\t")
            if x.empty:
                continue
            x["cc"] = code
            x["entity"] = code + "::" + x[key].astype(str)
            x["cc_year"] = code + "::" + x.year.astype(str)
            frames.append(x)
        data = pd.concat(frames, ignore_index=True)
        data = data[data.Party_status.isin(POWER)].copy()
        if level == "speaker":
            data = data.merge(
                speaker_party[["cc", "speaker_key", "party_classification"]],
                on=["cc", "speaker_key"], how="left", validate="many_to_one",
            )
            if data.party_classification.isna().any():
                raise ValueError("speaker annual rows lack party classification")
        for metric in ("novelty_z", "excess_resonance",
                       "directed_to_coalition_z", "directed_to_opposition_z"):
            outcome = metric + "_sequence_excess"
            use = data[data[metric + "_n"] >= minimum_n].copy()
            counts = use.groupby(["entity", "Party_status"]).year.nunique().unstack(fill_value=0)
            switchers = counts.index[(counts.get("Coalition", 0) >= 2) &
                                     (counts.get("Opposition", 0) >= 2)]
            analyses = [(level, set(switchers))]
            if level == "speaker":
                classification = data.drop_duplicates("entity").set_index(
                    "entity").party_classification
                analyses.extend([
                    ("speaker_stable_party", set(switchers) & set(
                        classification.index[classification == "stable_party"])),
                    ("speaker_multiple_parties", set(switchers) & set(
                        classification.index[classification == "multiple_parties"])),
                ])
            for analysis_level, analysis_switchers in analyses:
                analysis = use[use.entity.isin(analysis_switchers)].copy()
                if analysis.empty:
                    continue
                analysis["is_opposition"] = (
                    analysis.Party_status == "Opposition").astype(float)
                means = analysis.groupby(
                    ["cc", "entity", "Party_status"])[outcome].mean().unstack()
                means = means.dropna(subset=list(POWER))
                means["delta"] = means["Opposition"] - means["Coalition"]
                for (cc, entity_name), row in means.iterrows():
                    entity_rows.append({
                        "level": analysis_level, "metric": metric, "cc": cc,
                        "entity": entity_name,
                        "opposition_minus_coalition": row.delta,
                    })
                system_delta = means.groupby(level=0).delta.mean()
                lo, hi = bootstrap(
                    system_delta.to_numpy(), np.mean,
                    np.random.default_rng(seed + len(summaries)),
                )
                fe = two_way_fe(analysis, outcome, "entity", "cc_year")
                summaries.append({
                    "level": analysis_level, "metric": metric,
                    "n_switchers": len(means), "n_systems": len(system_delta),
                    "equal_system_mean": float(system_delta.mean()),
                    "equal_system_ci_lo": lo, "equal_system_ci_hi": hi,
                    "positive_systems": int((system_delta > 0).sum()),
                    "twfe_estimate": fe.get("estimate"), "twfe_se": fe.get("se"),
                    "twfe_p": fe.get("p"), "twfe_rows": fe.get("n_rows"),
                })
    summary_frame = pd.DataFrame(summaries)
    summary_frame["twfe_p_holm_within_level"] = np.nan
    for _, index in summary_frame.groupby("level").groups.items():
        summary_frame.loc[index, "twfe_p_holm_within_level"] = multipletests(
            summary_frame.loc[index, "twfe_p"], method="holm")[1]
    return summary_frame, pd.DataFrame(entity_rows)


def crisis_estimates(annual: pd.DataFrame, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, system_rows = [], []
    for metric in ("novelty_z_gap", "reward_gap", "opp_to_gov",
                   "gov_to_opp", "cross_direction"):
        for code, frame in annual.groupby("cc"):
            pre = frame.loc[frame.year.between(2017, 2019), metric].dropna()
            covid = frame.loc[frame.year.between(2020, 2021), metric].dropna()
            if len(pre) >= 2 and len(covid) >= 1:
                system_rows.append({"cc": code, "metric": metric,
                                    "covid_minus_pre": covid.mean() - pre.mean()})
        current = pd.DataFrame(system_rows)
        current = current[current.metric == metric]
        x = current.covid_minus_pre.to_numpy()
        lo, hi = bootstrap(x, np.mean, np.random.default_rng(seed + len(rows)))
        rows.append({
            "metric": metric, "n_systems": len(x), "mean_change": np.mean(x),
            "ci_lo": lo, "ci_hi": hi, "positive_systems": int((x > 0).sum()),
            "wilcoxon_p": stats.wilcoxon(x).pvalue if len(x) and np.any(x) else np.nan,
        })
    return pd.DataFrame(rows), pd.DataFrame(system_rows)


def temporal_estimates(annual: pd.DataFrame, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    outcomes = ("novelty_z_gap", "reward_gap", "cross_direction")
    summaries, trends = [], []
    for outcome in outcomes:
        for year, frame in annual.groupby("year"):
            values = frame[outcome].dropna().to_numpy()
            if len(values) < 10:
                continue
            lo, hi = bootstrap(values, np.mean,
                               np.random.default_rng(seed + int(year)))
            summaries.append({
                "outcome": outcome, "year": int(year), "n_systems": len(values),
                "equal_system_mean": float(values.mean()), "ci_lo": lo, "ci_hi": hi,
            })
        use = annual[annual.year.between(2015, 2021)].copy()
        use["year_centered"] = use.year - 2018
        fit = fixed_effect_regression(
            use, outcome, "year_centered", ["cc"], "cc",
            np.random.default_rng(seed + len(trends)))
        trends.append({"outcome": outcome, "period": "2015-2021", **fit})
    return pd.DataFrame(summaries), pd.DataFrame(trends)


def secondary_type_estimates(root: Path, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    designs = (
        ("minister", "Speaker_minister", "Minister", "notMinister"),
        ("orientation", "orientation_binary", "Left", "Right"),
        ("mp", "Speaker_MP", "MP", "notMP"),
        ("gender", "Speaker_gender", "F", "M"),
    )
    system_rows = []
    for level, label, first, second in designs:
        for code in CODES:
            if code in KNOWN_INVALID_POWER:
                continue
            path = root / f"results/speaker_identity/{code}_w36_h50_{level}_annual.tsv.gz"
            try:
                frame = pd.read_csv(path, sep="\t")
            except pd.errors.EmptyDataError:
                continue
            for metric in ("novelty_z", "excess_resonance"):
                differences = []
                for _, cell in frame.groupby(["year", "Party_status"]):
                    if {first, second} <= set(cell[label]):
                        cell = cell.set_index(label)
                        if (cell.loc[first, metric + "_n"] >= 30 and
                                cell.loc[second, metric + "_n"] >= 30):
                            differences.append(
                                cell.loc[first, metric + "_sequence_excess"] -
                                cell.loc[second, metric + "_sequence_excess"])
                if differences:
                    system_rows.append({
                        "type": level, "contrast": f"{first}_minus_{second}",
                        "metric": metric, "cc": code, "n_cells": len(differences),
                        "system_mean": float(np.mean(differences)),
                    })
    systems = pd.DataFrame(system_rows)
    summaries = []
    for number, (key, frame) in enumerate(systems.groupby(["type", "contrast", "metric"])):
        values = frame.system_mean.to_numpy()
        lo, hi = bootstrap(values, np.mean, np.random.default_rng(seed + number))
        summaries.append({
            "type": key[0], "contrast": key[1], "metric": key[2],
            "n_systems": len(values), "equal_system_mean": float(values.mean()),
            "ci_lo": lo, "ci_hi": hi, "positive_systems": int((values > 0).sum()),
            "sign_test_p": stats.binomtest(int((values > 0).sum()), len(values), .5).pvalue,
        })
    return pd.DataFrame(summaries), systems


def vdem_estimates(root: Path, annual: pd.DataFrame,
                   seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    vdem = pd.read_csv(root / "data/derived/vdem_v16/comparative_country_year.csv")
    panel = annual[~annual.cc.isin(SUBNATIONAL | KNOWN_INVALID_POWER)].merge(
        vdem[["cc", "year", "v2xlg_legcon", "v2x_libdem", "v2psoppaut"]],
        on=["cc", "year"], how="left", validate="one_to_one")
    rows = []
    for outcome in PRIMARY_PANEL:
        use = panel[["cc", "year", outcome, "v2xlg_legcon"]].dropna().copy()
        if len(use) < 30 or use.cc.nunique() < 5:
            continue
        level = fixed_effect_regression(
            use, outcome, "v2xlg_legcon", ["cc", "year"], "cc",
            np.random.default_rng(seed + len(rows)))
        rows.append({
            "model": "country_and_year_fe_level", "outcome": outcome,
            "predictor": "v2xlg_legcon", **level,
        })
        detrended = country_detrend(use, [outcome, "v2xlg_legcon"])
        trend = fixed_effect_regression(
            detrended, outcome + "_detrended", "v2xlg_legcon_detrended",
            ["year"], "cc", np.random.default_rng(seed + len(rows)))
        rows.append({
            "model": "country_trends_and_year_fe_level", "outcome": outcome,
            "predictor": "v2xlg_legcon", **trend,
        })
        use = use.sort_values(["cc", "year"])
        consecutive = use.groupby("cc").year.diff().eq(1)
        use["d_outcome"] = use.groupby("cc")[outcome].diff()
        use["d_legcon"] = use.groupby("cc").v2xlg_legcon.diff()
        diff = use.loc[consecutive].dropna(subset=["d_outcome", "d_legcon"])
        if len(diff) >= 25 and diff.cc.nunique() >= 5 and diff.d_legcon.std() > 0:
            model = fixed_effect_regression(
                diff, "d_outcome", "d_legcon", ["year"], "cc",
                np.random.default_rng(seed + len(rows)))
            rows.append({
                "model": "first_difference_with_year_fe", "outcome": outcome,
                "predictor": "v2xlg_legcon", **model,
            })
    estimates = pd.DataFrame(rows)
    estimates["wild_p_holm_within_model"] = np.nan
    for _, index in estimates.groupby("model").groups.items():
        estimates.loc[index, "wild_p_holm_within_model"] = multipletests(
            estimates.loc[index, "wild_cluster_p"], method="holm")[1]
    return panel, estimates


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--seed", type=int, default=20260802)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    outdir = root / "data/derived/speaker_identity"
    outdir.mkdir(parents=True, exist_ok=True)
    gap_files = [root / f"results/speaker_identity/{code}_w36_h50_gaps.tsv"
                 for code in CODES]
    missing = [str(path) for path in gap_files if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing production outputs: " + ", ".join(missing))
    gaps = pd.concat([pd.read_csv(path, sep="\t") for path in gap_files],
                     ignore_index=True)
    comparative = comparative_summary(gaps, args.seed)
    annual = annual_role_panel(root)
    switching, entities = switcher_estimates(root, args.seed)
    analysis_annual = annual[~annual.cc.isin(KNOWN_INVALID_POWER)].copy()
    crisis, crisis_systems = crisis_estimates(analysis_annual, args.seed)
    temporal, temporal_trends = temporal_estimates(analysis_annual, args.seed)
    secondary, secondary_systems = secondary_type_estimates(root, args.seed)
    vdem_panel, vdem = vdem_estimates(root, annual, args.seed)
    outputs = {
        "corpus_gaps.tsv": gaps,
        "comparative_summary.tsv": comparative,
        "annual_role_panel.tsv": annual,
        "switcher_estimates.tsv": switching,
        "switcher_entities.tsv": entities,
        "covid_estimates.tsv": crisis,
        "covid_systems.tsv": crisis_systems,
        "temporal_summary.tsv": temporal,
        "temporal_trends.tsv": temporal_trends,
        "secondary_type_estimates.tsv": secondary,
        "secondary_type_systems.tsv": secondary_systems,
        "vdem_panel.tsv": vdem_panel,
        "vdem_estimates.tsv": vdem,
    }
    for name, frame in outputs.items():
        frame.to_csv(outdir / name, sep="\t", index=False)
    production_inputs = gap_files + [
        root / f"results/speaker_identity/{code}_w36_h50_{level}_annual.tsv.gz"
        for code in CODES for level in (
            "power", "party", "speaker", "reward", "minister", "orientation", "mp", "gender")
    ] + [
        root / "data/derived/vdem_v16/comparative_country_year.csv",
        root / "data/derived/speaker_identity/speaker_party_classification.tsv.gz",
        root / "data/derived/speaker_identity/SPEAKER_PARTY_CLASSIFICATION_MANIFEST.json",
    ]
    manifest = {
        "schema": "allparl-speaker-identity-synthesis-v1",
        "codes": CODES,
        "known_invalid_power_metadata_excluded": sorted(KNOWN_INVALID_POWER),
        "subnational_excluded_from_vdem": sorted(SUBNATIONAL),
        "script_sha256": sha256(Path(__file__)),
        "inputs": {str(path.relative_to(root)): sha256(path)
                   for path in production_inputs},
        "outputs": {name: {"rows": len(frame), "sha256": sha256(outdir / name)}
                    for name, frame in outputs.items()},
        "interpretive_boundary": "Associational transcript propagation; not persuasion or policy influence.",
    }
    (outdir / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(comparative.to_string(index=False))
    print("\nSWITCHERS\n", switching.to_string(index=False))
    print("\nCOVID\n", crisis.to_string(index=False))
    print("\nV-DEM\n", vdem.to_string(index=False))


if __name__ == "__main__":
    main()
