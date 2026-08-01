# Hypotheses for N/T/R analysis of modern parliaments
(from literature agents, 2026-07-31; full citations in notes/literature_*.md)

**Headline: no published study applies the Barron et al. novelty/transience/resonance (NTR)
framework to ParlaMint or ANY modern parliament.** Nearest neighbors: Vicinanza et al. 2023
(PNAS Nexus, BERT "prescience" — peripheral actors produce prescient ideas), Ros & Wevers 2025
(Dutch parliament, LDA topic networks, explicitly not NTR), NTR on Brazilian econ abstracts,
darknet forums, diaspora media, Nordic news. Two claimable gaps: (1) NTR on modern
parliaments; (2) text-as-data test of EU-accession harmonization suppressing novelty.

## Tier 1 — Serbia (ParlaMint-RS, 1997–2022): the full authoritarian arc in one corpus
- Periodization (Castaldo 2020): Milosevic competitive authoritarianism (1997–2000) →
  democratization (2001–2012, Djindjic assassinated 2003) → Vučić/SNS re-autocratization
  (2012–) → 2020 opposition boycott parliament (only 7 opposition MPs of 250!) → 2022.
- H1a: majority-party speech under CA is ritualized: low novelty, low resonance (Vukomanović
  on SPS; Gandhi & Przeworski co-optation → bounded pluralism).
- H1b: novelty/diversity collapses as power re-concentrates post-2012; sharpest in the
  2020–22 boycott convocation (within-corpus natural experiment).
- H1c: resonance–novelty slope Γ (system's "openness to innovation") tracks the arc:
  positive during democratization, shrinking under backsliding.
- H1d (Mochtak): resonant content in Balkans = war/identity frames, not policy.

## Tier 2 — Who innovates: position vs ideology
- The French Revolution finding (left innovates, right preserves) vs the challenger
  hypothesis (out-of-power actors innovate regardless of ideology): Gentzkow-Shapiro-Taddy
  2019 shows post-1994 US language innovation driven by the RIGHT (Gingrich/Luntz);
  Vicinanza 2023: periphery innovates. Green-Pedersen & Mortensen 2010, Seeberg 2023,
  Klüver & Spoon 2016: opposition sets agendas, government absorbs.
- H2a: opposition speeches have higher novelty; government higher resonance-per-novelty
  (they can make ideas stick — cf. committees in the FR paper).
- H2b: government/opposition status flips (e.g., HU 2010, PL 2015, UK 2010/2024, RS 2012)
  flip a party's N/R signature → position, not ideology, drives innovation. Left/right
  orientation (in ParlaMint metadata + CHES) tests the residual ideological effect.

## Tier 3 — Populist entry as novelty shock
- AfD entering Bundestag 2017 (Hagemeister 2022: speech contagion toward AfD, +0.375 SD;
  vs Valentim & Widmann 2023: mainstream distances via positive emotion). UKIP, SYRIZA
  (Greek corpus 1989–2020), Vox (ES), SNS/SRS (RS).
- H3: populist-party speeches show high novelty; their RESONANCE distinguishes contagion
  (high, mainstream adopts) from cordon sanitaire (high transience, patterns die).

## Tier 4 — Backsliding signatures (HU, PL, TR)
- Hungary: STM study 1998–2020 shows deliberative speech acts halve post-2010, hostile
  speech triples; Sebők: fast-tracked lawmaking post-2010. H4: novelty variance and Γ
  collapse after Fidesz supermajority 2010; committee-driven resonance disappears.
- Poland 2015–2023 (PiS), Turkey 2011–2023 (Aydoğan Ünal 2026: polarization spikes at Gezi,
  presidential transition). ParlaMint-TR + TR corpora back to 2002.

## Tier 5 — Critical junctures (punctuated equilibrium, Baumgartner & Jones)
- COVID-19: ParlaMint explicitly splits COVID vs reference subcorpora across 29 countries —
  H5a: synchronized novelty spike everywhere, but recovery speed varies with executive
  dominance under emergency powers (Griglio 2020).
- Ukraine: Rada 2002–2023 incl. wartime — H5b: 2014 Maidan and 2022 invasion as novelty
  ruptures; wartime rally = high resonance, low diversity.
- Brexit (GB), financial crisis (Greek corpus, SYRIZA arc 2010-15).

## Tier 6 — Individuals and careers
- Leslie 2026 LSQ: first-term speech rate predicts ministerial promotion (~27%/SD).
- H6: high-resonance (not just high-rate) early-career speakers are promoted; future PMs/
  leaders show Robespierre-like anomalous resonance years before power. Slapin et al. 2018:
  extremists grandstand — high novelty, low resonance.

## Tier 7 — Gender and representation
- Bäck & Debus 2019 (women speak less, topic-conditional), Blumenau 2021 (female ministers
  raise women's participation/influence), Salamon 2023 (women inject environment topics into
  non-environmental debates = agenda expansion → high resonance prediction).
- H7: women MPs' novelty is topic-channeled; resonance rises after female-leadership cues.

## Tier 8 — Institutionalization & Europeanization
- siParl (Slovenia 1990–2022): new-democracy parliament institutionalizing from scratch —
  the closest modern analogue to the NCA. H8a: Γ and committee effects strengthen over the
  1990s (Polsby institutionalization).
- H8b: EU accession (SI 2004, HR 2013, RS candidate) imports harmonized legislative language
  → suppressed novelty during acquis-transposition "legislative storms" (unstudied gap).

## Method cautions
- Goet 2019, Peterson & Spirling 2018: unsupervised divergence measures drift with
  vocabulary/procedural change over long spans — control via temporal-lda density weighting,
  within-era z-scoring, and procedural-speech exclusion (chair role flagged in ParlaMint).
- Barberá et al. 2019: elites often FOLLOW public attention — novelty here is
  novelty-within-parliament, not origination in society.
