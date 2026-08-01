# Literature synthesis: from novelty--resonance to parliamentary information processing

Date: 2026-08-01

## Construct and estimand

Barron, Huang, Spang, and DeDeo (2018) study how unusual patterns of word use
are taken up in later French Revolutionary speeches. Their substantive account is
institutional: individual orators, presidents, committee chairs, and eventually a
more powerful committee system occupy different information-processing roles.
The ALL_PARL extension should preserve that attention to roles and procedure.
It should not turn the regression slope into a context-free index of democracy.

Because residual novelty is `R = N - T`, the slope

`Gamma = Cov(N,R) / Var(N) = 1 - Cov(N,T) / Var(N)`

is a composite covariance ratio. It can move because uptake changes, because
topic persistence changes, because novelty variance changes, or because speech
and agenda composition changes. The dual-null design separates two
parts of sequence structure without identifying either as causal:

1. the within-day order premium compares observed speech order with shuffled
   order inside the same sitting day;
2. the day-chronology premium compares observed day order with shuffled intact
   sitting days inside the same calendar year.

The first is closest to responsive floor interaction. The second concerns slower
agenda sequencing. They are political layers, not alternative standard errors.

## Cognitive foundations

Hutchins's *Cognition in the Wild* (1995) supplies the appropriate level of
analysis: culturally organized activity systems can have information-processing
properties that differ from those of any participant. Calling parliament a
distributed cognitive system is therefore a commitment to study the joint
organization of people, rules, records, and sequence. It is not a claim that a
legislature is a literal mind or that coordination is intelligent.

Clark and Brennan's grounding framework (1991) and Pickering and Garrod's
interactive-alignment account (2004) explain why local order can matter.
Dialogue creates common ground and aligns representations, often through local
routines. The within-day premium is a minimal population-level signature
consistent with such uptake, although strategic rebuttal and scripted turn
taking can produce the same sign. Zacks et al.'s event-segmentation theory
(2007) gives the slower scale a different interpretation: boundaries update
predictive event models and regulate attention and memory. Sitting days and
agenda items are institutionally manufactured event boundaries.

Mansbridge et al.'s systemic approach to deliberative democracy (2012) provides
the political-theory bridge. Differentiated parts may jointly perform epistemic,
ethical, and democratic functions, but the system must be evaluated as a whole.
The order premiums measure none of those normative functions directly. They
identify temporal organization that later designs can connect to inclusion,
reason giving, scrutiny, and policy correction.

## Parliamentary institutions

Proksch and Slapin (2010, 2012, 2015) show that legislative speech is allocated
through parties and parliamentary rules. Access to the floor, party message
control, electoral incentives, and rebel management shape who speaks. Therefore
a positive within-day premium may reflect disciplined sequencing, adversarial
response, ministerial reply conventions, or party-managed turn taking; it is not
automatically open deliberation.

The agenda literature gives the across-day layer a different meaning. Government
parties generally dominate scarce plenary time and the policy-making agenda.
König et al. (2022) show that bill timing itself is strategic and responsive to
scrutiny. König, Lin, and Silva (2023) show that committee chairmanship and
opposition unity condition challenges to government bills. Van Well (2025)
similarly treats opposition support for government legislation as strategic and
institution-dependent. This makes the intact-day null substantively necessary:
day order can encode executive agenda control, coalition bargaining, committee
referral, crises, and the legislative calendar even when local floor exchange is
unchanged.

The two layers need not covary. A chamber can have scripted but highly responsive
government--opposition exchanges within a government-controlled agenda. It can
also have weak local uptake but a pluralistic sequence of agenda days. The
publishable object is therefore a multiscale profile, not a scalar ranking:

- level and era change in raw Gamma;
- within-day order premium across speech windows;
- day-chronology premium;
- role- and speaker-composition diagnostics;
- independently measured rules and activities that explain each layer.

## Representation, opposition, and backsliding

Parliamentary speech has several functions besides persuasion. Legislators use it
for position taking, party branding, constituency representation, public
explanation, and opposition signaling. Proksch and Slapin (2015) explicitly
separate floor communication from direct policy influence. Recent work on
opposition emphasizes both the opportunity to present alternatives and the power
to scrutinize or constrain government (e.g., Wegmann 2017; König, Lin, and Silva
2023). Plenary speech can be more oppositional than committee speech (Karlsson,
Persson, and Mårtensson 2024), reinforcing the need to condition claims on
institutional arena.

Backsliding theory concerns the incremental weakening of accountability,
competition, and checks (Bermeo 2016; Lührmann and Lindberg 2019). Little and
Meng (2024) warn that apparent trends depend on measurement choices. The present
design should therefore use V-Dem legislative constraints, opposition autonomy,
executive questioning, investigation, and respect for counterarguments only as
external, versioned institutional measures. Correlations with the order premium
are exploratory construct-validity evidence, not a validation criterion and not a
causal test of backsliding.

## Crisis and executive dominance

COVID-19 research supplies a common stress episode and a warning against simple
predictions. Griglio (2020) documents the challenge emergency executive action
posed to parliamentary oversight. Bolleyer and Salát (2021) find that formal
weakening was more pronounced under unified executives than simply where major
populist parties governed. Louwerse et al. (2021) show that opposition behavior
changed during the crisis, with an early rally followed by renewed negativity.
Together these studies predict reorganization, not a universal fall in speech
responsiveness. Local government--opposition exchange may intensify while agenda
autonomy contracts. A paired 2017--2019 versus 2020--2021 comparison is therefore
a descriptive common-shock diagnostic; causal work requires variation in
emergency powers, remote-sitting rules, and parliamentary control.

## Text as measurement

Grimmer and Stewart (2013), Denny and Spirling (2018), and Gentzkow, Kelly, and
Taddy (2019) require explicit validation of text-derived measures. Ying,
Montgomery, and Stewart (2022) specifically show that topic-model outputs used as
concepts need validation beyond interpretability. Here the modeled topics are not
labeled outcomes, but their geometry defines every KL divergence. The 41/42
iteration-cap finding is therefore central evidence about measurement uncertainty.

The immediate sensitivity grid (window length and minimum modeled-token length)
tests only part of this problem. A publication-stage extension must cross multiple
topic seeds and topic counts with language-appropriate preprocessing and a held-out
predictive or document-level validation diagnostic. The Japanese Diet corpus is a
useful held-out expansion precisely because its tokenization, bicameral structure,
and long postwar record create a hard comparability test.

## Research design implied by the literature

1. **Comparative architecture paper now.** Establish the local-integration /
   institutional-segmentation result across all 42 usable corpora and 33 frozen
   primary systems, with duplicate-source replications and no hand-coded eras.
2. **Mechanism paper next.** Link speeches to bills, agenda items, speaker party
   and government/opposition status, replies, questions, committees, and formal
   reforms. Estimate whether opposition innovations receive government uptake and
   whether that pathway changes with agenda rights.
3. **Held-out comparative extension.** Fit and validate Japan without using its
   results to tune the original design. Add corpora only when their institutional
   units and metadata can support the same estimands.
4. **Institutional-event designs.** Prefer reforms to speaking rules, opposition
   days, committee powers, question periods, or agenda rights over hand-chosen
   political eras. Use annual change points as exploratory diagnostics rather than
   as proof that a named event caused a break.

## Core references and verified identifiers

- Barron, Alexander T. J., Jenny Huang, Rebecca L. Spang, and Simon DeDeo.
  2018. "Individuals, Institutions, and Innovation in the Debates of the French
  Revolution." *PNAS* 115(18): 4607--4612.
  DOI: 10.1073/pnas.1717729115.
- Proksch, Sven-Oliver, and Jonathan B. Slapin. 2010. "Position Taking in
  European Parliament Speeches." *BJPS* 40(3): 587--611.
  DOI: 10.1017/S0007123409990299.
- Proksch, Sven-Oliver, and Jonathan B. Slapin. 2012. "Institutional
  Foundations of Legislative Speech." *AJPS* 56(3): 520--537.
  DOI: 10.1111/j.1540-5907.2011.00565.x.
- Proksch, Sven-Oliver, and Jonathan B. Slapin. 2015. *The Politics of
  Parliamentary Debate: Parties, Rebels and Representation*. Cambridge.
  DOI: 10.1017/CBO9781139680752.
- König, Thomas, Nick Lin, Xiao Lu, Thiago N. Silva, Nikoleta Yordanova, and
  Galina Zudenkova. 2022. "Agenda Control and Timing of Bill Initiation."
  *APSR* 116(1): 231--248. DOI: 10.1017/S0003055421000897.
- König, Thomas, Nick Lin, and Thiago N. Silva. 2023. "Government Dominance
  and the Role of Opposition in Parliamentary Democracies." *EJPR* 62(2):
  594--611. DOI: 10.1111/1475-6765.12525.
- van Well, Rick L. 2025. "To Oppose or Not to Oppose? Strategies of
  Opposition Parties' Parliamentary Support for Government Legislation."
  *Government and Opposition* 60: 895--917. DOI: 10.1017/gov.2025.8.
- Karlsson, Christer, Thomas Persson, and Moa Mårtensson. 2024. "Do Members of
  Parliament Express More Opposition in the Plenary than in the Committee?"
  *Parliamentary Affairs* 77(1): 173--195. DOI: 10.1093/pa/gsac016.
- Ying, Luwei, Jacob M. Montgomery, and Brandon M. Stewart. 2022. "Topics,
  Concepts, and Measurement." *Political Analysis* 30(4): 570--589.
  DOI: 10.1017/pan.2021.33.
- Hutchins, Edwin. 1995. *Cognition in the Wild*. MIT Press.
  ISBN: 9780262082310.
- Clark, Herbert H., and Susan E. Brennan. 1991. "Grounding in
  Communication." DOI: 10.1037/10096-006.
- Pickering, Martin J., and Simon Garrod. 2004. "Toward a Mechanistic
  Psychology of Dialogue." *Behavioral and Brain Sciences* 27(2): 169--225.
  DOI: 10.1017/S0140525X04000056.
- Zacks, Jeffrey M., Nicole K. Speer, Khena M. Swallow, Todd S. Braver, and
  Jeremy R. Reynolds. 2007. "Event Perception: A Mind--Brain Perspective."
  *Psychological Bulletin* 133(2): 273--293. DOI: 10.1037/0033-2909.133.2.273.
- Bolleyer, Nicole, and Orsolya Salát. 2021. "Parliaments in Times of Crisis."
  *West European Politics* 44(5--6): 1103--1128.
  DOI: 10.1080/01402382.2021.1930733.
- Louwerse, Tom, Ulrich Sieberer, Or Tuttnauer, and Rudy B. Andeweg. 2021.
  "Opposition in Times of Crisis." *West European Politics* 44(5--6): 1025--1051.
  DOI: 10.1080/01402382.2021.1886519.
