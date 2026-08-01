# Claim audit: Two Timescales of Parliamentary Cognition

Audit date: 2026-08-01. This file maps every quantitative or potentially
contestable main-text claim to a generated artifact. `PASS` means the statement
is directly reproduced by the cited output; `QUALIFIED` marks an interpretation
whose alternatives remain explicit in the paper.

| Claim | Evidence | Status / qualification |
|---|---|---|
| Abstract is under 250 words | `output/pdf/ALL_PARL_research_plan_results.tex`; source-level counter = 215 words after expanding generated macros | PASS |
| 42 usable corpora, 33 frozen primary systems | `data/derived/vdem_v16/comparative_crosswalk.csv`; `results/derived/comparative_cognition/comparative_summary.json` | PASS |
| 5,149,971 analyzed speeches; 3,503,621 in primary systems | `comparative_summary.json`; 42 per-corpus JSON manifests | PASS |
| 762 estimable annual cells; two candidate cells excluded after complete-window trimming | `annual_corpus_results.tsv`; `annual_complete_window_exclusions.tsv` (CZ 2013, SE 2022) | PASS |
| UK analysis is House of Commons | `results/comparative_cognition/GB_w36_h50.json` (`target_group=commons`) | PASS |
| Within-day order premium is positive and permutation-significant in 42/42 corpora | `global_corpus_results.tsv`: `within_day_premium>0` and `p_within_greater<=.05` | PASS; this is published-sequence dependence, not identified listening or learning; prevalence is not treated as 42 independent country observations |
| Primary-system median within-day order premium is 0.191, 95% system-bootstrap interval [0.144, 0.215] | `comparative_summary.json` | PASS |
| Day-order premium is negative in 40/42 corpora and lower-tail significant in 35/42 | `global_corpus_results.tsv`; `comparative_summary.json` | PASS |
| Primary-system median day premium is -0.017, 95% system-bootstrap interval [-0.026, -0.010] | `comparative_summary.json` | PASS |
| Median 57.8% of raw Gamma is reproduced after within-day order is destroyed | `comparative_summary.json`, primary-system `median_mechanical_share` | PASS; a descriptive ratio, not variance decomposition |
| COVID comparison includes 32 parliamentary systems; local change -0.010 [-0.029, 0.006], day change -0.016 [-0.026, -0.008] | `pandemic_summary.tsv` | PASS; paired common-shock description, not a causal emergency-law effect |
| Country-aggregated COVID sensitivity preserves the day result | `pandemic_summary.tsv`: country day change -0.0146 [-0.0220, -0.0076] | PASS |
| Six V-Dem models each use 507 consecutive changes from 30 countries; none survives Holm correction | `vdem_first_difference_models.tsv`: 0/6 `p_holm<=.05` | PASS; absence of a stable linear association is not proof of independence |
| The moving-boundary day sensitivity is null through 2018, negative when 2020 enters the 2019/2020 post-windows, and positive in the 2021/2022 windows | pandemic_boundary_sensitivity.tsv | PASS; moving windows overlap and eligibility changes |
| COVID-period day-order premium becomes more negative while the within-day contrast is statistically unchanged | COVID intervals above | PASS descriptively; stronger agenda segmentation is only one interpretation, alongside scheduling, transcript, composition, remote procedure, and concurrent secular changes |
| Observed day order attenuates the novelty--resonance slope in most corpora | negative day premium prevalence and median | PASS; `Delta_D` identifies a comparison with randomized intact-day placement, not formal agenda causality or adjacent-day similarity |
| 41 of 42 LDA runs reached the 1,000-iteration cap without the requested convergence threshold | `results/lda_convergence.tsv` (41 explicit failures; GB is the sole exception) | PASS |
| Japanese held-out corpus has 3,179,360 parsed speeches and no accepted topic/NTR model | `notes/JAPAN_PROVENANCE.md`; `data/derived/japan/preprocess_validation.json` | PASS |
| Distributed cognition, grounding/alignment, and event segmentation support the two-scale theory | Hutchins (1995); Clark & Brennan (1991); Pickering & Garrod (2004); Zacks et al. (2007) | QUALIFIED analogical mechanism; paper explicitly denies literal-mind and performance claims |
| Crisis and backsliding motivate decoupled scales | Griglio (2020); Bolleyer & Salát (2021); Louwerse et al. (2021); Bermeo (2016); Waldner & Lust (2018) | PASS as literature-grounded motivation; the present tests remain descriptive |
| Main paper is at most ten pages excluding references/appendices | Compiled PDF: main text pp. 1--5; references begin p. 6; appendices begin p. 7 | PASS |

## Claims deliberately not made

- Gamma is not called persuasion, collective intelligence, deliberative
  quality, policy learning, democratic vitality, or a democracy index.
- Within-day and day permutations are not described as randomized political
  treatments.
- COVID-19 and V-Dem estimates are not causal.
- Topic-model levels are not treated as validated cross-lingual country ranks.
- Event labels in the case figure are not fitted change points.
