# HARMONIZED RESULTS — supersedes earlier era claims (2026-07-31)

**Read this before findings_RS.md, findings_UA.md, findings_cross7.md,
findings_daywindow.md, findings_TR_GR.md — several claims in those files DO NOT
SURVIVE proper controls and are retracted below.**

## The two confounds
1. **Composition.** Corpora differ wildly in how many short procedural utterances they
   contain (4.9% of speeches <20 tokens in ParlSpeech-Sweden vs ~49% in the Greek and
   Turkish corpora). Γ correlates −0.70 with that fraction across countries. Within a
   country, this share also drifts over time, so era comparisons are contaminated too.
2. **Density.** w=36-speech windows span very different amounts of calendar time in
   sparse vs dense years; D=14-day windows fix that but introduce the opposite problem
   (the number of speeches in the window varies by an order of magnitude across eras).
   **Both window types are density-confounded, in opposite directions.**

**Fix used here:** fixed-count windows (w=36) computed on sequences restricted to
speeches with ≥50 in-vocab tokens ("harmonized"), reusing existing topic models.
Γ is also near-algebraically 1 − β(T|N) (corr with corr(N,T) across countries = −0.998),
so it should be described as *the decoupling of novelty from transience*, not as an
independent "innovation payoff."

## RETRACTED
- **Serbia's "order-of-magnitude collapse in Γ".** Harmonized: Milošević 0.401
  (n=1,132, small), democratization 0.256, SNS consolidation 0.260, boycott 0.261 —
  **flat after 2001.** The dramatic day-window decline (0.33→0.13→0.07→0.04) was a
  density artifact; the mild w=36 decline (0.243→0.208) was composition drift.
  There is no robust evidence that Serbian discourse "ossified" on this measure.
- **"Greece was stable through the debt crisis."** The opposite: harmonized Greece
  declines steadily (below).
- **Cross-country Γ league table** (UK/Sweden "reward innovation most"): provisional
  at best; still uncontrolled for language morphology and vocabulary coverage.

## SURVIVES harmonization
| corpus | era sequence (Γ, w=36, ≥50 tokens) | reading |
|---|---|---|
| **GRDEEP** 1989–2020 | post-junta 0.339 → PASOK 0.296 → pre-crisis 0.249 → bailout 0.215 → SYRIZA 0.210 → COVID 0.263 | **38% monotone decline** across three decades — the clearest long-run erosion in the set. Tracks the exhaustion of the post-1974 party system, not any single crisis |
| **TR** 2011–2022 | AKP predominance 0.327 → coup/crisis 0.299 → presidential system 0.269 | monotone decline through consolidation |
| **UA** 2002–2023 | Kuchma 0.308, Orange 0.325, Yanukovych 0.315, post-Maidan 0.320 → **Zelensky 0.271** → **war 0.336** | the supermajority dip and the wartime peak both survive |
| **HR** 2003–2022 | HDZ 0.445 → SDP 0.355 → HDZ-Plenković 0.353 | decline, then plateau |
| **ZA** 2000–2026 | Mbeki 0.239, Zuma 0.243 → **Ramaphosa 0.349** | large *increase* after the Zuma state-capture years ended |
| **GB** 2015–2022 | Cameron 0.728 → **Brexit wars 0.628** → Johnson/COVID 0.680 | the Brexit parliament was the *least* generative period |

## The finding that kills the simple story
**Hungary 0.299 → 0.305 → 0.314 and Poland 0.485 → 0.511.** The two paradigm cases of
democratic backsliding show *no* decline in Γ — slight increases. Together with flat
Serbia, this refutes the hypothesis I started with (H1c: "Γ collapses as power
concentrates"). Autocratization does **not** have a generic novelty-suppression
signature in floor debate.

What distinguishes the decliners (Greece, Turkey, Croatia) from the non-decliners
(Hungary, Poland, Serbia)? Candidate: *Γ falls where a party system is being hollowed
out or exhausted (Greece's PASOK/ND collapse, Turkey's opposition marginalization,
Croatia's HDZ dominance), but not where an energetic new hegemon is actively
restructuring the agenda (Fidesz, PiS) — those regimes generate plenty of novel,
resonant speech; it is simply all theirs.* Testable: combine Γ with the
government/opposition novelty split (PL opp−gov = −0.35, the most lopsided in the set;
HU ≈ 0) rather than reading Γ alone. **Concentration of power changes WHO innovates
before, or instead of, changing WHETHER innovation resonates.**

## Group asymmetries (harmonized, within-year z)
- Government out-innovates opposition in GB (+0.21), PL (+0.35), TR (+0.15), UA (+0.14);
  opposition leads in HR (+0.14) and GR (+0.17); HU ≈ 0.
- Gender: women more novel in GB (+0.05), TR (+0.05), UA (+0.03); less in HU (−0.20),
  GR (−0.21), PL (−0.08), RS (−0.06). The CEE/Greek negative bloc persists.

## Still to do
- Harmonized day-window Γ with *speech-count-matched* windows (control both confounds).
- TR50 (1950–2023), IL, HK harmonized runs — pending.
- Language-morphology control: repeat with lemmatized text for 3–4 inflected corpora.
- Bootstrap/clustered CIs on all era Γ differences (none of the above has error bars yet).
