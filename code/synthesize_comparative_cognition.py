#!/usr/bin/env python3
"""Synthesize inventory-wide cognitive timescales, COVID, and V-Dem tests."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.stats as st
import statsmodels.formula.api as smf


OUTCOMES = ["gamma", "within_day_premium", "day_chronology_premium"]
LABELS = {"gamma": r"Raw $\Gamma$", "within_day_premium": "Within-day order",
          "day_chronology_premium": "Day-order premium"}
VARS = {"v2xlg_legcon": "Legislative constraints",
        "v2x_delibdem": "Deliberative democracy",
        "v2x_polyarchy": "Electoral democracy"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def bootstrap_mean(values: np.ndarray, rng: np.random.Generator,
                   replicates: int = 20_000) -> tuple[float, float, float]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    draws = values[rng.integers(0, len(values), size=(replicates, len(values)))].mean(axis=1)
    return float(values.mean()), *np.percentile(draws, [2.5, 97.5]).tolist()


def bootstrap_median(values: np.ndarray, rng: np.random.Generator,
                     replicates: int = 20_000) -> tuple[float, float, float]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    draws = np.median(values[rng.integers(0, len(values),
                                        size=(replicates, len(values)))], axis=1)
    return float(np.median(values)), *np.percentile(draws, [2.5, 97.5]).tolist()


def holm(pvalues: pd.Series) -> np.ndarray:
    p = pvalues.to_numpy(float)
    order = np.argsort(p)
    adjusted = np.empty(len(p))
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, (len(p) - rank) * p[index])
        adjusted[index] = min(1.0, running)
    return adjusted


def latex_escape(value: object) -> str:
    return str(value).replace("_", r"\_").replace("%", r"\%")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--results", default="results/comparative_cognition")
    parser.add_argument("--derived", default="results/derived/comparative_cognition")
    parser.add_argument("--paper", default="output/pdf")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    result_dir = root / args.results
    derived = root / args.derived
    paper = root / args.paper
    figures, tables = paper / "figures", paper / "tables"
    for directory in (derived, figures, tables):
        directory.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20260801)

    crosswalk_path = root / "data/derived/vdem_v16/comparative_crosswalk.csv"
    vdem_path = root / "data/derived/vdem_v16/comparative_country_year.csv"
    crosswalk = pd.read_csv(crosswalk_path)
    global_rows, annual_rows, manifests = [], [], []
    for code in crosswalk.cc:
        stem = result_dir / f"{code}_w36_h50"
        global_rows.append(pd.read_csv(f"{stem}.tsv", sep="\t"))
        annual_rows.append(pd.read_csv(f"{stem}_annual.tsv", sep="\t"))
        manifest = json.loads(Path(f"{stem}.json").read_text())
        report_years = manifest["dataset"]["report_years"]
        manifests.append({
            "cc": code, "n_analysis": manifest["dataset"]["n_analysis"],
            "first_date": manifest["dataset"]["first_date"],
            "last_date": manifest["dataset"]["last_date"],
            "first_report_year": min(report_years), "last_report_year": max(report_years),
            "n_groups": manifest["dataset"]["n_groups_at_threshold"],
            "scope": manifest["dataset"]["scope"],
            "target_group": manifest["dataset"]["target_group"],
            "speech_permutable_share": manifest["dataset"]["speech_permutable_share"],
            "script_sha256": manifest["script"]["sha256"],
        })
    global_frame = pd.concat(global_rows, ignore_index=True).merge(crosswalk, on="cc")
    global_frame = global_frame.merge(pd.DataFrame(manifests), on="cc")
    annual_raw = pd.concat(annual_rows, ignore_index=True)
    annual_raw["year"] = annual_raw.period.astype(int)
    annual_raw = annual_raw.merge(crosswalk, on="cc")
    excluded_annual = annual_raw[annual_raw.gamma.isna()].copy()
    annual = annual_raw[annual_raw.gamma.notna()].copy()
    global_frame.to_csv(derived / "global_corpus_results.tsv", sep="\t", index=False)
    annual.to_csv(derived / "annual_corpus_results.tsv", sep="\t", index=False)
    excluded_annual.to_csv(derived / "annual_complete_window_exclusions.tsv",
                           sep="\t", index=False)

    primary = global_frame[global_frame.primary].copy()
    inventory_summary: dict[str, object] = {
        "n_corpora": int(len(global_frame)), "n_primary_systems": int(len(primary)),
        "n_analysis_speeches_all_corpora": int(global_frame.n_analysis.sum()),
        "n_analysis_speeches_primary": int(primary.n_analysis.sum()),
        "annual_complete_window_cells": int(len(annual)),
        "annual_cells_excluded_after_windowing": int(len(excluded_annual)),
        "first_report_year": int(global_frame.first_report_year.min()),
        "last_report_year": int(global_frame.last_report_year.max()),
    }
    for name, frame in (("all_corpora", global_frame), ("primary_systems", primary)):
        inventory_summary[name] = {
            "within_positive": int((frame.within_day_premium > 0).sum()),
            "within_p_le_05": int((frame.p_within_greater <= .05).sum()),
            "day_positive": int((frame.day_chronology_premium > 0).sum()),
            "day_positive_p_le_05": int((frame.p_day_greater <= .05).sum()),
            "day_negative_p_le_05": int((frame.p_day_less <= .05).sum()),
            "within_median_ci": bootstrap_median(frame.within_day_premium, rng),
            "day_median_ci": bootstrap_median(frame.day_chronology_premium, rng),
            "gamma_median_ci": bootstrap_median(frame.gamma, rng),
            "median_mechanical_share": float(np.median(
                frame.within_day_null_mean / frame.gamma)),
        }

    # Common-shock comparison: equal weight for each primary parliamentary system.
    annual_primary = annual[annual.primary].copy()
    pandemic_rows = []
    for cc, frame in annual_primary.groupby("cc"):
        pre = frame[frame.year.between(2017, 2019)]
        crisis = frame[frame.year.between(2020, 2021)]
        if pre.year.nunique() >= 2 and crisis.year.nunique() >= 1:
            row: dict[str, object] = {"cc": cc, "country_text_id": frame.country_text_id.iloc[0],
                                      "n_pre_years": pre.year.nunique(),
                                      "n_crisis_years": crisis.year.nunique()}
            for outcome in OUTCOMES:
                row[f"pre_{outcome}"] = pre[outcome].mean()
                row[f"crisis_{outcome}"] = crisis[outcome].mean()
                row[f"change_{outcome}"] = row[f"crisis_{outcome}"] - row[f"pre_{outcome}"]
            pandemic_rows.append(row)
    pandemic = pd.DataFrame(pandemic_rows)
    pandemic.to_csv(derived / "pandemic_system_changes.tsv", sep="\t", index=False)
    pandemic_summary = []
    for outcome in OUTCOMES:
        values = pandemic[f"change_{outcome}"].to_numpy()
        estimate, low, high = bootstrap_mean(values, rng)
        wilcoxon = st.wilcoxon(values, alternative="two-sided", method="auto")
        signs = st.binomtest(int((values > 0).sum()), len(values), .5)
        pandemic_summary.append({"unit": "parliamentary_system", "outcome": outcome,
                                 "n": len(values), "mean_change": estimate,
                                 "ci_low": low, "ci_high": high,
                                 "median_change": float(np.median(values)),
                                 "positive": int((values > 0).sum()),
                                 "wilcoxon_p": float(wilcoxon.pvalue),
                                 "sign_p": float(signs.pvalue)})
    # Country sensitivity averages distinct Spanish parliaments before comparison.
    country_changes = pandemic.groupby("country_text_id")[[f"change_{o}" for o in OUTCOMES]].mean()
    for outcome in OUTCOMES:
        values = country_changes[f"change_{outcome}"].to_numpy()
        estimate, low, high = bootstrap_mean(values, rng)
        pandemic_summary.append({"unit": "country", "outcome": outcome, "n": len(values),
                                 "mean_change": estimate, "ci_low": low, "ci_high": high,
                                 "median_change": float(np.median(values)),
                                 "positive": int((values > 0).sum()),
                                 "wilcoxon_p": float(st.wilcoxon(values).pvalue),
                                 "sign_p": float(st.binomtest(int((values > 0).sum()),
                                                              len(values), .5).pvalue)})
    pandemic_summary = pd.DataFrame(pandemic_summary)
    pandemic_summary.to_csv(derived / "pandemic_summary.tsv", sep="\t", index=False)

    # Moving-boundary sensitivity: the COVID contrast is not a discontinuity
    # design. Apply the same three-year-pre/two-year-post rule to neighboring
    # calendar boundaries to expose secular changes and anticipation.
    boundary_rows = []
    boundary_rng = np.random.default_rng(20260802)
    for boundary in range(2015, 2023):
        changes: dict[str, list[float]] = {outcome: [] for outcome in OUTCOMES}
        for _, frame in annual_primary.groupby("cc"):
            pre = frame[frame.year.between(boundary - 3, boundary - 1)]
            post = frame[frame.year.between(boundary, boundary + 1)]
            if pre.year.nunique() >= 2 and post.year.nunique() >= 1:
                for outcome in OUTCOMES:
                    changes[outcome].append(float(post[outcome].mean() -
                                                  pre[outcome].mean()))
        for outcome, values_list in changes.items():
            values = np.asarray(values_list)
            if len(values) < 10:
                continue
            estimate, low, high = bootstrap_mean(values, boundary_rng)
            boundary_rows.append({
                "boundary": boundary, "outcome": outcome, "n": len(values),
                "mean_change": estimate, "ci_low": low, "ci_high": high,
                "wilcoxon_p": float(st.wilcoxon(values).pvalue),
            })
    boundary_sensitivity = pd.DataFrame(boundary_rows)
    boundary_sensitivity.to_csv(derived / "pandemic_boundary_sensitivity.tsv",
                                sep="\t", index=False)

    # National institutional analysis: average multiple legislatures in a country-year.
    vdem = pd.read_csv(vdem_path)
    measures = ["cc", "year", *VARS]
    institutional = annual_primary.merge(vdem[measures], on=["cc", "year"], how="left")
    national = institutional.groupby(["country_text_id", "year"], as_index=False)[
        OUTCOMES + list(VARS)].mean()
    national = national.sort_values(["country_text_id", "year"])
    national["gap"] = national.groupby("country_text_id").year.diff()
    for variable in OUTCOMES + list(VARS):
        national[f"d_{variable}"] = national.groupby("country_text_id")[variable].diff()
        national.loc[national.gap != 1, f"d_{variable}"] = np.nan
    national.to_csv(derived / "annual_national_vdem_panel.tsv", sep="\t", index=False)

    regressions = []
    for outcome in ("within_day_premium", "day_chronology_premium"):
        for predictor in VARS:
            columns = ["country_text_id", "year", f"d_{outcome}", f"d_{predictor}"]
            frame = national[columns].dropna().copy()
            frame = frame.rename(columns={f"d_{outcome}": "dy", f"d_{predictor}": "dx"})
            fit = smf.ols("dy ~ dx + C(year)", data=frame).fit(
                cov_type="cluster", cov_kwds={"groups": frame.country_text_id,
                                               "use_correction": True})
            ci = fit.conf_int().loc["dx"].to_numpy() * .1
            regressions.append({"outcome": outcome, "predictor": predictor,
                                "n_country_year_changes": len(frame),
                                "n_countries": frame.country_text_id.nunique(),
                                "effect_per_point1": float(fit.params["dx"] * .1),
                                "ci_low": float(ci[0]), "ci_high": float(ci[1]),
                                "p": float(fit.pvalues["dx"])})
    regressions = pd.DataFrame(regressions)
    regressions["p_holm"] = holm(regressions.p)
    regressions.to_csv(derived / "vdem_first_difference_models.tsv", sep="\t", index=False)

    # Exploratory large-contraction audit; threshold sensitivity remains visible.
    contraction_rows = []
    for threshold in (.025, .05, .10):
        for predictor in VARS:
            frame = national.dropna(subset=[f"d_{predictor}"]).copy()
            event = frame[f"d_{predictor}"] <= -threshold
            for outcome in ("within_day_premium", "day_chronology_premium"):
                values = frame.loc[event, f"d_{outcome}"].dropna().to_numpy()
                if len(values):
                    estimate, low, high = bootstrap_mean(values, rng)
                    contraction_rows.append({"threshold": threshold,
                                             "predictor": predictor, "outcome": outcome,
                                             "n_events": len(values),
                                             "n_countries": frame.loc[event & frame[f"d_{outcome}"].notna(),
                                                                        "country_text_id"].nunique(),
                                             "mean_change": estimate,
                                             "ci_low": low, "ci_high": high})
    contractions = pd.DataFrame(contraction_rows)
    contractions.to_csv(derived / "institutional_contraction_sensitivity.tsv",
                        sep="\t", index=False)

    # Figure 1: the two timescales across de-duplicated parliamentary systems.
    plot = primary.sort_values("within_day_premium").reset_index(drop=True)
    height = max(6.0, .19 * len(plot))
    fig, ax = plt.subplots(figsize=(7.2, height))
    y = np.arange(len(plot))
    ax.axvline(0, color="0.35", lw=.8)
    ax.hlines(y, plot.day_chronology_premium, plot.within_day_premium,
              color="0.82", lw=.8, zorder=1)
    ax.scatter(plot.within_day_premium, y, s=25, color="#1769aa", label="Within-day order",
               zorder=3)
    ax.scatter(plot.day_chronology_premium, y, s=22, marker="^", color="#c54e21",
               label="Day-order premium", zorder=3)
    ax.set_yticks(y, plot.system_id)
    ax.set_xlabel(r"Order-dependent component of $\Gamma$")
    ax.set_ylabel("Parliamentary system")
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", color="0.92", lw=.6)
    fig.tight_layout()
    fig.savefig(figures / "comparative_timescales.pdf", bbox_inches="tight")
    fig.savefig(figures / "comparative_timescales.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Figure 2: common shock and institutional first-difference associations.
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1, 1.35]})
    pan = pandemic_summary[pandemic_summary.unit == "parliamentary_system"].copy()
    x = np.arange(len(pan))
    axes[0].axhline(0, color="0.4", lw=.8)
    axes[0].errorbar(x, pan.mean_change,
                     yerr=np.vstack((pan.mean_change-pan.ci_low, pan.ci_high-pan.mean_change)),
                     fmt="o", color="#1769aa", capsize=3)
    axes[0].set_xticks(x, [LABELS[o].replace(" ", "\n") for o in pan.outcome])
    axes[0].set_ylabel("Pandemic minus 2017--2019 mean")
    axes[0].set_title(f"COVID period contrast ($n={len(pandemic)}$)", fontsize=9)
    reg = regressions.copy()
    short_vdem = {"v2xlg_legcon": "Legislative constraints",
                  "v2x_delibdem": "Deliberative",
                  "v2x_polyarchy": "Electoral"}
    short_outcome = {"within_day_premium": "within-day order",
                     "day_chronology_premium": "day-order premium"}
    reg["label"] = reg.predictor.map(short_vdem) + " / " + reg.outcome.map(short_outcome)
    yy = np.arange(len(reg))
    axes[1].axvline(0, color="0.4", lw=.8)
    colors = reg.outcome.map({"within_day_premium": "#1769aa",
                              "day_chronology_premium": "#c54e21"})
    for i, row in reg.iterrows():
        axes[1].plot([row.ci_low, row.ci_high], [i, i], color=colors.iloc[i], lw=1.2)
        axes[1].scatter(row.effect_per_point1, i, color=colors.iloc[i], s=22, zorder=3)
    axes[1].set_yticks(yy, reg.label, fontsize=7)
    axes[1].set_xlabel("Effect per 0.1 V-Dem change")
    axes[1].set_title("Annual institutional change", fontsize=9)
    axes[1].spines[["top", "right"]].set_visible(False)
    axes[0].spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(figures / "political_stress_tests.pdf", bbox_inches="tight")
    fig.savefig(figures / "political_stress_tests.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Descriptive trajectories for prominent crisis/backsliding cases.
    case_specs = [
        ("GRDEEP", "Greece", [(2010, "bailout"), (2015, "SYRIZA")]),
        ("HU", "Hungary", [(2020, "emergency")]),
        ("PL", "Poland", [(2015, "PiS")]),
        ("TR50", "Turkey", [(2016, "coup attempt"), (2018, "presidency")]),
        ("UA", "Ukraine", [(2014, "Maidan"), (2022, "invasion")]),
    ]
    fig, axes = plt.subplots(3, 2, figsize=(7.2, 7.4), sharey=True)
    for axis, (code, title, events) in zip(axes.flat, case_specs):
        frame = institutional[institutional.cc == code].sort_values("year")
        axis.axhline(0, color="0.75", lw=.6)
        axis.plot(frame.year, frame.within_day_premium, color="#1769aa", marker="o",
                  ms=2.8, lw=1.0, label="Within-day order")
        axis.plot(frame.year, frame.day_chronology_premium, color="#c54e21", marker="^",
                  ms=2.8, lw=1.0, label="Day-order premium")
        right = axis.twinx()
        right.plot(frame.year, frame.v2xlg_legcon, color="0.45", ls="--", lw=.9,
                   label="V-Dem legislative constraints")
        right.set_ylim(0, 1)
        right.tick_params(axis="y", labelsize=6, colors="0.45")
        for year, label in events:
            if frame.year.min() <= year <= frame.year.max():
                axis.axvline(year, color="0.65", lw=.6, ls=":")
                axis.text(year, axis.get_ylim()[1], label, rotation=90, va="top",
                          ha="right", fontsize=5.5, color="0.35")
        axis.set_title(title, fontsize=9)
        axis.tick_params(labelsize=7)
        axis.spines[["top"]].set_visible(False)
        right.spines[["top"]].set_visible(False)
    axes.flat[-1].axis("off")
    handles = [plt.Line2D([], [], color="#1769aa", marker="o", ms=3,
                          label="Within-day order"),
               plt.Line2D([], [], color="#c54e21", marker="^", ms=3,
                          label="Day-order premium"),
               plt.Line2D([], [], color="0.45", ls="--",
                          label="V-Dem legislative constraints")]
    fig.legend(handles=handles, loc="lower right", bbox_to_anchor=(.97, .08),
               frameon=False, fontsize=7)
    fig.supxlabel("Year", fontsize=8)
    fig.supylabel("Order-dependent component of $\\Gamma$", fontsize=8)
    fig.tight_layout()
    fig.savefig(figures / "case_trajectories.pdf", bbox_inches="tight")
    fig.savefig(figures / "case_trajectories.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Compact LaTeX macros keep prose claims tied to generated results.
    allsum = inventory_summary["all_corpora"]
    syssum = inventory_summary["primary_systems"]
    p_system = pandemic_summary[pandemic_summary.unit == "parliamentary_system"].set_index("outcome")
    with (tables / "comparative_macros.tex").open("w") as handle:
        macros = {
            "CorpusCount": len(global_frame), "SystemCount": len(primary),
            "SpeechCount": f"{global_frame.n_analysis.sum():,}",
            "AnnualCellCount": len(annual),
            "LocalPositiveCorpora": allsum["within_positive"],
            "LocalSignificantCorpora": allsum["within_p_le_05"],
            "DayNegativeCorpora": int((global_frame.day_chronology_premium < 0).sum()),
            "DayNegativeSignificantCorpora": allsum["day_negative_p_le_05"],
            "LocalMedian": f"{syssum['within_median_ci'][0]:.3f}",
            "LocalMedianLo": f"{syssum['within_median_ci'][1]:.3f}",
            "LocalMedianHi": f"{syssum['within_median_ci'][2]:.3f}",
            "DayMedian": f"{syssum['day_median_ci'][0]:.3f}",
            "DayMedianLo": f"{syssum['day_median_ci'][1]:.3f}",
            "DayMedianHi": f"{syssum['day_median_ci'][2]:.3f}",
            "MechanicalShare": f"{100*syssum['median_mechanical_share']:.1f}",
            "PandemicSystemN": len(pandemic),
            "PandemicLocalChange": f"{p_system.loc['within_day_premium','mean_change']:.3f}",
            "PandemicLocalLo": f"{p_system.loc['within_day_premium','ci_low']:.3f}",
            "PandemicLocalHi": f"{p_system.loc['within_day_premium','ci_high']:.3f}",
            "PandemicDayChange": f"{p_system.loc['day_chronology_premium','mean_change']:.3f}",
            "PandemicDayLo": f"{p_system.loc['day_chronology_premium','ci_low']:.3f}",
            "PandemicDayHi": f"{p_system.loc['day_chronology_premium','ci_high']:.3f}",
            "VdemTestCount": len(regressions),
            "VdemHolmSignificant": int((regressions.p_holm <= .05).sum()),
        }
        for key, value in macros.items():
            handle.write(f"\\newcommand{{\\{key}}}{{{value}}}\n")

    # Short generated result tables for the main text and appendix.
    main_table = primary[["system_id", "cc", "gamma", "within_day_premium",
                          "day_chronology_premium", "n_analysis"]].sort_values("system_id")
    main_table.to_csv(derived / "primary_system_results.tsv", sep="\t", index=False)
    with (tables / "corpus_inventory.tex").open("w") as handle:
        handle.write("\\begin{longtable}{llrlrrrrr}\n\\toprule\n")
        handle.write("Corpus & System & Primary & Coverage & Speeches & "
                     "$\\Delta_W$ & $p_W$ & $\\Delta_D$ & $p_{D-}$ \\\\\n+\\midrule\n\\endfirsthead\n\\toprule\n".replace("\n+", "\n"))
        handle.write("Corpus & System & Primary & Coverage & Speeches & "
                     "$\\Delta_W$ & $p_W$ & $\\Delta_D$ & $p_{D-}$ \\\\\n+\\midrule\n\\endhead\n".replace("\n+", "\n"))
        for _, row in global_frame.sort_values(["system_id", "cc"]).iterrows():
            years = annual.loc[annual.cc == row.cc, "year"]
            coverage = f"{int(years.min())}--{int(years.max())}"
            handle.write(f"{latex_escape(row.cc)} & {latex_escape(row.system_id)} & "
                         f"{'yes' if row.primary else 'no'} & {coverage} & "
                         f"{int(row.n_analysis):,} & {row.within_day_premium:.3f} & "
                         f"{row.p_within_greater:.3f} & "
                         f"{row.day_chronology_premium:.3f} & {row.p_day_less:.3f} \\\\\n+".replace("\n+", "\n"))
        handle.write("\\bottomrule\n\\end{longtable}\n")
    with (tables / "stress_results.tex").open("w") as handle:
        handle.write("\\begin{tabular}{llrrrr}\n\\toprule\n")
        handle.write("Test & Outcome & Units & Estimate & 95\\% CI & $p$ \\\\\n+\\midrule\n".replace("\n+", "\n"))
        for _, row in pandemic_summary[pandemic_summary.unit == "parliamentary_system"].iterrows():
            handle.write(f"COVID & {latex_escape(LABELS[row.outcome])} & {int(row.n)} & "
                         f"{row.mean_change:.3f} & [{row.ci_low:.3f}, {row.ci_high:.3f}] & "
                         f"{row.wilcoxon_p:.3f} \\\\\n+".replace("\n+", "\n"))
        for _, row in regressions.iterrows():
            handle.write(f"V-Dem $\\Delta$ & {latex_escape(VARS[row.predictor])} / "
                         f"{latex_escape(LABELS[row.outcome])} & {int(row.n_countries)} & "
                         f"{row.effect_per_point1:.3f} & [{row.ci_low:.3f}, {row.ci_high:.3f}] & "
                         f"{row.p_holm:.3f} \\\\\n+".replace("\n+", "\n"))
        handle.write("\\bottomrule\n\\end{tabular}\n")
    with (tables / "boundary_sensitivity.tex").open("w") as handle:
        handle.write("\\begin{tabular}{rrlrrr}\n\\toprule\n")
        handle.write("Boundary & $n$ & Outcome & Mean change & 95\\% CI & Wilcoxon $p$ \\\\\n+\\midrule\n".replace("\n+", "\n"))
        display = boundary_sensitivity[
            boundary_sensitivity.outcome.isin(("within_day_premium",
                                                "day_chronology_premium"))]
        for _, row in display.iterrows():
            handle.write(f"{int(row.boundary)} & {int(row.n)} & "
                         f"{latex_escape(LABELS[row.outcome])} & "
                         f"{row.mean_change:+.3f} & "
                         f"[{row.ci_low:+.3f}, {row.ci_high:+.3f}] & "
                         f"{row.wilcoxon_p:.3f} \\\\\n+".replace("\n+", "\n"))
        handle.write("\\bottomrule\n\\end{tabular}\n")

    provenance = {
        "created_utc": pd.Timestamp.utcnow().isoformat(),
        "script_sha256": sha256(Path(__file__)),
        "inputs": {str(crosswalk_path.relative_to(root)): sha256(crosswalk_path),
                   str(vdem_path.relative_to(root)): sha256(vdem_path)},
        "inventory": inventory_summary,
        "pandemic": pandemic_summary.to_dict(orient="records"),
        "pandemic_boundary_sensitivity": boundary_sensitivity.to_dict(orient="records"),
        "vdem_models": regressions.to_dict(orient="records"),
    }
    (derived / "comparative_summary.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(json.dumps(inventory_summary, indent=2))
    print("\nPandemic:\n", pandemic_summary.to_string(index=False))
    print("\nV-Dem first differences:\n", regressions.to_string(index=False))


if __name__ == "__main__":
    main()
