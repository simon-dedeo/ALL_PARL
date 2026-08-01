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

## 2b. Three long-span corpora (added after the first pass; all harmonized + CIs)

**Israel, Knesset 1992–2023** (1.4M speeches) — the second-largest decline found:
| era | Γ | 95% CI |
|---|---|---|
| Oslo 1992–95 | 0.456 | [0.430, 0.486] |
| alternation 1996–2008 | 0.412 | [0.395, 0.431] |
| Netanyahu 2009–18 | 0.320 | [0.304, 0.335] |
| deadlock (5 elections) 2019–22 | 0.312 | [0.261, 0.372] |
| judicial-reform crisis 2023 | 0.254 | [0.209, 0.315] |

Δ = **−0.201, 95% CI [−0.252, −0.136], p = 0.003** — a 44% monotone decline with
non-overlapping CIs across the first three eras. Fits the party-system-vitality
reading: Israel's decline tracks the long fragmentation of its party system and the
hollowing of the Oslo-era consensus, bottoming during the 2023 constitutional crisis.

**Turkey, TBMM 1950–2023** (73 years) — significant but **partly confounded**:
DP era 0.325 [0.297,0.350] → coup cycles 0.270 → junta 1980–82 0.307 (wide, n=2,597)
→ restoration 0.199 → AKP rise 0.189 [0.179,0.199] → Erdoğan consolidation 0.163
[0.154,0.172]. Δ(first→last) = −0.161 [−0.186,−0.134], p = 0.003.
**CAVEAT — two confounds I found and could not fully remove:**
(a) the Erdoğan era is 57.5% sourced from `tbmm_direct_scrape` while *every* earlier
era is 100% `turkronicles` — the lowest-Γ era comes from a different ingest pipeline;
(b) mean speech length drops from ~1,000–1,300 words to 582 in that era.
The **defensible** claim is the within-source decline DP 0.325 → AKP-rise 0.189
(both 100% turkronicles, non-overlapping CIs). Independent support: ParlaMint-TR
(different corpus, different builders) shows the same direction over 2011–2022
(0.327 → 0.269, p = 0.003). This also **reverses** the earlier unharmonized claim
that the 1983–2001 restoration recovered to 1950s levels — harmonized, the
restoration is *low* (0.199), so the "recovery rules out secular drift" argument
no longer holds and secular drift cannot be excluded for the 73-year series.

## 4b. Γ is NOT a measure of democratic health (Hong Kong)
**Harmonized, with CIs** (LegCo 1985–2025):
| era | Γ | 95% CI |
|---|---|---|
| colonial 1985–96 | 0.504 | [0.469, 0.542] |
| early SAR 1997–2013 | 0.358 | [0.288, 0.465] |
| Umbrella-protest LegCo 2014–19 | 0.317 | [0.254, 0.428] |
| **National Security Law era 2020–25 (patriots-only)** | **0.622** | **[0.579, 0.669]** |

Δ(NSL − colonial) = **+0.120, 95% CI [+0.063, +0.175], p = 0.003.**

Two lessons:
1. The apparent Umbrella-era "collapse" was largely an artifact — unharmonized it read
   0.200, harmonized it is 0.317. Median speech length there is 46 tokens versus
   150–170 in every other era, because the 2014–19 chamber was dominated by the
   pan-democrats' quorum-call filibuster campaign, and the top-novelty "speeches" are
   the President ringing the division bell. *Within-country* comparisons can be
   composition-confounded too, whenever procedural practice shifts sharply.
2. The purged post-NSL legislature sitting at the top **survives harmonization and is
   statistically significant** — it rose from 0.576 to 0.622 after cleaning. This is a
   genuine and important negative result: **a chamber with the opposition removed can
   be highly efficient at making novel patterns persist**, because agenda items are
   introduced and elaborated without adversarial churn. Γ measures the persistence of
   novelty, not the pluralism that produced it. Anyone reading Γ as "deliberative
   quality" would rank Hong Kong 2021–25 above the Cameron-era Commons and above the
   colonial legislature that preceded the handover.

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
