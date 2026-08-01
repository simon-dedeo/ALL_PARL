# Production audit: matched-population v3

Date: 2026-08-01

This file records the analysis used for the final research memorandum. It supersedes the numerical claims in `notes/REVIEW_RESPONSE.md` and `notes/RESULTS.md`; those files remain as an error trail.

## Additional defects found after Claude's response

1. **Chairs still entered non-chair neighborhoods.** Claude computed NTR on an all-role sequence and masked chairs only in the slope. Version 3 removes chairs before NTR and before either null.
2. **Observed and null populations differed.** Claude's displayed non-chair observed value was paired with an all-role null. Version 3 uses exactly the same non-chair, largest-chamber population in observed and randomized sequences.
3. **Artificial bootstrap joins.** Concatenated moving blocks made unrelated block endpoints into neighboring speeches. Version 3 computes NTR separately inside each sampled block and pools only complete-window interiors.
4. **Full/local contrast mismatch.** An earlier corrected script attached an era-local bootstrap interval to a full-sequence point contrast. Version 3 reports the two estimands in separate columns.
5. **The null's political meaning was too broad.** A within-day shuffle identifies the premium associated with within-sitting speech order while preserving day chronology. Version 3 adds a complementary shuffle of intact day blocks within calendar year to assess slower agenda chronology.
6. **Random streams were coupled.** Changing the number of permutations changed the bootstrap draws. Version 3 derives independent within-day, day-block, and bootstrap streams from one master seed.
7. **Sequence ordering was assumed.** Version 3 checks for date reversals before analysis and defines permutation blocks from contiguous date runs.

The deterministic unit test in `code/test_research_robust.py` verifies the optimized NTR formula against a naive KL implementation and checks both permutation invariants and finite boundary-safe bootstrap output.

## Primary specification

- corpus population: speeches with at least 50 in-vocabulary tokens;
- largest chamber only;
- chairpersons removed before sequence construction;
- KL window: 36 speeches in each direction;
- within-day permutations: 1,000;
- intact-day-block permutations within calendar year: 500;
- boundary-safe moving-block bootstrap: 500 replicates, block length 720;
- master seed: 20260801;
- all input files and the executing script SHA-256 hashed in each result JSON.

The result JSON schema did not embed hashes for the two imported Python modules,
`code/ntr.py` and `code/era_harmonized.py`. This is a provenance omission, even
though both are small and Git-tracked. Before freezing the results, the local and
ORCHARD execution copies were checked byte-for-byte: their SHA-256 values are
`fcfaf58039452ed6de26c140f138c9ea95ba9d485d0ec163afaa6e723b0ad9c0` and
`f9dbfe94c0d8a3607aab174967ab5aad0104ececa18c2ab15b0d775156f8e57d`,
respectively. The fail-closed validator now enforces those hashes. Future result
schemas should record all imported analysis modules at execution time rather
than reconstructing this fact retrospectively.

The observational unit is an individual intervention throughout. Each input row
maps one-to-one to a nonblank, unique speech ID and chamber label, then to one
topic-mixture vector and one dated metadata record; N/T/R is computed for that
speech. The selection audit verifies document/ID/chamber row identity and ID
uniqueness for all twelve focal corpora. Days, years, and eras supply only
permutation strata, chronology checks, and reporting labels.

The production implementation is `code/research_robust.py`; the frozen ORCHARD execution copy is `research_robust_v3.py`. Slurm baseline jobs are 128590 and 128619. Scale, length, block, and annual jobs are recorded in their result manifests and Slurm accounting.

Production arrays submitted during the final audit include: `128651` (remaining
minimum-length 100 cases), `128652` (minimum-length 200, all focal corpora),
`128666` and `128667` (missing Croatia/UK window 12 and 72 cells), `128668`
(block length 180 for six long corpora), and `128707`/`128725` (block length
2,880 for the same six). Block-length runs use 500 bootstrap replicates and 100
replicates for each null because only the independently seeded bootstrap interval
is used from those files. Annual job `128636` completed all six long corpora.

## Aggregation defect found during production

The first draft of `code/synthesize_production.R` alphabetically sorted era labels
when selecting first and last periods. Most current labels have numeric prefixes,
but label sorting is not a defensible chronology invariant; the production writer
also emits rows by label, so preserving its row order would not repair the defect.
The aggregator now takes chronology from the frozen year-bounded era crosswalk,
rejects duplicate or unmatched corpus-era keys, preserves that chronology in all
first differences and V-Dem changes, and fails unless exactly one direct endpoint
contrast exists. Strict mode also requires the full window/length grid, six annual
series, and both block-length grids before generating final results.

`code/validate_production.py` is the fail-closed freeze gate. It verifies 72
primary/window/length outputs, 12 block-length outputs, six annual series, and 12
composition outputs; checks arguments, seed, date diagnostics, the frozen script
hash, and stable per-corpus input hashes; and writes SHA-256 values for every
frozen production file.

The final gate passed with 12 corpora, 72 primary specifications, 12
block-length specifications, six annual series, 12 composition outputs, and 290
manifested files. It emitted no warnings or errors. All 72 primary cells use
1,000/500/500 replications; all six UK cells explicitly target the Commons.

## Replication-count defect found by the freeze gate

The first nominally complete 72-cell directory still mixed production runs with
41 exploratory sensitivity cells using 250 within-day permutations, 100 day-block
permutations, and 300 bootstrap replicates. The synthesis script could read those
files, but the validator correctly rejected them against the declared
1,000/500/500 design. The 40 affected non-UK cells were resubmitted as ORCHARD
arrays `128811`--`128814`; the affected UK `h=20` cell was already running as the
explicit-Commons job `128760`. Final synthesis uses only the replacement files.
This incident is why file presence alone is never treated as production
completeness.

## Fixed House of Commons target

The original code selected the largest chamber after applying the modeled-token
threshold. This was stable across the production grid except for the United
Kingdom at `h=200`, where the population switched from the Commons to the Lords
because Lords interventions are disproportionately long. There are 435,319
Commons utterances in the modeled input; 93,216 survive 50 tokens and 24,869
survive 200, compared with 188,808, 69,746, and 28,936 in the Lords. Following
the substantive decision that Commons is the proper UK target, all six UK cells
were rerun with an explicit `--chamber commons` target (ORCHARD jobs
`128757`--`128762`) and replace their automatic-selection counterparts in final
synthesis. Their manifests record script SHA-256
`9d57312c2cebc43a981bba44b152f797d15dd286890329a3a00188d975d66654`
and the targeted argument. The validator requires Commons in every UK
specification and treats any chamber switch as an error. The one-cell job
`128756` was a successful diagnostic and is superseded by the complete UK rerun.
Future
production should freeze the chamber chosen under the primary `h=50` population
before applying alternative thresholds in every corpus.

The UK check also makes the filtered-sequence estimand concrete. The baseline
window advances over retained non-chair utterances, not over every raw floor
turn: only 93,216 of 435,319 Commons utterances meet the 50-token threshold before
chair removal. `code/selection_audit.py` records threshold retention by chamber
and unique speech-ID alignment for all focal corpora with input and output
hashes. This is not an implementation
error, but it means `w=36` cannot be described as 36 consecutive raw
interventions or a common amount of elapsed parliamentary time.

## Interpretive rule

`Gamma - within-day-null` is called the **within-day order premium**, not a generic innovation payoff. `Gamma - day-block-null` is called the **day-chronology premium**. Neither is a causal effect of democracy, opposition, or institutional quality. Era changes are treated as descriptive contrasts; the independent V-Dem linkage and annual change-point analysis are exploratory construct-validity checks.

## Data additions

- Japan: 214 monthly Kokkai archives, 3,179,360 parsed speeches, 2,928,013 aligned modeled documents, 200,200,166 retained tokens. The exhaustive validator passes all ID/date/order/token checks; see `notes/JAPAN_PROVENANCE.md` and `data/derived/japan/preprocess_validation.json`. Japan has no topic-model result in this paper.
- V-Dem: official v16 package at Git commit `f4dd26922e658442524dfd954bf14f7ebe622d5d`; source RData SHA-256 `39b412d39a061c18f20c98e4ad4d6355b05a0441df31be4ee9aec420dc3d95ea`; DOI `10.23696/vdemds26`.
- Metadata coverage: `data/derived/metadata/party_metadata_audit.json` inventories party/status/speaker coverage. It is a coverage audit, not country-specific semantic validation.
