# ALL_PARL: Political Roles and Parliamentary Cognition

This public repository contains two comparative investigations extending the
novelty--resonance framework of Barron et al. (PNAS 2018). The speaker-identity
study is the current lead paper; the earlier two-timescale study remains a
separate, complementary investigation.

## 1. Who Departs from the Debate? (lead paper)

[Read the paper](output/pdf/speaker_identity.pdf) (APSR-style author--date
manuscript; abstract: 150 words; main text: ten pages, excluding references and
appendices).

Across 1,643,387 selected non-chair speeches in 24 European parliamentary
systems, raw actor comparisons obscure a political division of exploration.
After subtracting a matched within-day order null, opposition speech is more
novel than governing-coalition speech in 19/24 systems (median .028 within-year
SD; system-bootstrap 95% interval [.014, .049]). The same 67 parties also become
more novel when observed in opposition. Most importantly, among 451 named
legislators who retain one exact party identifier throughout the corpus, the
same person becomes more novel when that party enters opposition (+.029 SD,
actor-cluster SE .009, Holm p=.0086), conditional on speaker and
parliament-year fixed effects. The 180 legislators with multiple party
identifiers show no detectable change; that category can include actual
switches, mergers, alliances, or metadata changes. Propagation is less general: the
novelty--resonance payoff tends to favor coalition speech, while directed
opposition-to-government versus government-to-opposition uptake is balanced
across systems.

### Main findings at a glance

[![Opposition novelty is positive in 19 of 24 parliamentary systems, and the
same parties and same-party legislators become more novel in opposition while
legislators with multiple party identifiers do not show a detectable change.](output/speaker_identity/figures/readme_main_claims.png)](output/pdf/speaker_identity.pdf)

*Panel A subtracts the novelty gap expected from the same speeches shuffled
within sitting days. Panel B follows actors across governing roles with actor
and parliament-year fixed effects. Bars are 95% actor-cluster intervals; the
relationships are observational.*

The result is an allocation of transcript-level exploration, not proof of
creativity, persuasion, learning, or policy influence. COVID-19 comparisons and
first-differenced V-Dem legislative constraints show no common shift, so these
measures are not validated indicators of democratic backsliding. Croatia is
excluded from confirmatory inference after an external ParlGov audit found its
corpus power-status field historically invalid.

Reproduce and validate the study:

```bash
PYTHONPATH=code python code/test_speaker_identity.py
python code/test_speaker_party_classification.py
python code/validate_speaker_identity.py
# Rebuilding this tracked crosswalk requires the production corpora.
nice -n 10 python code/build_speaker_party_classification.py
PYTHONPATH=code python code/synthesize_speaker_identity.py
PYTHONPATH=code python code/synthesize_speaker_identity_robust.py
python code/write_speaker_identity_tables.py
python code/build_speaker_identity_coverage.py
python code/plot_speaker_identity.py
```

Start with [notes/SPEAKER_IDENTITY_CLAIM_AUDIT.md](notes/SPEAKER_IDENTITY_CLAIM_AUDIT.md)
for the claim-to-artifact map and
[notes/SPEAKER_IDENTITY_DESIGN.md](notes/SPEAKER_IDENTITY_DESIGN.md) for the
design and interpretive boundary. Frozen production outputs are under
`results/speaker_identity*`; compact derived panels are under
`data/derived/speaker_identity`.

## 2. Two Timescales of Parliamentary Cognition

[Read the earlier paper](output/pdf/ALL_PARL_research_plan_results.pdf).

Across 5,149,971 speeches in 42 corpora, published within-day order raises the
novelty--resonance slope relative to matched speech shuffles in every corpus,
while shuffling intact sitting days within years produces the opposite-sign
pattern in 40/42. This establishes that transcript sequencing operates at two
distinct scales; it does not identify persuasion or deliberative quality.

Its claim audit, provenance, and production record are in
[notes/CLAIM_AUDIT.md](notes/CLAIM_AUDIT.md), [PROVENANCE.md](PROVENANCE.md), and
[notes/PRODUCTION_AUDIT.md](notes/PRODUCTION_AUDIT.md).

## Data boundary

Raw archives, parsed corpora, and fitted topic matrices are intentionally not
Git objects. Small frozen outputs record exact input, estimator, and result
hashes; third-party data retain their original licenses. The UK corpus is the
House of Commons. Corpus-specific topic representations support within-corpus
contrasts, not unqualified cross-language level comparisons.
