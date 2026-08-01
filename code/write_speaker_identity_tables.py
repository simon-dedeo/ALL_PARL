#!/usr/bin/env python3
"""Write claim-linked LaTeX macros and compact main-paper tables."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data/derived/speaker_identity"
OUT = ROOT / "output/speaker_identity/tables"


def fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}".replace("-0.", "-.").replace("0.", ".")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summary = pd.read_csv(DERIVED / "comparative_summary.tsv", sep="\t")
    primary = summary[summary["sample"] == "primary_no_known_invalid"].set_index("metric")
    national = summary[summary["sample"] == "national_primary"].set_index("metric")
    switch = pd.read_csv(DERIVED / "switcher_estimates.tsv", sep="\t").set_index(
        ["level", "metric"])
    covid = pd.read_csv(DERIVED / "covid_estimates.tsv", sep="\t").set_index("metric")
    audit = pd.read_csv(DERIVED / "parlgov_party_status_audit.tsv", sep="\t")
    comparable = audit[(audit.cc != "HR") & audit.status_comparable]
    agreement = (comparable.loc[comparable.status_agrees, "n_speeches"].sum() /
                 comparable.n_speeches.sum())
    codes = "AT BA BE BG CZ DK ES ES-CT ES-GA ES-PV FI FR GB GR HU IT LV NL PL PT RS SI TR UA".split()
    manifests = [json.loads((ROOT / f"results/speaker_identity/{cc}_w36_h50.json").read_text())
                 for cc in codes]
    selected = sum(item["population"]["n_selected"] for item in manifests)
    power = {key: sum(item["power_counts"].get(key, 0) for item in manifests)
             for key in ("Coalition", "Opposition")}
    n = primary.loc["novelty_z"]
    reward = primary.loc["innovation_reward_slope"]
    directed = primary.loc["cross_direction"]
    party = switch.loc[("party", "novelty_z")]
    speaker = switch.loc[("speaker", "novelty_z")]
    stable_speaker = switch.loc[("speaker_stable_party", "novelty_z")]
    multiple_party_speaker = switch.loc[("speaker_multiple_parties", "novelty_z")]
    macros = {
        "SystemN": len(codes), "NationalSystemN": int(national.loc["novelty_z", "n_systems"]),
        "SelectedSpeechN": f"{selected:,}", "LabeledSpeechN": f"{sum(power.values()):,}",
        "CoalitionSpeechN": f"{power['Coalition']:,}", "OppositionSpeechN": f"{power['Opposition']:,}",
        "NoveltyPositive": int(n.positive_systems), "NoveltyMedian": fmt(n.median_sequence_excess),
        "NoveltyLo": fmt(n.median_ci_lo), "NoveltyHi": fmt(n.median_ci_hi),
        "NoveltyP": fmt(n.sign_test_p, 4), "NoveltyHolmP": fmt(n.sign_test_p_holm_within_sample, 4),
        "NationalNoveltyPositive": int(national.loc["novelty_z", "positive_systems"]),
        "RewardNegative": int(reward.negative_systems), "RewardMedian": fmt(reward.median_sequence_excess),
        "RewardLo": fmt(reward.median_ci_lo), "RewardHi": fmt(reward.median_ci_hi),
        "RewardP": fmt(reward.sign_test_p, 3),
        "DirectedPositive": int(directed.positive_systems), "DirectedMedian": fmt(directed.median_sequence_excess),
        "PartySwitcherN": int(party.n_switchers), "PartySwitcherSystemN": int(party.n_systems),
        "PartyRoleBeta": fmt(party.twfe_estimate), "PartyRoleSE": fmt(party.twfe_se),
        "PartyRoleHolmP": fmt(party.twfe_p_holm_within_level, 3),
        "SpeakerSwitcherN": int(speaker.n_switchers), "SpeakerSwitcherSystemN": int(speaker.n_systems),
        "SpeakerRoleBeta": fmt(speaker.twfe_estimate), "SpeakerRoleSE": fmt(speaker.twfe_se),
        "SpeakerRoleHolmP": fmt(speaker.twfe_p_holm_within_level, 3),
        "StableSpeakerN": int(stable_speaker.n_switchers),
        "StableSpeakerSystemN": int(stable_speaker.n_systems),
        "StableSpeakerRoleBeta": fmt(stable_speaker.twfe_estimate),
        "StableSpeakerRoleSE": fmt(stable_speaker.twfe_se),
        "StableSpeakerRoleP": fmt(stable_speaker.twfe_p, 4),
        "StableSpeakerRoleHolmP": fmt(
            stable_speaker.twfe_p_holm_within_level, 4),
        "StableSpeakerEqualMean": fmt(stable_speaker.equal_system_mean),
        "StableSpeakerEqualLo": fmt(stable_speaker.equal_system_ci_lo),
        "StableSpeakerEqualHi": fmt(stable_speaker.equal_system_ci_hi),
        "StableSpeakerPositive": int(stable_speaker.positive_systems),
        "MultiplePartySpeakerN": int(multiple_party_speaker.n_switchers),
        "MultiplePartySpeakerSystemN": int(multiple_party_speaker.n_systems),
        "MultiplePartySpeakerRoleBeta": fmt(multiple_party_speaker.twfe_estimate),
        "MultiplePartySpeakerRoleSE": fmt(multiple_party_speaker.twfe_se),
        "MultiplePartySpeakerRoleP": fmt(multiple_party_speaker.twfe_p, 3),
        "MultiplePartySpeakerRoleHolmP": fmt(
            multiple_party_speaker.twfe_p_holm_within_level, 3),
        "CovidSystemN": int(covid.loc["cross_direction", "n_systems"]),
        "ParlGovAgreement": f"{100 * agreement:.1f}",
    }
    text = "\n".join(
        f"\\newcommand{{\\{key}}}{{{value}}}" for key, value in macros.items()) + "\n"
    (OUT / "results_macros.tex").write_text(text)

    labels = {
        "novelty_z": "Novelty", "innovation_reward_slope": "Innovation payoff",
        "excess_resonance": "Excess resonance", "cross_direction": "Directed uptake balance",
    }
    lines = [
        "\\begin{tabular}{lrrrr}", "\\toprule",
        "Contrast & Positive & Median & 95\\% CI & Sign $p$ \\\\", "\\midrule",
    ]
    for metric in labels:
        row = primary.loc[metric]
        lines.append(
            f"{labels[metric]} & {int(row.positive_systems)}/{int(row.n_systems)} & "
            f"{fmt(row.median_sequence_excess)} & "
            f"[{fmt(row.median_ci_lo)}, {fmt(row.median_ci_hi)}] & "
            f"{fmt(row.sign_test_p, 3)} \\\\")
    lines.extend(["\\bottomrule", "\\end{tabular}"])
    (OUT / "main_results.tex").write_text("\n".join(lines) + "\n")

    switch_rows = [
        ("Party", party),
        ("Speaker (all)", speaker),
        ("Speaker, same party ID", stable_speaker),
        ("Speaker, multiple party IDs", multiple_party_speaker),
    ]
    lines = [
        "\\begin{tabular}{lrrrrr}", "\\toprule",
        "Unit & Actors & Systems & $\\widehat{\\beta}$ & Cluster SE & Holm $p$ \\\\",
        "\\midrule",
    ]
    for label, row in switch_rows:
        lines.append(
            f"{label} & {int(row.n_switchers)} & {int(row.n_systems)} & "
            f"{fmt(row.twfe_estimate)} & {fmt(row.twfe_se)} & "
            f"{fmt(row.twfe_p_holm_within_level, 3)} \\\\"
        )
    lines.extend(["\\bottomrule", "\\end{tabular}"])
    (OUT / "role_switch_results.tex").write_text("\n".join(lines) + "\n")

    robustness = pd.read_csv(DERIVED / "robustness_summary.tsv", sep="\t")
    novelty = robustness[robustness.metric == "novelty_z"].set_index("design")
    payoff = robustness[robustness.metric == "innovation_reward_slope"].set_index("design")
    design_labels = {
        "window_12": "$w=12$, $m=3$",
        "baseline_w36_m3": "$w=36$, $m=3$ (primary)",
        "window_72": "$w=72$, $m=3$",
        "minimum_recipient_2": "$w=36$, $m=2$",
        "minimum_recipient_5": "$w=36$, $m=5$",
    }
    lines = [
        "\\begin{tabular}{lrrr}", "\\toprule",
        "Design & Novelty $+$/24 & Novelty median [95\\% CI] & Payoff median \\\\",
        "\\midrule",
    ]
    for design, label in design_labels.items():
        nrow, prow = novelty.loc[design], payoff.loc[design]
        lines.append(
            f"{label} & {int(nrow.positive_systems)} & "
            f"{fmt(nrow.median_sequence_excess)} "
            f"[{fmt(nrow.median_ci_lo)}, {fmt(nrow.median_ci_hi)}] & "
            f"{fmt(prow.median_sequence_excess)} \\\\")
    lines.extend(["\\bottomrule", "\\end{tabular}"])
    (OUT / "robustness_results.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
