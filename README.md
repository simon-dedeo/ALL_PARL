# Two Timescales of Parliamentary Cognition

This repository studies how the published order of parliamentary speech changes
a topic-based relationship between novelty and what follows. It extends Barron
et al. (PNAS 2018) across 5,149,971 speeches, 42 corpora, and 33 primary
parliamentary systems.

The authoritative report is
[output/pdf/ALL_PARL_research_plan_results.pdf](output/pdf/ALL_PARL_research_plan_results.pdf).

## What is measured

For each focal speech:

- Novelty is its average topic distance from the previous 36 speeches.
- Transience is its average topic distance from the next 36 speeches.
- Resonance is novelty minus transience.
- Gamma is the regression slope of resonance on novelty across speeches.

Example: a finance proposal that differs from the prior debate has high
novelty. If the next speeches discuss the proposal's finance topics, its
transience is lower and its resonance is positive. If debate returns to
unrelated business, its transience remains high and its resonance is near zero
or negative.

Raw Gamma is partly mechanical because resonance contains novelty and speeches
from the same day share topics. The analysis therefore uses two matched
permutations:

1. The within-day order premium compares Gamma in published order with Gamma
   after the same day's speeches are shuffled.
2. The day-order premium compares Gamma in published order with Gamma after
   intact sitting days are shuffled within calendar year.

A positive within-day premium means only that published same-day adjacency
raises the novelty--resonance slope. A negative day-order premium means only
that observed placement of intact days lowers the slope relative to randomized
day placement.

## Main result

The within-day order premium is positive and permutation-significant in all 42
corpora. Its median across 33 de-duplicated systems is 0.191 (system-bootstrap
95% interval 0.144--0.215). The day-order premium is negative in 40 of 42
corpora and has an exact lower-tail p-value at or below .05 in 35; its system median is -0.017
(-0.026 to -0.010).

This is a general two-timescale sequence pattern, not proof that speakers learn
from one another or that governments deliberately segment debate. Question and
answer formats, procedural turn taking, party scripts, agenda-item clustering,
calendar cycles, bill batching, and transcript conventions are all plausible
explanations. Directed speaker, party, and agenda metadata are needed to
separate them.

A paired 2017--2019 versus 2020--2021 comparison across 32 systems leaves the
within-day premium statistically unchanged but makes the day-order premium more
negative. None of six annual first-difference associations with V-Dem survives
Holm correction. These are descriptive political-stress diagnostics, not
causal effects or democracy scores.

## Reading order

1. The PDF report: main paper, references, and technical appendices.
2. notes/CLARITY_AUDIT.md: operational definitions and alternative explanations.
3. notes/CLAIM_AUDIT.md: each main claim mapped to a generated artifact.
4. PROVENANCE.md: source, license, retrieval, transformation, and storage record.
5. notes/LITERATURE_SYNTHESIS.md: political- and cognitive-science foundations.
6. notes/PRODUCTION_AUDIT.md: implementation and fail-closed validation record.

Earlier notes remain as a transparent error history; they are not citable
project findings.

## Reproduction

Validate and synthesize the frozen all-corpus outputs:

    python code/test_comparative_cognition.py
    python code/validate_comparative_cognition.py --root .
    python code/synthesize_comparative_cognition.py --root .

Validate the focal 12-corpus specification and bootstrap grid:

    python code/test_research_robust.py
    python code/validate_production.py --root .
    Rscript code/synthesize_production.R . results/production_v3 results/composition_production --strict

Build the paper:

    cd output/pdf
    latexmk -pdf -interaction=nonstopmode -halt-on-error ALL_PARL_research_plan_results.tex

## Data and scientific boundary

Raw archives, parsed corpora, fitted topic models, and large payloads are
excluded from Git. Small frozen outputs, crosswalks, validation records, code,
and the report are version-controlled. Third-party corpora retain their source
licenses; this repository does not relicense them.

The UK target is the House of Commons. Context windows and permutations never
cross source group boundaries. Japan is held out: 3,179,360 Diet speeches from
1947--1965 are parsed and validated, but no accepted topic model or sequence
result is included.

Forty-one of 42 topic models reached the 1,000-iteration cap before the requested
convergence threshold. The matched permutations remain interpretable
conditional on each fitted representation, but cross-language levels and
country rankings are not treated as validated. See the report and provenance
record for the full limitations.
