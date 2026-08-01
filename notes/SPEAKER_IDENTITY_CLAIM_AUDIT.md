# Claim audit: Who Departs from the Debate?

This file maps the paper's empirical claims to frozen outputs. Unless a row
explicitly says otherwise, results are descriptive or associational. “Novelty”
means topic-mixture distance from prior speech. “Uptake” means future transcript
similarity, not listening, agreement, persuasion, policy adoption, or welfare.

## Population and metadata

| Claim | Frozen evidence | Check |
|---|---|---|
| 25 corpora were computed; Croatia was excluded before synthesis; 24 systems remain. | `results/speaker_identity/VALIDATION.json`; `data/derived/speaker_identity/MANIFEST.json` | PASS |
| The primary population contains 1,643,387 selected non-chair speeches; 1,242,150 have exact power labels (524,553 Coalition; 717,597 Opposition). | Sum of `population.n_selected` and `power_counts` in the 24 primary `results/speaker_identity/*_w36_h50.json` manifests; claim-linked macros from `code/write_speaker_identity_tables.py` | PASS |
| The British target is the House of Commons. | `results/speaker_identity/GB_w36_h50.json`; fail-closed Commons override in `code/validate_speaker_identity.py` | PASS |
| All 24 analyzed systems use ParlaMint 5.0; eight separately acquired, parsed alternatives for overlapping parliaments are disclosed but do not enter the estimates. | `corpus_coverage.tsv`; `CORPUS_COVERAGE_MANIFEST.json`; `PROVENANCE.md` | PASS |
| Exact comparable ParlGov labels agree for 99.5% of speech outside Croatia; 47% of labeled national speech is comparable. | Speech-weighted recomputation from `parlgov_party_status_audit.tsv`, excluding HR; database and hashes in `PARLGOV_AUDIT.json` | PASS |
| Croatia's power field is historically invalid for government/opposition inference. | HR rows in `parlgov_party_status_audit.tsv`; 49.94% agreement among comparable HR speech and dated HDZ checks | EXCLUDED |

## Comparative findings

| Claim | Frozen evidence | Check |
|---|---|---|
| Raw opposition novelty is positive in 9/24 systems. | `corpus_gaps.tsv`, `novelty_z`, `observed_gap` | PASS |
| Sequence-excess opposition novelty is positive in 19/24; median .027752, system-bootstrap 95% CI [.014098, .049272], exact sign p=.006611, Holm p=.046275 across seven primary metrics. | `comparative_summary.tsv`, sample `primary_no_known_invalid`, metric `novelty_z` | PASS |
| Fourteen systems change novelty sign after order-null subtraction. | Sign comparison of `observed_gap` and `sequence_excess` in `corpus_gaps.tsv` | PASS |
| The national-only result is positive in 16/21; median .022280, CI [.012590, .037188]. | `comparative_summary.tsv`, sample `national_primary`, metric `novelty_z` | PASS |
| Opposition's innovation-payoff contrast is negative in 16/24; median -.020193, CI [-.051189, .003391], sign p=.151590. | `comparative_summary.tsv`, primary sample, metric `innovation_reward_slope` | PASS; directional tendency only |
| Directed balance is positive in 12/24; median .005010, CI [-.017294, .056497]. | `comparative_summary.tsv`, primary sample, metric `cross_direction` | PASS; no general direction |

## Same actors under different governing roles

| Claim | Frozen evidence | Check |
|---|---|---|
| Among 67 parties in 16 systems, opposition predicts +.029896 novelty SD (actor-cluster SE .010333; raw p=.005160; Holm p=.020641) with actor and parliament-year fixed effects. | `switcher_estimates.tsv`, `party` × `novelty_z` | PASS; observational switching |
| Among all 631 switching speakers in 17 systems, the coefficient is +.022032 (SE .006996; raw p=.001714; Holm p=.006858). | `switcher_estimates.tsv`, `speaker` × `novelty_z` | PASS; observational switching |
| The 631 speakers partition exactly into 451 same-party-ID and 180 multiple-party-ID speakers. | `speaker_party_classification.tsv.gz`; `code/test_speaker_party_classification.py` | PASS |
| Among 451 speakers who retain exactly one party identifier across every selected speech, opposition predicts +.028872 novelty SD (SE .009359; raw p=.002161; Holm p=.008643). | `switcher_estimates.tsv`, `speaker_stable_party` × `novelty_z`; classification definition and hashes in `SPEAKER_PARTY_CLASSIFICATION_MANIFEST.json` | PASS; clean same-person/same-recorded-party comparison, but not causal |
| The stable-party-ID equal-system mean is .004641, CI [-.019496, .028893], positive in 8/15 systems. | Same estimate row | PASS; pooled relationship is not uniform across systems |
| Among 180 speakers with two or more party identifiers, the coefficient is +.008560 (SE .008390; raw p=.308981; Holm p=.926942). | `switcher_estimates.tsv`, `speaker_multiple_parties` × `novelty_z` | PASS; no detectable relationship |
| “Multiple party identifiers” is not reported as confirmed party switching. | Crosswalk stores exact key sets; definition explicitly allows mergers, alliances, and metadata changes | PASS |
| No stable-party-ID speaker effect is detected for excess resonance or either directed-recipient measure after multiplicity adjustment. | Remaining `speaker_stable_party` rows of `switcher_estimates.tsv`; all Holm p=1 | PASS |

## Temporal and stress tests

| Claim | Frozen evidence | Check |
|---|---|---|
| Common-window 2015–2021 trends are null for novelty, payoff, and directed balance. | `temporal_trends.tsv`; null-imposed wild-cluster p=.58, .1536, .9494 | PASS |
| COVID comparisons show no common change across 22 continuously observed systems. | All five rows of `covid_estimates.tsv`; every system-bootstrap CI contains zero | PASS; exploratory, not preregistered |
| First-differenced legislative constraints do not predict novelty, payoff, opposition-to-government uptake, or directed balance. | `vdem_estimates.tsv`, `first_difference_with_year_fe`; wild-cluster p=.3975–.8670 and Holm p=1 | PASS; not a validated backsliding indicator |

## Robustness and computational integrity

| Claim | Frozen evidence | Check |
|---|---|---|
| All 25 production corpora, 253 frozen files, 90 locally readable input hashes, and 35 remote input-hash records pass the fail-closed gate. | `results/speaker_identity/VALIDATION.json` | PASS |
| All 120 specification cells pass argument, program-hash, input-hash, and replicate-count checks. | `ROBUSTNESS_MANIFEST.json`, `executed_cells=120`, `status=PASS` | PASS |
| Novelty is positive in 19/24 at w=12 and w=36, attenuating to 16/24 at w=72 with CI crossing zero; baseline rank correlation at w=72 is .883. | `robustness_summary.tsv`, `novelty_z` | PASS; longest horizon is not conventionally decisive |
| Forty-one of 42 parent-project LDA runs reached 1,000 iterations without meeting the configured convergence threshold. | `results/lda_convergence.tsv`; 41 explicit “Did not converge” records and one converged GB record | PASS; disclosed as a representation limitation |

## Reporting and interpretive audit

- The abstract is 150 words after LaTeX macro expansion, meeting the current
  APSR 150-word ceiling.
- Main text occupies pages 1–10; references begin on page 11 and appendices on
  page 14. The main body uses author–date citations and moves formal KL,
  directed-uptake, fixed-effect, robustness, stress, and provenance details to
  appendices.
- The paper does **not** describe crisis or backsliding predictions as
  preregistered. They are exploratory stress tests.
- Croatia never enters primary, switcher, COVID, temporal, or V-Dem synthesis.
- Subnational Spanish legislatures enter comparative analysis but are excluded
  from V-Dem models.
- The same-party-ID speaker result is explicitly distinguished from confirmed
  party switching and from a causal effect of turnover.
- Country-specific topic levels are never ranked on a common language scale.
- The 72-speech attenuation, incomplete external metadata coverage,
  topic-model convergence issue, nonrandom role switching, pooled-versus-system
  uncertainty, and absence of policy outcomes are disclosed.
- The appendix declares generative-AI assistance and human responsibility for
  design, verification, and interpretation.
- Bibliography names with diacritics are encoded directly in UTF-8. The compiled
  PDF audit requires Bäck, Müller, Döring, König, and Çöltekin and rejects the
  formerly printed quote-mark corruptions.
- The appendix coverage timeline distinguishes the 24 ParlaMint corpora used in
  estimation from eight separately acquired alternatives. Its endpoints are
  access ranges, not claims of uninterrupted observation.
