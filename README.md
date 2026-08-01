# ALL_PARL — Novelty, Transience, and Resonance in Modern Parliaments

Extension of Barron, Huang, Spang & DeDeo (PNAS 2018, doi:10.1073/pnas.1717729115) from the
French Revolution's National Constituent Assembly to modern parliamentary corpora.

## Infrastructure
- **Local** (this dir): code, notes, per-parliament metadata, derived results, figures.
- **akdeniz.lan.cmu.edu** (32 cores, 124GB RAM): raw corpora, LDA runs, heavy compute.
  Workspace: `~/ALL_PARL/{corpora,code,results,logs}`, Python venv at `~/ALL_PARL/venv`.
- **ORCHARD cluster** (via gcloud at ~/Downloads/google-cloud-sdk/bin/gcloud): overflow storage/compute.

## Data
Primary: **ParlaMint 5.0** (CLARIN.SI, handle 11356/2004, CC BY 4.0) — 29 countries/regions,
1.2B words, 8.07M utterances, with per-speech date, speaker, party, role, gender metadata.
Most corpora 2015–2022; several reach further back (Serbia to 1997 — Milosevic era).
Each parliament gets a folder under `corpora/` (metadata + derived data local; raw on akdeniz).

Secondary candidates (see notes/data_sources.md when written): ParlSpeech V2 (9 parliaments,
decades-long spans), UK Hansard/ParlParse, Bundestag open data / GermaParl (1949–),
Canadian lipad.ca (1901–), Swedish Riksdag API, US Congressional Record (1873–).

## Method (from the PNAS paper)
- LDA topic model, K=100, top ~10k vocab after stopword removal.
  For uneven temporal sampling use `temporal-lda` (github.com/simon-dedeo/temporal-lda):
  collapsed Gibbs with inverse-temporal-density weighting of topic-word counts.
- Per speech j with topic mixture θ_j (speeches in strict time order):
  - Novelty  N_w(j) = (1/w) Σ_{d=1..w} KL(θ_j ‖ θ_{j−d})
  - Transience T_w(j) = (1/w) Σ_{d=1..w} KL(θ_j ‖ θ_{j+d})
  - Resonance R_w(j) = N_w(j) − T_w(j)
- Window scan w = 1…1000 (paper features w=36 ≈ half a day of debate).
- Key paper results to test for generality: resonance–novelty slope Γ > 0; left innovates /
  right preserves; institutions (committees) change who makes ideas stick; change-point
  detection on discourse structure.

## Repos on akdeniz (~/ALL_PARL/code/)
- `temporal-lda/` — C Gibbs sampler (built: `temporal_lda_omp`).
- `FRevNCA_CuratedData/` — original paper data (44,953 NCA speeches, topics, mixtures) —
  ground truth for validating our reimplementation of N/T/R.
