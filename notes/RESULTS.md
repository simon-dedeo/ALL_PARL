# ALL_PARL — Results (v3, 2026-08-01, post-review)

> **Superseded by the corrected audit.** This file preserves the earlier post-review
> narrative for provenance, but its reported era values and inference should not be
> cited as current results. The chair-matched permutation analysis and research plan
> are in [the final audit report](../output/pdf/ALL_PARL_research_plan_results.pdf),
> with pilot outputs in `results/robust/`.

**This supersedes all earlier versions and every `notes/findings_*.md`.** It is
rewritten after an external code review (see `notes/REVIEW_RESPONSE.md`) that
identified six real defects, all confirmed. Two previously headline findings are
retracted here; one previously retracted finding is reinstated; the framing has
changed substantially.

## Specification (all numbers below)
- Harmonized sequences: speeches with **≥50 in-vocab tokens** (composition control).
- Fixed-count windows **w = 36 speeches**, KL in bits, chamber-grouped (windows never
  cross chambers), largest chamber only.
- **Chairpersons excluded** — this was a defect in v1/v2, where the prose claimed
  exclusion but era Γ included chairs. Excluding them changes Γ *levels* a lot
  (Greek post-junta 0.339 → 0.571) though it usually preserves ordering.
- K=100 density-weighted temporal LDA, seed 42. Era ordering verified stable at
  K=50/200 and a second seed (ρ = +0.94 Greece, +1.00 Croatia).
- **Permutation null**: speech order shuffled within sitting-day × chamber,
  preserving topic mixtures, lengths and day composition; NTR recomputed; 60 draws.
- **Uncertainty**: moving-block bootstrap over 720-speech contiguous blocks with
  **NTR recomputed on every replicate** (the v2 bootstrap held NTR fixed, which is
  invalid for a sequence statistic). All pairwise era contrasts reported.
  p-floor is 1/150 ≈ 0.007.

## The central methodological result: most of Γ is mechanical
Because R = N − T, Γ = 1 − β(T|N), so Γ can be non-zero from covariance structure
alone. The order-shuffled null reproduces **40–80% of observed Γ in every corpus**.
Observed still exceeds null in 60/60 permutations everywhere (p ≈ 0.016, the
resolution floor), so there *is* a real order-dependent component — but raw Γ is not
a clean measure of "innovation payoff", and **the null component itself varies across
eras**, which means era trends in raw Γ can be entirely mechanical.

The decisive diagnostic is therefore **Γ_excess = Γ_observed − Γ_null**. A finding is
credible only if raw non-chair Γ *and* Γ_excess move together.

## Findings that survive every correction
| corpus | contrast | Γ non-chair | p | Γ_excess | verdict |
|---|---|---|---|---|---|
| **Israel** 1992–2023 | Oslo → judicial-reform 2023 | 0.463 → 0.261 | 0.007 | **0.272 → 0.140** | strongest result; both halve |
| **Hong Kong** 1985–2025 | colonial → **post-NSL** | 0.500 → **0.625** | 0.007 | **0.272 → 0.377** | NSL era highest on *both* measures |
| **South Africa** 2000–2026 | Zuma → Ramaphosa | 0.257 → 0.353 | 0.007 | 0.083 → 0.097 | rise, no change of governing party |
| **Poland** 2015–2022 | PiS I → PiS II | 0.568 → **0.645** | 0.007 | 0.339 → 0.379 | *rise* under backsliding |
| **Greece** 1989–2020 | post-junta → SYRIZA | 0.571 → 0.325 | 0.007 | 0.072 → 0.035 | 12/15 pairwise significant |
| **Croatia** 2003–2022 | HDZ → HDZ-Plenković | 0.524 → 0.401 | 0.007 | 0.211 → 0.189 | raw strong, excess weak |

## RETRACTED at this revision
- **Turkey (both corpora).** ParlaMint-TR: with chairs excluded and a sequence-aware
  bootstrap the decline vanishes (0.386 → 0.367 → 0.372, pairwise p = 0.28–0.92).
  TBMM 1950–2023: raw Γ halves (0.325 → 0.163) but **Γ_excess *rises*** (0.065 →
  0.086) while the null component collapses (0.260 → 0.077) — the entire 73-year
  "decline" is mechanical, almost certainly corpus/vocabulary drift plus the
  documented source-pipeline discontinuity in the final era. **Turkey provides no
  evidence of discourse closure.** This was previously a headline result at p=0.003.
- **Ukraine's wartime spike, reinstated then re-explained.** Excluding chairs (42.7%
  of that corpus) makes the war era significantly higher in raw terms (war − Kuchma
  = +0.144, p = 0.027; war − Yanukovych = +0.162, p = 0.007). But Γ_excess is flat
  (0.141 → 0.131) while the null rises (0.167 → 0.205). Mechanical.
- **UK Brexit dip**: raw shows a significant dip and recovery (0.737 → 0.632 → 0.682,
  p = 0.007 for the dip), but Γ_excess declines monotonically (0.349 → 0.330 → 0.327)
  and does not recover. The two disagree; treat as unresolved.

## Nulls (unchanged, now with correct specification)
Hungary (Fidesz 3rd→5th term, all pairwise p ≥ 0.49) and Serbia (all post-2001 eras,
p ≥ 0.27) show no change. Stated correctly: **we find no evidence of a Γ decline in
these observed periods** — not "no effect". Hungary's final era rests on 76 sitting
days and Serbia's Milošević slice on 29, so power is low.

## What this now supports
1. **Γ > 0 everywhere, in every corpus and era measured** (44 corpora, 1867–2026,
   five continents), and everywhere above its order-shuffled null. A positive
   novelty–resonance association is a robust feature of parliamentary discourse —
   consistent with Barron et al. for 1789–91 France. This is the one strong universal.
2. **Γ is not a measure of democratic health.** Hong Kong's post-NSL patriots-only
   legislature is the highest-scoring era in its corpus on both raw and excess
   measures; Poland's Γ *rises* under PiS. A chamber without opposition can be highly
   efficient at making novel patterns persist, because agenda items are elaborated
   without adversarial churn.
3. **Where Γ does move credibly, it is not tracking regime type.** Israel and Greece
   decline; South Africa and Poland rise; Hungary, Serbia and Turkey are flat. The
   "party-system vitality" story offered in v2 is a *post-hoc label on a small
   selected sample* and is not established — it needs effective-number-of-parties,
   majority size, fragmentation and turnover measures before it can be claimed.

## Headline framing (adopted from the review)
> Parliamentary discourse often shows a positive novelty–resonance association, but
> its magnitude is highly sensitive to corpus composition, temporal scale, role
> composition, and topic-model specification. Within-country changes are suggestive,
> not yet causal evidence about democratic backsliding or party-system vitality.

## Known limitations (unresolved)
- **41 of 42 LDA runs did not meet the 1e-6 convergence threshold** within 1000
  iterations (`results/lda_convergence.tsv`). K/seed robustness is the only evidence
  this does not matter.
- Cross-country Γ *levels* remain confounded by language morphology and vocabulary
  coverage; no lemmatization. Only within-country comparisons are used.
- Min-length threshold fixed at 50 tokens; sensitivity at 20/100/200 not run.
- No speaker-level clustering; group means let prolific speakers dominate.
- `Party_status` semantics are not validated per country. **South Africa has no party
  metadata at all** and UK coverage is incomplete — the government/opposition
  comparisons in v2 §4 are withdrawn pending validation.
- Era boundaries are hand-chosen descriptive periodizations, not change points.
- Time-scale non-comparability is only partly addressed: 36 speeches spans very
  different calendar durations across corpora and eras.
- Validation against Barron et al. matches speaker z-scores but patches 40 NaN rows
  to uniform and approximates the presidential-speech exclusion.
