#!/usr/bin/env python3
"""Publication figures for the speaker-identity paper."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


COLORS = {"novelty_z": "#176B87", "innovation_reward_slope": "#B35C1E",
          "cross_direction": "#665191"}
LABELS = {
    "novelty_z": "Novelty",
    "innovation_reward_slope": "Innovation payoff",
    "cross_direction": "Directed uptake\n(opp.→gov. − gov.→opp.)",
    "novelty_z_gap": "Opposition novelty advantage",
    "reward_gap": "Opposition payoff advantage",
}


def setup() -> None:
    mpl.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "figure.dpi": 180,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def save(fig: plt.Figure, stem: Path) -> None:
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".pdf"), bbox_inches="tight")
    fig.savefig(stem.with_suffix(".png"), bbox_inches="tight", dpi=240)
    plt.close(fig)


def system_forest(derived: Path, figures: Path) -> None:
    gaps = pd.read_csv(derived / "corpus_gaps.tsv", sep="\t")
    gaps = gaps[gaps.cc != "HR"].copy()
    order = gaps[gaps.metric == "novelty_z"].sort_values(
        "sequence_excess").cc.tolist()
    y = np.arange(len(order))
    fig, axes = plt.subplots(1, 3, figsize=(7.15, 7.3), sharey=True)
    metrics = ("novelty_z", "innovation_reward_slope", "cross_direction")
    for axis, metric in zip(axes, metrics):
        frame = gaps[gaps.metric == metric].set_index("cc").loc[order]
        point = frame.sequence_excess.to_numpy()
        lower = (frame.opposition_minus_coalition - frame.null_hi).to_numpy()
        upper = (frame.opposition_minus_coalition - frame.null_lo).to_numpy()
        axis.errorbar(point, y, xerr=np.vstack((point - lower, upper - point)),
                      fmt="o", ms=3.4, lw=.8, capsize=1.4,
                      color=COLORS[metric], ecolor="#888888")
        axis.axvline(0, color="#222222", lw=.7)
        axis.grid(axis="x", color="#dddddd", lw=.5)
        axis.set_title(LABELS[metric], fontsize=9)
        axis.set_xlabel("Observed − order-null")
        axis.tick_params(axis="y", length=0)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([
        code + ("†" if code in {"ES-CT", "ES-GA", "ES-PV"} else "")
        for code in order])
    fig.suptitle("Who explores, and whose novelty propagates?", fontsize=11, y=.995)
    fig.text(.5, .002,
             "Opposition minus governing coalition; bars are 95% matched-permutation intervals. † Subnational legislature.",
             ha="center", fontsize=7.5)
    fig.subplots_adjust(wspace=.12, bottom=.075, top=.93)
    save(fig, figures / "figure1_system_forest")


def switchers_and_time(derived: Path, figures: Path) -> None:
    switch = pd.read_csv(derived / "switcher_estimates.tsv", sep="\t")
    temporal = pd.read_csv(derived / "temporal_summary.tsv", sep="\t")
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.15, 3.25),
                                     gridspec_kw={"width_ratios": [1, 1.5]})
    level_order = ["party", "speaker", "speaker_stable_party",
                   "speaker_multiple_parties"]
    level_labels = {
        "party": "Same party",
        "speaker": "Same speaker (all)",
        "speaker_stable_party": "Same speaker, same party ID",
        "speaker_multiple_parties": "Speaker with multiple party IDs",
    }
    selected = switch[
        (switch.metric == "novelty_z") & switch.level.isin(level_order)
    ].copy()
    selected["order"] = selected.level.map({v: i for i, v in enumerate(level_order)})
    selected = selected.sort_values("order")
    selected["label"] = selected.level.map(level_labels)
    y = np.arange(len(selected))
    estimate = selected.twfe_estimate.to_numpy()
    critical = np.array([1.96] * len(selected))
    left.errorbar(estimate, y, xerr=critical * selected.twfe_se.to_numpy(),
                  fmt="o", color="#176B87", ecolor="#777777", capsize=2)
    left.axvline(0, color="#222222", lw=.7)
    left.set_yticks(y)
    left.set_yticklabels(selected.label)
    left.set_xlabel("Novelty in opposition − government (SD)")
    left.set_title("A. Within-actor role changes", loc="left")
    left.grid(axis="x", color="#dddddd", lw=.5)

    for outcome, color in (("novelty_z_gap", COLORS["novelty_z"]),
                           ("reward_gap", COLORS["innovation_reward_slope"])):
        frame = temporal[(temporal.outcome == outcome) & temporal.year.between(2015, 2021)]
        right.plot(frame.year, frame.equal_system_mean, marker="o", ms=3,
                   color=color, label=LABELS[outcome])
        right.fill_between(frame.year, frame.ci_lo, frame.ci_hi,
                           color=color, alpha=.14, linewidth=0)
    right.axhline(0, color="#222222", lw=.7)
    right.set_xticks(range(2015, 2022))
    right.set_xlabel("Year")
    right.set_ylabel("Observed − order-null")
    right.set_title("B. Comparative division persists", loc="left")
    right.grid(axis="y", color="#dddddd", lw=.5)
    right.legend(frameon=False, fontsize=7.5, loc="best")
    fig.text(.5, -.01,
             "Panel A: actor and parliament-year fixed effects among actors observed ≥2 years in each role; 95% actor-cluster intervals. Panel B: equal-system means and bootstrap intervals.",
             ha="center", fontsize=7.2)
    fig.subplots_adjust(wspace=.42, bottom=.2)
    save(fig, figures / "figure2_switchers_time")

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(3.35, 5.0))
    top.errorbar(estimate, y, xerr=critical * selected.twfe_se.to_numpy(),
                 fmt="o", color="#176B87", ecolor="#777777", capsize=2)
    top.axvline(0, color="#222222", lw=.7)
    top.set_yticks(y)
    top.set_yticklabels(selected.label, fontsize=7.2)
    top.set_xlabel("Novelty in opposition − government (SD)")
    top.set_title("A. Within-actor role changes", loc="left", fontsize=9)
    top.grid(axis="x", color="#dddddd", lw=.5)
    for outcome, color in (("novelty_z_gap", COLORS["novelty_z"]),
                           ("reward_gap", COLORS["innovation_reward_slope"])):
        frame = temporal[(temporal.outcome == outcome) & temporal.year.between(2015, 2021)]
        bottom.plot(frame.year, frame.equal_system_mean, marker="o", ms=2.8,
                    color=color, label=LABELS[outcome])
        bottom.fill_between(frame.year, frame.ci_lo, frame.ci_hi,
                            color=color, alpha=.14, linewidth=0)
    bottom.axhline(0, color="#222222", lw=.7)
    bottom.set_xticks(range(2015, 2022, 2))
    bottom.set_xlabel("Year")
    bottom.set_ylabel("Observed − order-null")
    bottom.set_title("B. Comparative division persists", loc="left", fontsize=9)
    bottom.grid(axis="y", color="#dddddd", lw=.5)
    bottom.legend(frameon=False, fontsize=6.7, loc="best")
    fig.tight_layout(h_pad=1.2)
    save(fig, figures / "figure2_switchers_time_column")


def democracy_diagnostics(derived: Path, figures: Path) -> None:
    frame = pd.read_csv(derived / "vdem_estimates.tsv", sep="\t")
    outcomes = ["novelty_z_gap", "reward_gap", "opp_to_gov", "cross_direction"]
    models = ["country_and_year_fe_level", "country_trends_and_year_fe_level",
              "first_difference_with_year_fe"]
    model_labels = ["Country + year FE", "+ country trends", "First difference"]
    title_labels = {
        "novelty_z_gap": "Opposition novelty advantage",
        "reward_gap": "Opposition payoff advantage",
        "opp_to_gov": "Opposition → government uptake",
        "cross_direction": "Directed uptake balance\n(opp.→gov. − gov.→opp.)",
    }
    fig, grid = plt.subplots(2, 2, figsize=(7.15, 4.65), sharey=True)
    axes = grid.ravel()
    for axis, outcome in zip(axes, outcomes):
        use = frame[frame.outcome == outcome].set_index("model").loc[models]
        y = np.arange(3)
        axis.errorbar(use.estimate, y,
                      xerr=np.vstack((use.estimate - use.ci_lo,
                                      use.ci_hi - use.estimate)),
                      fmt="o", color="#4D4D4D", ecolor="#888888", capsize=2)
        axis.axvline(0, color="#222222", lw=.7)
        axis.set_title(title_labels[outcome], fontsize=8.4)
        axis.set_xlabel("Coefficient")
        axis.grid(axis="x", color="#dddddd", lw=.5)
    for index, axis in enumerate(axes):
        axis.set_yticks(np.arange(3))
        if index % 2 == 0:
            axis.set_yticklabels(model_labels)
        else:
            axis.tick_params(labelleft=False)
    fig.suptitle("No robust change-design link to legislative constraints", fontsize=10)
    fig.text(.5, .005,
             "Coefficient on V-Dem legislative constraints; country-clustered 95% intervals. Subnational legislatures and Croatia excluded.",
             ha="center", fontsize=7.2)
    fig.subplots_adjust(wspace=.2, hspace=.52, bottom=.15, top=.86, left=.22)
    save(fig, figures / "appendix_democracy_diagnostics")


def readme_main_claims(derived: Path, figures: Path) -> None:
    """Compact, legible summary of the two principal empirical claims."""
    gaps = pd.read_csv(derived / "corpus_gaps.tsv", sep="\t")
    gaps = gaps[(gaps.cc != "HR") & (gaps.metric == "novelty_z")].copy()
    gaps = gaps.sort_values("sequence_excess")
    switch = pd.read_csv(derived / "switcher_estimates.tsv", sep="\t")
    levels = ["party", "speaker_stable_party", "speaker_multiple_parties"]
    switch = switch[
        (switch.metric == "novelty_z") & switch.level.isin(levels)
    ].set_index("level").loc[levels]

    fig, (left, right) = plt.subplots(
        1, 2, figsize=(10.8, 5.7), gridspec_kw={"width_ratios": [1.12, 1]},
    )
    y = np.arange(len(gaps))
    values = gaps.sequence_excess.to_numpy()
    positive = values > 0
    point_colors = np.where(positive, "#176B87", "#9A9A9A")
    left.hlines(y, 0, values, color=point_colors, linewidth=1.5, alpha=.9)
    left.scatter(values, y, c=point_colors, s=26, zorder=3)
    left.axvline(0, color="#222222", lw=.8)
    left.set_yticks(y)
    left.set_yticklabels(gaps.cc)
    left.set_xlabel("Opposition − government, observed − order benchmark (SD)")
    left.set_title("A. Opposition supplies more novelty across systems",
                   loc="left", fontsize=11)
    left.grid(axis="x", color="#dddddd", lw=.55)
    left.text(
        .98, .03, f"{positive.sum()} of {len(gaps)} systems are positive",
        transform=left.transAxes, ha="right", va="bottom", fontsize=9,
        fontweight="bold", color="#176B87",
    )

    labels = ["Same party (67)", "Same person, same party ID (451)",
              "Person with multiple party IDs (180)"]
    estimates = switch.twfe_estimate.to_numpy()
    errors = 1.96 * switch.twfe_se.to_numpy()
    colors = ["#176B87", "#176B87", "#9A9A9A"]
    yr = np.arange(len(switch))[::-1]
    right.errorbar(
        estimates, yr, xerr=errors, fmt="none", ecolor="#777777",
        elinewidth=1.4, capsize=3, zorder=1,
    )
    right.scatter(estimates, yr, c=colors, s=48, zorder=2)
    right.axvline(0, color="#222222", lw=.8)
    right.set_yticks(yr)
    right.set_yticklabels(labels)
    right.set_xlabel("Novelty in opposition − government (SD)")
    right.set_title("B. The same actors change with governing role",
                    loc="left", fontsize=11)
    right.grid(axis="x", color="#dddddd", lw=.55)
    pvalues = switch.twfe_p_holm_within_level.to_numpy()
    for estimate, row_y, pvalue in zip(estimates, yr, pvalues):
        right.annotate(
            f"  β={estimate:.3f}; Holm p={pvalue:.3f}",
            (estimate + errors.max() * .08, row_y), va="center", fontsize=8.5,
        )
    right.set_xlim(-.015, .075)
    right.set_ylim(-.7, len(switch) - .3)

    fig.suptitle(
        "Opposition status is associated with more exploratory speech",
        fontsize=15, fontweight="bold", y=.985,
    )
    fig.text(
        .5, .01,
        "Panel A: 24 parliamentary systems. Panel B: actor and parliament-year fixed effects; 95% actor-cluster intervals. Associations are observational.",
        ha="center", fontsize=8.5, color="#444444",
    )
    fig.subplots_adjust(left=.1, right=.98, bottom=.13, top=.88, wspace=.42)
    save(fig, figures / "readme_main_claims")


def coverage_timeline(derived: Path, figures: Path) -> None:
    """Temporal access ranges, separated by analyzed and alternative sources."""
    frame = pd.read_csv(derived / "corpus_coverage.tsv", sep="\t")
    frame["start"] = pd.to_datetime(frame.start_date)
    frame["end"] = pd.to_datetime(frame.end_date)
    primary = frame[frame.analysis_use == "Analyzed in paper"].sort_values(
        ["start", "system"], ascending=[False, True])
    alternatives = frame[frame.analysis_use != "Analyzed in paper"].sort_values(
        ["start", "system"], ascending=[False, True])

    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(7.15, 8.7),
        gridspec_kw={"height_ratios": [3, 1.15]},
    )

    def panel(axis: plt.Axes, data: pd.DataFrame, color: str,
              title: str, xmin: str) -> None:
        y = np.arange(len(data))
        labels = [f"{row.system}  {row.system_name}" for row in data.itertuples()]
        axis.hlines(y, data.start, data.end, color=color, lw=5, alpha=.9)
        axis.scatter(data.start, y, color=color, marker="|", s=55, linewidths=1.2)
        axis.scatter(data.end, y, color=color, marker="|", s=55, linewidths=1.2)
        axis.set_yticks(y)
        axis.set_yticklabels(labels, fontsize=7.2)
        axis.set_xlim(pd.Timestamp(xmin), pd.Timestamp("2025-01-01"))
        axis.xaxis.set_major_locator(mdates.YearLocator(5 if xmin != "1950-01-01" else 10))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        axis.grid(axis="x", color="#dddddd", lw=.55)
        axis.set_title(title, loc="left", fontsize=10)
        axis.set_xlabel("First to last dated speech in parsed corpus")

    panel(
        top, primary, "#176B87",
        "A. ParlaMint 5.0 corpora used in the reported estimates",
        "1990-01-01",
    )
    panel(
        bottom, alternatives, "#B35C1E",
        "B. Separately acquired alternatives for overlapping parliaments (not analyzed here)",
        "1950-01-01",
    )
    for y, row in enumerate(alternatives.itertuples()):
        bottom.annotate(
            row.source_name, (row.end, y), xytext=(4, 0),
            textcoords="offset points", va="center", fontsize=6.8,
        )
    fig.suptitle("Temporal coverage and corpus provenance", fontsize=12, y=.995)
    fig.text(
        .5, .002,
        "Ranges show access, not continuous observation. Panel B discloses available alternatives and does not extend the estimation sample.",
        ha="center", fontsize=7.2,
    )
    fig.subplots_adjust(left=.28, right=.97, bottom=.08, top=.94, hspace=.38)
    save(fig, figures / "appendix_corpus_coverage")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    setup()
    derived = root / "data/derived/speaker_identity"
    figures = root / "output/speaker_identity/figures"
    system_forest(derived, figures)
    switchers_and_time(derived, figures)
    democracy_diagnostics(derived, figures)
    readme_main_claims(derived, figures)
    coverage_timeline(derived, figures)
    print(figures)


if __name__ == "__main__":
    main()
