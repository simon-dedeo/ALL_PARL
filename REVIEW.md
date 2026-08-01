# ALL_PARL: Two Timescales of Parliamentary Cognition

This repository contains a comparative study of how the published sequence of
parliamentary debate changes a topic-based novelty--resonance slope. The
authoritative report is
`output/pdf/ALL_PARL_research_plan_results.pdf`; its LaTeX source, generated
tables, figures, code, and claim audit are version-controlled beside it.

## Finding

Across 5,149,971 speeches in 42 corpora representing 33 primary parliamentary
systems, observed within-day order produces a larger novelty--resonance slope
than matched speech shuffles in every corpus. The primary-system median
within-day premium is 0.191 (system-bootstrap 95% interval 0.144--0.215).
The slower chronology of intact sitting days behaves differently: its premium
is negative in 40 of 42 corpora, with a primary-system median of -0.017. The
general comparative result is therefore an opposite-sign, two-timescale
sequence pattern.

A paired 2017--2019 versus 2020--2021 comparison across 32 systems finds no
statistically distinguishable change in the within-day order premium but a more
negative day-order premium. Six annual first-difference models linking the two premiums to V-Dem
legislative constraints, deliberative democracy, and electoral democracy yield
no Holm-adjusted association. These are descriptive results: neither metric is
interpreted as persuasion, deliberative quality, or a democracy score.

Operationally, novelty is a focal speech's average topic distance from the
previous 36 speeches; transience is its distance from the next 36; resonance is
novelty minus transience. The within-day contrast shuffles speeches inside the
same sitting day. The day-order contrast shuffles intact days inside the same
year. “Uptake” and “segmentation” are possible mechanisms, not names for what
the randomizations identify. Question--answer structure, scripted turn order,
party coordination, scheduled topics, calendar cycles, and transcript ordering
are alternative explanations.

## Reading order

1. `output/pdf/ALL_PARL_research_plan_results.pdf` -- main paper (five pages),
   references, and technical appendices.
2. `notes/CLARITY_AUDIT.md` -- operational definitions and alternative explanations.
3. `notes/CLAIM_AUDIT.md` -- claim-to-artifact map and interpretive boundaries.
4. `PROVENANCE.md` -- source, license, retrieval, transformation, and storage
   record.
5. `notes/LITERATURE_SYNTHESIS.md` -- political- and cognitive-science
   foundations and the resulting research program.
6. `notes/PRODUCTION_AUDIT.md` -- implementation defects, corrections, and the
   fail-closed focal sensitivity freeze.

Earlier result notes remain in the repository as a transparent error history;
they are not citable project findings.

## Reproduce the comparative result

The frozen all-corpus outputs are in `results/comparative_cognition/`. Each JSON
records its input hashes, population, randomization arguments, script hashes,
and diagnostics. To validate and synthesize them:

```bash
python code/test_comparative_cognition.py
python code/validate_comparative_cognition.py --root .
python code/synthesize_comparative_cognition.py --root .
```

The first program tests randomization and estimator invariants. The second
fails closed on all 42 expected corpora, exact replication counts, hashes,
population rules, ordering diagnostics, annual cells, and permutation
identities. The third creates the de-duplicated system summaries, COVID and
V-Dem diagnostics, LaTeX tables, and figures.

The focal 12-corpus grid varies speech windows and length thresholds and uses
1,000 within-day permutations, 500 intact-day permutations, and 500
boundary-safe bootstrap replicates per cell:

```bash
python code/test_research_robust.py
python code/validate_production.py --root .
Rscript code/synthesize_production.R . results/production_v3 \
  results/composition_production --strict
```

Build the report from `output/pdf/` with `latexmk -pdf
-interaction=nonstopmode -halt-on-error ALL_PARL_research_plan_results.tex`.

## Data organization

Raw archives, parsed corpora, fitted topic models, and large result payloads are
excluded from Git. Their authoritative source trees remain on akdeniz; a
resumable Mac transfer under `corpora/` and `results/` was paused before
byte-complete certification. Small derived tables, frozen crosswalks,
validation records, source code, and the report are tracked.

The UK target is the House of Commons. Corpus group labels are not assumed to
mean the same thing across sources: all groups are retained unless a chamber is
substantively fixed, and no context or permutation crosses a group boundary.
Japan is a held-out corpus: 3,179,360 speeches from 1947--1965 have been parsed
and validated, but no accepted topic model or novelty--resonance result is
included.

## Scientific boundary

The matched permutations identify sequential dependence conditional on the
fitted topic representation and retained transcript, not a causal effect of
institutional rules. Forty-one of 42 topic models reached their iteration cap
before the requested convergence threshold. The next decisive study must
validate speaker and party roles, recover formal agenda boundaries, estimate
directed opposition-to-government uptake, and link textual propagation to
amendments, oversight responses, and policy change.
