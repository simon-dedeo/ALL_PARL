# ALL_PARL — Data Provenance

All raw data were retrieved beginning 2026-07-31 (UTC-4) onto
akdeniz.lan.cmu.edu unless noted. The source trees are
`/mnt/constantinople/simon/ALL_PARL/{corpora,results}` (symlinked from
`~/ALL_PARL/`), with download and processing logs in `~/ALL_PARL/logs/`.
A resumable transfer to the local Mac exists under `corpora/` and `results/`,
but was paused before byte-complete certification; akdeniz remains the
authoritative bulk store. The payloads are excluded from Git. Analytical input
hashes are frozen in the per-result JSON manifests. Retrieval scripts:
code/download_*.sh, code/harvest_*.py (this repo). Processing: code/parse_*.py,
code/preprocess.py (vocab 10k, max-df 0.4, stopwords-iso lists, min 5 tokens),
code/temporal-lda @ github.com/simon-dedeo/temporal-lda (K=100, iters=1000, seed=42,
sigma=1.0yr, Minka opt every 25), code/ntr.py (KL bits, chamber-grouped),
code/ntr_days.py (calendar windows).

## Primary corpus collections

### ParlaMint 5.0 (corpora/parlamint50/)
- Source: CLARIN.SI, http://hdl.handle.net/11356/2004 (released 2025-07-08)
- Cite: Erjavec et al., "ParlaMint II: advancing comparable parliamentary corpora
  across Europe", Lang Resources & Evaluation 59 (2025); + ParlaMint I LRE 57 (2023)
- License: CC BY 4.0. 29 corpora, plain-text + TSV metadata distribution.
- Script: code/download_parlamint.sh (wget, resumed after 2026-07-31 network outage;
  all archives gzip-verified). Parsed by code/parse_parlamint.py (join -meta-en.tsv).

### Secondary corpora (corpora/secondary/)
| dir | source | span | license | citation |
|---|---|---|---|---|
| turkey_tbmm | Zenodo 10.5281/zenodo.21529855 (v2) | TBMM 1950–2023, 2.42M turns | CC BY 4.0 | Demirtas (2026), U. Copenhagen |
| turkey_tbmmwatch | Zenodo 10.5281/zenodo.21505402 | 2023–2026 term 28 | CC BY 4.0 | Yardaş, TBMM Watch |
| turkey_tlr | Dataverse doi:10.7910/DVN/KPTFP3 file 13731228 (term 27 only) | 2018–2023 | CC BY 4.0 | Hussain & Muğurtay (2026) |
| israel_knesset | HF guymorlan/IsraParlTweet v1.1 | Knesset 1992–2023, 4.5M utt. | CC BY 4.0 | Mor-Lan et al., LREC-COLING 2024 |
| hongkong_legco | HF Swithord/hong-kong-legco-hansard | LegCo 1985–2025, 813k | LegCo copyright (research use) | — |
| greek | Zenodo 10.5281/zenodo.4311577 | Vouli 1989–2020, 1.28M | **CC BY-NC 4.0** | Dritsa et al. (2022) |
| parlspeech | Dataverse doi:10.7910/DVN/L4OAKN | 9 chambers 1987–2019, 6.3M | CC0 1.0 | Rauh & Schwalbach (2020) |
| us_congress | stacks.stanford.edu druid:md374tz9962 (hein-bound + hein-daily) | 1873–2017 | ODC-By 1.0 + DUA | Gentzkow, Shapiro & Taddy (2018) |
| sweden_swerik | github swerik-project/riksdagen-records v1.6.0 (records_speeches.ndjson.gz) | 1867–2025 | CC BY 4.0 (per corpus paper) | SWERIK project |
| germaparl | Zenodo 10.5281/zenodo.10416536 (XML) | Bundestag 1949–2021 | CC BY-SA 4.0 | Blätte et al. / PolMine |
| australia_hor | Zenodo 10.5281/zenodo.17351233 | HoR 1998–2025 parquet | CC BY 4.0 | Katz & Alexander |
| russia_duma | Zenodo 10.5281/zenodo.14012169 | Duma 1994–2023 (+Kremlin etc.) | ODC-BY 1.0 | Comai |
| serbia_srbcorp | Zenodo 10.5281/zenodo.6521795 | Skupština 1997–2020 RDS | CC BY 4.0 | Mochtak, Glaurdić & Lesschaeve |
| canada_openparl | openparliament.ca/data-download/ | HoC 1994– (SQL dump) | unstated (unofficial; Hansard = Crown) | Beelen et al. context |
| ukraine_rada_trees | HF uacorpus/Rada_Trees | Rada 1990–2024, 88M tok | CC BY 4.0 | Lukashevskyi et al. 2025 |
| kosovo | HF Kushtrim/Kosovo-Parliament-Transcriptions | Kuvendi | see HF card | — |
| un_0TJX8Y | Dataverse doi:10.7910/DVN/0TJX8Y v14 | UN General Debate 1946–2025 | CC0 | Baturo/Dasandi/Mikhaylov |
| un_KGVSYH | Dataverse doi:10.7910/DVN/KGVSYH v6 | UNSC debates 1992–2023 | CC0 | Schönfeld et al. |

### Harvested from official APIs (corpora/JP/raw, corpora/ZA/raw)
- JP: Kokkai Kaigiroku API (kokkai.ndl.go.jp/api/speech), National Diet Library,
  1947-05--1965-03, JSON, 214 monthly shards; harvester
  `code/harvest_kokkai.py`, 2s/request politeness; NDL terms: free reuse with
  citation. The held-out build contains 3,179,360 parsed speeches and 2,928,013
  aligned modeled documents, but no accepted topic model or NTR output. See
  `notes/JAPAN_PROVENANCE.md` and `data/derived/japan/preprocess_validation.json`.
- ZA: PMG API (api.pmg.org.za/hansard/), Parliamentary Monitoring Group, CC BY 3.0 ZA,
  2,537 plenary records (~2000s–2026-06); code/harvest_pmg_za.py, completed 2026-07-31.

## Derived data (results/)
- results/<CODE>/lda/{beta,theta,weights,alpha}.txt — temporal_lda_omp output; exact
  command lines + convergence traces in logs/lda_<CODE>.log.
- results/<CODE>/ntr.tsv.gz — code/ntr.py, windows 1,5,36,100,500,1000 speeches,
  chamber-grouped (corpora/<CODE>/speech_groups.txt).
- results/<CODE>/ntr_days.tsv.gz — code/ntr_days.py, D=3,14,60 calendar days.
- results/<CODE>/analysis/ — code/analyze.py (within-year z, chairs excluded from
  group tables, largest house only for multi-chamber).
- Method validation: reproduced Barron et al. speaker z-scores from
  FRevNCA_CuratedData (see notes/; Robespierre z(R)=+0.18).

## Standard-format corpora (corpora/<CODE>/speeches.tsv.gz)
Uniform schema (ParlaMint column names); non-ParlaMint corpora mapped by
code/parse_secondary.py — see header comments per corpus for field mappings.
Codes: ParlaMint = ISO country; TR50=Demirtas TBMM; IL=IsraParlTweet; HK=LegCo;
GRDEEP=Dritsa Greek; PSxx=ParlSpeech chamber; JP=Kokkai; ZA=PMG.
