> **SUPERSEDED IN PART — see notes/findings_HARMONIZED.md.** Claims here use
> unharmonized sequences and are confounded by short-utterance composition and
> speech density. The Serbian Γ collapse and the "Greece was stable" claim are
> retracted; Turkey, Ukraine (Zelensky dip / war spike) and the group asymmetries survive.

# Turkey (1950–2023) and Greece (1989–2020) — 2026-07-31

## TURKEY: 73 years, five chambers, including a military junta
Corpus: Demirtas TBMM, rebuilt using the corpus's own `is_substantive & is_floor_speech`
flags → 414,258 floor speeches (from 2.42M raw turns), 1950-01-04..2023-04-23.
DATA-QUALITY NOTE: the corpus's `meclis_turu` field is NOT a reliable chamber label
("MILLET" appears in decades when the Millet Meclisi did not exist), so chambers are
assigned historically: bicameral 1961–1980 (Millet Meclisi + Cumhuriyet Senatosu),
unicameral otherwise, with the 1981–83 Consultative Assembly and MGK kept separate.
A first pass that trusted the field silently dropped 2019–2023 — corrected.

### Γ by era (v1 numbers, from the uncorrected build — RERUN PENDING)
DP era (1950–60) 0.412 | coup cycles (1961–79) 0.346 | **junta (1980–82) 0.264** |
restoration (1983–2001) 0.382 | AKP rise (2002–13) 0.226 |
**Erdoğan consolidation (2014–23) 0.204**
→ Headline (to be confirmed on the rebuilt corpus): the payoff to novelty in the
Erdoğan-era parliament is LOWER than under the 1980–82 military junta's appointed
Consultative Assembly, and roughly half the level of the 1950s and of the 1983–2001
multiparty restoration. The restoration era's recovery to 0.382 shows the decline is
not a secular trend (vocabulary drift, corpus artifacts) but tracks regime openness.
Yearly series is dramatic: 1950s Γ oscillates 0.23–0.61; post-2002 it sits at
0.18–0.31 and never recovers.

### Government ritualization (ParlaMint-TR 2011–2022, party metadata)
Government zN = −0.196 (the most ritualized governing bloc of any country measured),
opposition zN = −0.136, so opposition OUT-innovates government (+0.061) — the only
such case among the first seven ParlaMint countries. And government zR = +0.043 with
low novelty = **the French-Revolution-right signature: successful preservation by the
powerful.** Turkey is where "late-stage hegemon ritualizes" is clearest.

## GREECE: 32 years across the debt crisis
Corpus: Dritsa et al. 1989–2020, 777,437 speeches scored (40% chairs excluded).
Γ: post-junta alternation (1989–92) 0.294 | PASOK modernization 0.264 |
ND pre-crisis (2004–09) 0.298 | bailout/austerity (2010–14) 0.273 |
SYRIZA (2015–19) 0.247 | ND COVID (2020) 0.195.
Notably STABLE through the worst economic collapse in modern European history —
the marketplace of ideas kept functioning under troika rule. Compare Serbia, where
Γ_agenda fell an order of magnitude without any comparable economic shock.
**Implication: economic catastrophe does not close parliamentary discourse;
concentrated political power does.**

### Periphery innovates (Vicinanza et al. 2023 confirmed)
Highest resonance = small/challenger parties: Elliniki Lysi (+0.079), Politiki Anixi
(+0.069), DIMAR (+0.055), MeRA25 (+0.045), **Golden Dawn (+0.043 with zN=+0.112)**.
Dominant ND (271k speeches) sits at ~0.000. The neo-Nazi Golden Dawn combination of
high novelty AND positive resonance is striking — its language propagated into the
chamber, unlike Serbia's far right (SRS/SNS both ≈ −0.05), which was repetitive and
transient. Cordon-sanitaire vs contagion appears measurable and country-specific.