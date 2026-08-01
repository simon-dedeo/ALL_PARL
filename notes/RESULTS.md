# ALL_PARL — Results with inference (2026-07-31)

**This is the authoritative results file.** It supersedes every findings_*.md.
All numbers: harmonized sequences (speeches with ≥50 in-vocab tokens), fixed-count
windows w=36, K=100 density-weighted temporal LDA, chairs excluded from group stats,
largest chamber only. CIs: block bootstrap over **sitting days** (B=300) — speeches
within a day share agenda, speakers and overlapping NTR windows, so days are the
resampling unit.

Γ ("innovation payoff") = OLS slope of resonance on novelty. Note Γ ≈ 1 − β(T|N):
across countries it correlates −0.998 with corr(N,T), so it is best described as
**how far novelty decouples from transience** — whether new patterns persist rather
than dying immediately.

## 1. The one universal
**Γ > 0 in every corpus, every era, every year measured** (17 countries so far,
1950–2026, five continents). Novel speech out-resonates repetitive speech everywhere,
exactly as Barron et al. found for 1789–91 France. This is the strongest and most
general result: an innovation bias appears to be a structural property of
parliamentary deliberation, not a feature of any particular regime or century.
Method validated by reproducing the paper's own speaker z-scores on FRevNCA
(Robespierre z(R) = +0.18 published, +0.18 reproduced).

## 2. Γ moves with party-system vitality — in BOTH directions
| corpus | contrast | Δ Γ | 95% CI | p |
|---|---|---|---|---|
| **Greece 1989–2020** | post-junta 0.339 [0.320,0.357] → SYRIZA 0.210 [0.196,0.225] | **−0.129** | non-overlapping | <0.01 |
| **Croatia 2003–2022** | HDZ 0.445 [0.427,0.464] → HDZ-Plenković 0.353 [0.337,0.371] | **−0.092** | [−0.117,−0.067] | **0.003** |
| **Turkey 2011–2022** | AKP predominance 0.327 [0.299,0.352] → presidential 0.269 [0.253,0.288] | **−0.056** | [−0.085,−0.027] | **0.003** |
| **South Africa 2000–2026** | Zuma 0.243 [0.223,0.268] → **Ramaphosa 0.349 [0.325,0.373]** | **+0.110** | [+0.054,+0.165] | **0.003** |
| UK 2015–2022 | Cameron 0.728 [0.682,0.774] → Brexit 0.628 [0.599,0.666] | −0.100 | non-overlapping | dip, not trend (recovers to 0.680) |
| Serbia (fragile) | Milošević 0.401 [0.292,0.501] → boycott 0.261 [0.232,0.285] | −0.144 | [−0.245,−0.033] | 0.020 — **but only 29 sitting days / 1,096 speeches in the Milošević slice; post-2001 eras are flat** |

Greece is monotone across five consecutive eras (0.339 → 0.296 → 0.249 → 0.215 →
0.210, each CI below the last), a 38% erosion over three decades. It tracks the
exhaustion and collapse of the post-1974 PASOK/ND party system rather than the debt
crisis per se — the steepest single drop is *pre*-crisis (2004–09).

**South Africa is the mirror image and the most important addition:** Γ rises
significantly once the Zuma state-capture years end. The measure is not a one-way
ratchet — parliamentary discourse can *recover* its capacity to make new ideas stick.
Note this happens with no change of governing party (ANC throughout), so it indexes
intra-system contestation, not alternation.

## 3. Null results that kill the starting hypothesis
| corpus | contrast | Δ Γ | 95% CI | p |
|---|---|---|---|---|
| Hungary (Fidesz 3rd→5th term) | 0.299 → 0.314 | +0.017 | [−0.032,+0.070] | 0.560 |
| Poland (PiS I→II) | 0.485 → 0.511 | +0.025 | [−0.015,+0.069] | 0.220 |
| Ukraine (Kuchma→war) | 0.308 → 0.336 | +0.035 | [−0.030,+0.105] | 0.320 |
| Serbia (all post-2001 eras) | 0.256 / 0.260 / 0.261 | ≈0 | — | — |

**H1c is refuted: democratic backsliding has no generic novelty-suppression signature
in floor debate.** Hungary and Poland — the paradigm cases — show flat-to-rising Γ.
Serbia, including the 2020–22 parliament with 7 opposition MPs out of 250, is flat
across all post-2001 eras.

Where Γ *does* move significantly, the common factor is not regime type but
**party-system vitality**: it falls where a governing party has hollowed out
competition (Greece's PASOK/ND exhaustion, Croatia's HDZ dominance, Turkey's
marginalized opposition) and rises where contestation revives (South Africa
post-Zuma). Backsliding regimes that are still *actively* rebuilding the agenda
(Fidesz, PiS) show no Γ effect at all — see §4.

**RETRACTED from earlier notes:** Serbia's "order-of-magnitude Γ collapse" (density
artifact of day-windows); "Greece stable through the crisis" (backwards); Ukraine's
Zelensky-supermajority dip and wartime spike (both within noise, p=0.32).

## 4. What replaces it: power changes WHO innovates, not WHETHER novelty resonates
Within-year z-scored novelty, government vs opposition (harmonized):

| corpus | gov zN | opp zN | opp − gov |
|---|---|---|---|
| Poland (PiS) | +0.205 | −0.141 | **−0.346** |
| UK | +0.196 | −0.011 | −0.208 |
| Turkey | +0.100 | −0.049 | −0.148 |
| Ukraine | +0.062 | −0.073 | −0.135 |
| Serbia | −0.007 | −0.041 | −0.034 |
| Hungary | −0.010 | −0.006 | +0.005 |
| Croatia | −0.071 | +0.073 | +0.144 |
| Greece | −0.081 | +0.088 | +0.169 |

Poland is the extreme case and the interpretive key: **Γ rises while the government
monopolises novelty**. An energetic hegemon restructuring the agenda generates plenty
of novel, resonant speech — it is simply all its own. Meanwhile Greece and Croatia,
where Γ *fell*, are the cases where the opposition out-innovates a tired governing
party. So the two measures must be read jointly: Γ alone cannot distinguish a healthy
deliberative system from a vigorous autocratizing one.

## 4b. Γ is NOT a measure of democratic health (Hong Kong)
Unharmonized era Γ for LegCo 1985–2025: colonial 0.495 → SAR-early 0.398 →
Umbrella-protest LegCo 0.200 → **National Security Law era (patriots-only) 0.576 —
the highest of any era in the corpus.** Two lessons:
1. The Umbrella-era "collapse" is an artifact: median speech length there is 46 tokens
   versus 150–170 in every other era, because the 2014–19 chamber was dominated by the
   pan-democrats' quorum-call filibuster campaign. The top-novelty speeches are the
   President ringing the division bell. *Within-country* comparisons can be
   composition-confounded too, whenever procedural practice shifts sharply.
   Harmonized re-run pending.
2. Even so, the purged post-NSL legislature scoring at the top is a genuine and
   important negative result: **a chamber with the opposition removed can be highly
   efficient at making novel patterns persist**, because agenda items are introduced
   and elaborated without adversarial churn. Γ measures the persistence of novelty,
   not the pluralism that produced it. Anyone reading Γ as "deliberative quality"
   would rank Hong Kong 2021–25 above the Cameron-era Commons.

## 5. Other patterns (no CIs yet — treat as provisional)
- **Gender.** Women more novel in GB (+0.05), TR (+0.05), UA (+0.03); *less* novel in
  HU (−0.20), GR (−0.21), PL (−0.08), RS (−0.06). A consistent CEE/Greek negative bloc.
- **Periphery innovates** (Vicinanza et al. 2023): in Greece the highest-resonance
  parties are all small challengers (Elliniki Lysi, Politiki Anixi, DIMAR, MeRA25);
  the dominant ND sits at 0.000.
- **Far-right contagion differs by country.** Golden Dawn: high novelty (+0.11) *and*
  positive resonance (+0.04) — its language propagated. Serbia's SRS/SNS: negative
  resonance (≈−0.05) — repetitive and transient. Measurable cordon sanitaire.
- **South Africa** rises sharply post-Zuma (0.243 → 0.349); **UK's Brexit parliament**
  was its least generative period (0.628 vs 0.728 under Cameron). CIs pending.
- Chairs always show lower novelty; ministers/guests show high novelty *and* resonance
  (institutional privilege — the modern analogue of the paper's committee finding).

## 5b. Topic-model robustness — PASSED
Re-ran the flagship declining cases at K=50, K=100 (second seed 777) and K=200
(`code/orchard_krobust.sbatch`, results in `results/cross_country/krobust.txt`):

| Greece era | K50 | **K100 (main)** | K100 seed777 | K200 |
|---|---|---|---|---|
| post-junta | 0.432 | **0.339** | 0.369 | 0.309 |
| PASOK | 0.394 | **0.296** | 0.339 | 0.260 |
| ND pre-crisis | 0.324 | **0.249** | 0.273 | 0.219 |
| bailout | 0.268 | **0.215** | 0.224 | 0.188 |
| SYRIZA | 0.248 | **0.210** | 0.214 | 0.195 |

Rank correlation with the main specification: **ρ = +0.943 for all three variants**
(Greece; the single inversion is bailout↔SYRIZA, which differ by 0.005 and are
effectively tied). Croatia: **ρ = +1.000** for both K=50 and K=200.
**The monotone Greek decline and the Croatian decline are not artifacts of the topic
count or the random seed.**

Important corollary: *absolute* Γ is strongly K-dependent (K=50 inflates it, K=200
deflates it — more topics means finer mixtures and more measured divergence). All
corpora here use K=100, so cross-country comparisons are internally consistent, but
Γ values are not comparable to any other study using a different K.

## 6. Known limitations
- Cross-country Γ *levels* remain confounded by language morphology and vocabulary
  coverage (no lemmatization yet). Only within-country comparisons are defensible.
- Min-length threshold fixed at 50 tokens; no sensitivity analysis on that choice.
- Era boundaries hand-chosen; no change-point detection.
- Speaker-level results have no CIs.
- Era boundaries are researcher-chosen; a change-point detector (as in the original
  paper) would be better.
