> **SUPERSEDED IN PART — see notes/findings_HARMONIZED.md.** Claims here use
> unharmonized sequences and are confounded by short-utterance composition and
> speech density. The Serbian Γ collapse and the "Greece was stable" claim are
> retracted; Turkey, Ukraine (Zelensky dip / war spike) and the group asymmetries survive.

# Serbia (ParlaMint-RS 1997–2022) — first N/T/R results (2026-07-31)

Pipeline: K=100 temporal LDA (density-weighted; 1997 docs weighted 21.9× vs 1.7× 2022),
w=36, KL in bits, within-year z-scores, chairs excluded from group stats.
268,181 speeches scored. Global Γ (R~N slope) = 0.218 (FRev: ~0.17–0.21). corr(N,T)=0.77.

## Headline: the government/opposition novelty flip
Within-year z, by era (chairs excluded):
- Democratization (2001–12): Coalition zN=+0.04, zR=+0.02; Opposition zN=−0.08, zR=−0.04.
  **Government innovates and resonates** — reformist coalitions (DOS, DS-led) drove the
  agenda (EU harmonization era); opposition (incl. SRS) trailed.
- SNS consolidation (2013–19): **FLIP** — Coalition zN=−0.04; Opposition zN=+0.16, zR=+0.02.
  As power concentrates, government speech becomes ritualized; the opposition becomes the
  chamber's source of novelty.
- Boycott parliament (2020–22): Coalition zN=−0.02, Opposition (7 MPs) zN=+0.03; the "-"
  category (ministers/guests) carries resonance (+0.20).
→ Neither "opposition always innovates" nor "left innovates" — the *reformist vs
ritualized-power* axis, i.e., position relative to concentrated power, decides.

## Far-right signature: repetitive AND transient
SRS zN=−0.04 zR=−0.05; SNS zN=−0.03 zR=−0.05 (largest parties, lowest resonance).
Unlike the French Revolution right (low novelty, POSITIVE resonance = successful
preservation), the Serbian nationalist right repeats patterns that *don't* persist —
their bulk speech is echo, not anchor. Bottom-10 resonance speakers: 9 of 10 are
SRS/SNS backbenchers.

## Leader/follower asymmetry within parties
Šešelj (SRS leader): zR=+0.17 (n=1569) while SRS rank-and-file fill the bottom of the
resonance table. Leaders innovate/resonate; followers echo transiently. Cf. FRev
"institutional amplification". Top resonance overall: Čedomir Jovanović (LDP, Đinđić
protégé) zR=+0.45 — Robespierre-scale (+0.18). Also high: Zukorlić (Bosniak SPP,
+0.43), Brnabić (PM, +0.13), Mali (+0.17).

## Γ (payoff to novelty) declines as power concentrates
Milosevic 0.243 → Democratization 0.241 → SNS 0.213 → Boycott 0.208.
Monotone decline, modest size — H1c direction confirmed, needs controls.

## Gender
Women zN=+0.07 vs men +0.03 (both eras pooled) — consistent with agenda-expansion
(Salamon 2023).

## Caveats / TODO
- meanN by year is density-confounded (sparse Milosevic years ⇒ w=36 spans weeks).
  Within-year z-scores immune; cross-era meanN comparisons are NOT — need day-window
  or density-matched robustness pass.
- "-" party status (ministers/guests) systematically high zN — split out Speaker_minister.
- Clustered SEs (speaker, day) for formal inference.
- 2020–22 boycott: opposition n=2,214 only; interpret cautiously.