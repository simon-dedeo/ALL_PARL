# Claim audit: Who Gets to Innovate?

This file maps each headline statement in `output/speaker_identity/speaker_identity.tex`
to a frozen result. Values are descriptive or associational unless explicitly
identified by a matched randomization. “Uptake” always means future transcript
similarity, not listening, agreement, persuasion, policy adoption, or welfare.

## Population and metadata

| Claim | Frozen evidence | Check |
|---|---|---|
| 25 corpora were computed; Croatia was excluded before confirmatory synthesis; 24 systems remain. | `results/speaker_identity/VALIDATION.json`; `data/derived/speaker_identity/MANIFEST.json` (`codes`, `known_invalid_power_metadata_excluded`) | PASS |
| The primary population contains 1,643,387 selected non-chair speeches, of which 1,242,150 have exact power labels (524,553 Coalition; 717,597 Opposition). | Sum of `population.n_selected` and `power_counts` in the 24 primary `results/speaker_identity/*_w36_h50.json` manifests; emitted as LaTeX macros by `code/write_speaker_identity_tables.py` | PASS |
| The UK target is the House of Commons. | `results/speaker_identity/GB_w36_h50.json` arguments and input hashes; fail-closed Commons override in `code/validate_speaker_identity.py` | PASS |
| Exact comparable ParlGov labels agree for 99.5% of speech outside Croatia; 47% of labeled national speech is comparable. | Speech-weighted recomputation from `parlgov_party_status_audit.tsv`, excluding HR; source DOI and database hash in `PARLGOV_AUDIT.json` | PASS |
| Croatia's power field is historically invalid for confirmatory government/opposition inference. | HR rows in `parlgov_party_status_audit.tsv` and documented HDZ date checks; only 49.94% agreement among comparable HR speech | EXCLUDED |

## Comparative findings

| Claim | Frozen evidence | Check |
|---|---|---|
| Raw opposition novelty is positive in 9/24 systems. | `corpus_gaps.tsv`, metric `novelty_z`, column `observed_gap` | PASS |
| Sequence-excess opposition novelty is positive in 19/24 systems; median .027752, system-bootstrap 95% CI [.014098, .049272], exact sign p=.006611, Holm p=.046275 across seven metrics. | `comparative_summary.tsv`, sample `primary_no_known_invalid`, metric `novelty_z` | PASS |
| Fourteen corpora change novelty sign after the order-null subtraction. | Sign comparison of `observed_gap` and `sequence_excess` in `corpus_gaps.tsv` | PASS |
| The national-only result is positive in 16/21 systems; median .022280, CI [.012590, .037188]. | `comparative_summary.tsv`, sample `national_primary`, metric `novelty_z` | PASS |
| Opposition's innovation-payoff contrast is negative in 16/24; median -.020193, CI [-.051189, .003391], sign p=.151590. | `comparative_summary.tsv`, primary sample, metric `innovation_reward_slope` | PASS; directional tendency only |
| Directed balance is positive in exactly 12/24 systems; median .005010, CI [-.017294, .056497]. | `comparative_summary.tsv`, primary sample, metric `cross_direction` | PASS; no general direction |

## Within-actor, temporal, and stress tests

| Claim | Frozen evidence | Check |
|---|---|---|
| Among 67 role-switching parties in 16 systems, opposition predicts +.029896 novelty SD (actor-cluster SE .010333; Holm p=.020641) with party and parliament-year fixed effects. | `switcher_estimates.tsv`, party × `novelty_z` | PASS; observational switching |
| Among 631 switching speakers in 17 systems, the corresponding coefficient is +.022032 (SE .006996; Holm p=.006858). | `switcher_estimates.tsv`, speaker × `novelty_z` | PASS; observational switching |
| No switcher effect is detected for excess resonance or either directed-recipient measure. | Remaining rows of `switcher_estimates.tsv`; all within-level Holm p=1 | PASS |
| Common-window 2015–2021 trends are null for novelty, payoff, and directed balance. | `temporal_trends.tsv`; null-imposed wild-cluster p=.58, .1536, .9494 | PASS |
| COVID comparisons show no common change across 22 continuously observed systems. | All five rows of `covid_estimates.tsv`; every system-bootstrap CI contains zero | PASS |
| First-differenced legislative constraints do not predict novelty, payoff, opposition-to-government uptake, or directed balance. | `vdem_estimates.tsv`, model `first_difference_with_year_fe`; wild-cluster p=.3975–.8670 and Holm p=1 | PASS; not a validated backsliding indicator |

## Robustness and computational integrity

| Claim | Frozen evidence | Check |
|---|---|---|
| All 25 production corpora, 253 frozen files, 90 locally readable input hashes, and 35 remote input-hash records pass the fail-closed gate. | `results/speaker_identity/VALIDATION.json` | PASS |
| All 120 specification cells pass argument, program-hash, input-hash, and replicate-count checks (24 baseline plus 96 nonbaseline). | `data/derived/speaker_identity/ROBUSTNESS_MANIFEST.json`, `executed_cells=120`, `status=PASS` | PASS |
| Novelty remains positive in 19/24 at w=12 and w=36, but attenuates to 16/24 at w=72 with CI crossing zero; baseline rank correlation at w=72 is .883. | `robustness_summary.tsv`, metric `novelty_z` | PASS; longest horizon is not conventionally decisive |
| Recipient minima 2, 3, and 5 leave the novelty result at 19/24 and essentially identical at w=36. | `robustness_summary.tsv` | PASS |

## Interpretive and reporting audit

- The abstract is 216 words after LaTeX macro expansion (<250).
- Main text ends on page 6; references begin on page 7. The ten-page main-text
  ceiling is satisfied.
- Croatia never enters primary, switcher, COVID, temporal, or V-Dem synthesis.
- Subnational Spanish legislatures enter comparative analysis but are excluded
  from V-Dem models.
- Country-specific LDA levels are never ranked as a common scale; contrasts are
  standardized within parliament-group-year and summarized across systems.
- The 72-speech attenuation, external metadata coverage limits, topic-model
  dependence, nonrandom role switching, and absence of policy outcomes are
  disclosed.
