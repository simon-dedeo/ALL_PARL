# Reviewer's guide (start here)

Project: extending Barron, Huang, Spang & DeDeo, *"Individuals, institutions, and
innovation in the debates of the French Revolution"* (PNAS 2018,
doi:10.1073/pnas.1717729115) to modern parliaments. Work done 2026-07-31 in one
session by Claude (Fable 5) under Simon DeDeo's direction.

## 1. What to read, in order
0. **`notes/REVIEW_RESPONSE.md`** — point-by-point response to the external code
   review. All six code claims were verified correct; two headline findings were
   retracted as a result. Read this before anything else.
1. **`notes/RESULTS.md`** (v3) — the *only* authoritative results file. Permutation
   null, chair-corrected, sequence-aware bootstrap, all pairwise contrasts.
   Per-country raw output in `results/cross_country/null/`.
2. `PROVENANCE.md` — every corpus: source DOI/handle, version, license, retrieval
   date, retrieval script, processing parameters.
3. `MANIFEST.md` — machine-generated inventory of what is actually on disk:
   byte sizes + sha256 prefixes of every raw archive, per-corpus speech counts and
   date ranges, and a matrix of which derived outputs exist for which country.
4. `notes/hypotheses.md` — the pre-registered-ish hypothesis list from the literature
   survey (written *before* results), so you can see what was predicted vs found.
5. `notes/data_sources.md`, `notes/data_sources_global.md` — the corpus survey,
   including sources we did NOT use and why (licenses, gaps, dead endpoints).

**Files marked SUPERSEDED** (`notes/findings_RS.md`, `findings_UA.md`,
`findings_cross7.md`, `findings_daywindow.md`, `findings_TR_GR.md`) are kept
deliberately, with retraction headers, so the error trail is auditable. Do not cite
them; do read them to check that the retractions are honest.

## 2. Where the data and compute actually live
| what | where |
|---|---|
| code, notes, small result tables, manifests | this directory (git repo) |
| raw corpora + LDA output + NTR tables | `akdeniz.lan.cmu.edu:/mnt/constantinople/simon/ALL_PARL/{corpora,results}` (symlinked from `~/ALL_PARL/`) |
| logs of every download / LDA run / analysis | `akdeniz.lan.cmu.edu:~/ALL_PARL/logs/` |
| ORCHARD (Slurm) staging + overflow compute | `orchard-login-001:/project/community/sdedeo/ALL_PARL/` |

Nothing was deleted: superseded runs are kept as `results/TR50.v1/` and
`corpora/TR50.v1/` (the first, buggy Turkish build) for comparison.

## 3. The claims most worth attacking
These are where I'd focus a review:

1. **Γ is nearly a deterministic function of corr(N,T)** (r = −0.998 across countries;
   algebraically Γ = 1 − β(T|N)). Is Γ therefore adding anything beyond the
   novelty–transience correlation? I now describe it as "how far novelty decouples
   from transience", but a reviewer may reasonably argue the framing overclaims.
2. **Composition confound and the harmonization fix.** Γ correlates −0.70 with the
   share of very short speeches across corpora (see `code/confound_check.py`). The fix
   is to restrict sequences to ≥50 in-vocab tokens (`code/ntr_harmonized.py`), reusing
   the same topic model. Is 50 the right threshold? I did not test sensitivity to it —
   **this is a known gap.**
3. **Cross-country Γ levels are still confounded** by language morphology and
   vocabulary coverage (no lemmatization). I claim only within-country comparisons are
   defensible; check that I stuck to that.
4. **Era boundaries are hand-chosen** (`notes/era_definitions.md`). The original paper
   used change-point detection; I did not. Results could be sensitive to boundary
   placement.
5. **Single topic model per corpus** (K=100, seed 42). A K∈{50,200} + second-seed
   robustness run **completed and PASSED** (`code/orchard_krobust.sbatch`,
   `code/check_krobust.py`, output `results/cross_country/krobust.txt`): era ordering
   is preserved at K=50/100/200 and across seeds (Spearman ρ = +0.94 Greece,
   +1.00 Croatia). Note absolute Γ *is* K-dependent — see notes/RESULTS.md §5b.
6. **Bootstrap design.** Block bootstrap over sitting days (`code/era_ci.py`). Days are
   resampled with replacement within era. Speeches also cluster by speaker; I did not
   use a two-way cluster.
7. **Hong Kong's post-NSL era has the *highest* Γ in its corpus.** I treat this as a
   real negative result (Γ ≠ democratic health). Check whether the harmonized re-run
   changes it; the unharmonized Umbrella-era figure is a demonstrated artifact
   (median speech 46 tokens vs 150–170 elsewhere, filibuster quorum calls).

## 4. Reproduction path
```bash
# per corpus, on akdeniz (paths assume ~/ALL_PARL)
python3 code/parse_parlamint.py XX          # or parse_secondary.py CODE
python3 code/preprocess.py XX               # vocab 10k, max-df 0.4, stopwords-iso, min 5 tok
code/temporal-lda/temporal_lda_omp --docs corpora/XX/documents.txt \
  --vocab corpora/XX/vocab.txt --metadata corpora/XX/metadata.txt \
  --output results/XX/lda --K 100 --iterations 1000 --seed 42 --sigma 1.0 \
  --optimize-interval 25 --converge 1e-6
python3 code/ntr.py results/XX/lda/theta.txt results/XX/ntr.tsv.gz \
  --ids corpora/XX/speech_ids.txt --groups corpora/XX/speech_groups.txt
python3 code/ntr_harmonized.py XX --minlen 50     # the version used for all claims
python3 code/analyze.py XX --eras "..."
python3 code/era_ci.py --boot 300 XX
```
Orchestration wrappers (`run_pipeline.sh`, `process_all_parlamint.sh`,
`run_harmonized.sh`, `master_loop.sh`, `orchard_*.sh/sbatch`) are all in `code/`.
Exact LDA command lines and convergence traces are preserved in
`akdeniz:~/ALL_PARL/logs/lda_*.log`.

Method validation: `code/validate_frev.py` reproduces the original paper's
speaker-level z-scores from `FRevNCA_CuratedData` (Robespierre z(R) = +0.18 published,
+0.18 reproduced; left/right novelty asymmetry recovered). Run this first — if it
doesn't reproduce, nothing downstream is trustworthy.

## 5. Status / unfinished work
**Done:** all 44 corpora have completed topic models, NTR, and analysis summaries
(see MANIFEST.md); 27 have the harmonized (≥50-token) sequences that all headline
claims rest on; bootstrap CIs computed for 12 corpora.

**Not done — treat conclusions accordingly:**
- Japan (Diet 1947–2026) harvested to ~155 months but not yet parsed into results.
- Lemmatization control for inflected languages (cross-country Γ levels remain
  confounded); min-length sensitivity; change-point detection for era boundaries.
- Harmonized runs for the ~17 corpora that have only unharmonized NTR.
- No figures.
- Speaker-level results (individual resonance rankings) have no CIs and use
  unharmonized data.
- **Turkey's 73-year series has a documented source-pipeline discontinuity** in its
  final era (see notes/RESULTS.md §2b) — the single largest known threat to any
  headline number.

## 6. Environment
See `ENVIRONMENT.md`. Python 3.12 venv on akdeniz; the topic model is
`github.com/simon-dedeo/temporal-lda` (C, OpenMP), unmodified — a collapsed Gibbs
sampler with inverse-temporal-density weighting, which matters because sampling rates
vary by orders of magnitude across decades in the long corpora.
