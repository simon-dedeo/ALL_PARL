# Who gets to innovate in parliament? Research design

## Research question

Parliamentary debate allocates two kinds of cognitive work: introducing
departures from what the chamber has just discussed, and making departures
matter to what other actors say next. The study asks whether that division of
labor follows political power. Do opposition parties explore while governments
exploit? Does opposition novelty enter later government speech, or does agenda
control make influence flow primarily from government to opposition? When a
party or politician crosses the government--opposition boundary, do its
information-processing characteristics change? Does opposition-to-government
uptake contract during democratic backsliding even if oppositions continue to
produce novelty?

This is not a study of rhetorical originality in the abstract. It tests the
institutional allocation and reception of departures inside a sequential public
record.

## Theoretical synthesis

Barron et al. (2018) distinguished novelty, resonance, and resonance beyond the
system-level novelty--resonance relationship. In the National Constituent
Assembly, political position and organizational role separated information
processing: the left supplied more novelty, conservative speech preserved prior
patterns, and committee and presidential roles had distinct signatures. The
comparative extension keeps that role-centered insight but corrects two
problems. First, raw resonance partly inherits novelty mechanically. Second,
same-day composition reproduces much of the novelty--resonance slope. Every
speaker-type quantity is therefore paired with a shuffle that preserves the
day's speeches, speakers, parties, power labels, and topic mixture while
destroying only their within-day order.

March's exploration--exploitation framework makes the political division of
labor legible without treating a parliament as a literal mind. Opposition
parties have electoral incentives to challenge, differentiate, and propose
alternatives; governments possess privileged agenda and floor access. Political
science gives competing predictions about reception. Government dominance
implies that government-originating content should organize later opposition
speech. Theories of opposition agenda-setting and oversight imply that
opposition interventions can force government uptake even without controlling
final passage. The directed sequence measure adjudicates between those paths.

Backsliding motivates a decoupling hypothesis. Executive aggrandizement may not
silence opposition immediately. It may instead preserve visible challenge while
making agenda boundaries less permeable: opposition remains novel, but its
departures cease to appear in later government speech. This actor-to-actor
quantity is more specific than treating a chamber-wide textual slope as a
democracy index.

## Confirmatory propositions

1. **Exploratory opposition.** Opposition speech has higher within-parliament-
   year novelty than government-coalition speech.
2. **Unequal innovation rewards.** The Barron innovation-payoff slope is
   estimated separately by power role. Government gatekeeping predicts a
   larger payoff for coalition novelty; challenge-and-response politics
   predicts a larger payoff for opposition novelty. These are competing
   institutional predictions, not a presumption that textual propagation is a
   political reward in the normative sense.
3. **Competing uptake architectures.** Government agenda dominance predicts
   government-to-opposition directed resonance greater than
   opposition-to-government resonance. Opposition agenda influence predicts the
   reverse. This is posed as a directional competition, not a one-sided
   hypothesis chosen after seeing the data.
4. **Role, not immutable style.** Parties and speakers that switch sides become
   more novel in opposition than in government. Party and speaker fixed-effect
   contrasts are primary; pooled cross-sectional differences are descriptive.
5. **Backsliding decoupling.** Declines in legislative constraints are associated
   more consistently with declining opposition-to-government uptake than with
   declining opposition novelty.
6. **Emergency centralization.** During the COVID-19 period, the
   government-to-opposition flow advantage increases, conditional on systems
   observed before and during 2020--2021.

## Estimands

All topic distances use KL divergence in bits with a 36-speech window. Chairs,
undated records, and speeches below 50 modeled tokens are removed before
constructing neighborhoods. Contexts remain inside source groups; the UK target
is the House of Commons.

For each speech, `z(N)` and `z(R)` are standardized inside parliament-group-year.
Barron-style excess resonance is the residual from `z(R) ~ z(N)` in that same
cell. The government--opposition gap is opposition minus coalition, averaged
equally across eligible group-years.

The innovation payoff for role `a` is the within-group-year OLS slope

    Gamma_a = Cov_a[z(N), z(R)] / Var_a[z(N)].

It asks whether more novel speeches from one role are followed by
disproportionately greater resonance. Coalition and opposition slopes and their
difference are recomputed under every order permutation; the sequence-excess
slope is therefore not the large mechanical covariance documented in the
earlier study.

Directed resonance to recipient type `g` compares a focal speech with labeled
`g` speeches in the preceding and following 36 positions:

    D_g(i) = mean_previous_g KL(theta_i || theta_j)
             - mean_following_g KL(theta_i || theta_j).

At least three recipient speeches are required on each side. `D_g` is
standardized inside group-year among speeches for which it is estimable. The
cross-direction contrast is opposition-source-to-government minus
government-source-to-opposition. It measures transcript propagation, not
listening, persuasion, agreement, or policy influence.

For 200 independent replicates per corpus, complete speeches and their actor
labels are shuffled among positions sharing the same source group and ISO date.
NTR and every directed quantity are recomputed. A sequence-excess actor score is
its observed score minus its matched null expectation. This preserves who said
what and each day's political composition, addressing the mechanical and
compositional effects found in the prior analysis.

## Population and identification hierarchy

The broad sample is the 25 ParlaMint systems used by the published power-
position benchmark: AT, BA, BE, BG, CZ, DK, ES, ES-CT, ES-GA, ES-PV, FI, FR,
GB, GR, HR, HU, IT, LV, NL, PL, PT, RS, SI, TR, and UA. The external audit
subsequently found that Croatia's status field does not encode historical
government membership; HR is therefore retained as a disclosed sensitivity
case but excluded from confirmatory estimates, leaving 24 legislatures.
Unknown power labels remain as context but are not silently recoded. Results
report explicit label coverage and restrict comparisons to group-years
containing both actor types.

Inference proceeds from strongest to weakest:

1. within-speaker government/opposition switches with speaker and year effects;
2. within-party switches with party and year effects;
3. within-system annual government--opposition contrasts;
4. equal-system comparative prevalence and pooled stress diagnostics.

Minister/backbencher, MP/non-MP, left/right orientation, and party-level results
are secondary decompositions. The source fields are audited independently;
missing categories are never inferred from absence. Longer Greece, Israel,
Serbia, Turkey, and Ukraine series enter only after dated cabinet/party mappings
pass country-specific validation.

## Stress tests and falsification

- speech windows 12, 36, and 72; minimum target counts 2, 3, and 5;
- raw, Barron-residual, and sequence-excess outcomes reported side by side;
- same-party and same-speaker role-switch estimates versus pooled differences;
- placebo future labels and within-year pseudo-boundaries;
- leave-one-system-out and one-source-per-system summaries;
- COVID moving-boundary analysis rather than a single privileged cutoff;
- V-Dem first differences with year effects, country clustering, and Holm
  correction; no causal language without a dated institutional treatment and a
  credible comparison chamber;
- agenda-item and question-time controls where metadata permit;
- topic representation sensitivity before country rankings are attempted.

## Interpretive boundary

Novelty is departure from a fitted topic context, not creativity. Resonance is
future textual similarity relative to the past, not approval. Directed
resonance is not a conversational reply unless turn and agenda metadata confirm
one. Government/opposition contrasts may reflect speaking rules, question
periods, ministerial obligations, party size, or transcription. The paper's
claim will concern the allocation of sequential dependence, with political
mechanisms distinguished by stronger future designs and external outcomes.

## Core references

- Barron, Huang, Spang, and DeDeo. 2018. *PNAS* 115:4607--4612.
  https://doi.org/10.1073/pnas.1717729115
- March. 1991. *Organization Science* 2:71--87.
  https://doi.org/10.1287/orsc.2.1.71
- Proksch and Slapin. 2012. *AJPS* 56:520--537.
  https://doi.org/10.1111/j.1540-5907.2011.00565.x
- Tuttnauer and Wegmann. 2022. *APSR* 116:1357--1374.
  https://doi.org/10.1017/S0003055422000338
- König, Lin, and Silva. 2023. *EJPR* 62:594--611.
  https://doi.org/10.1111/1475-6765.12525
- Bolleyer and Salát. 2021. *West European Politics* 44:1103--1128.
  https://doi.org/10.1080/01402382.2021.1930733
- Çöltekin et al. 2024. *ParlaCLARIN IV*:94--100.
  https://aclanthology.org/2024.parlaclarin-1.14/
