# Political era definitions per corpus (for analyze.py --eras)

Format: YYYY-YYYY:label. Chosen at government-change / regime-relevant breakpoints
within each corpus's span. Sources: standard political chronology; refine as needed.

- RS 1997–2022: 1997-2000:1_Milosevic, 2001-2012:2_Democratization,
  2013-2019:3_SNS_consolidation, 2020-2022:4_Boycott
- UA 2002–2023: 2002-2004:1_Kuchma, 2005-2009:2_Orange, 2010-2013:3_Yanukovych,
  2014-2018:4_PostMaidan, 2019-2021:5_Zelensky, 2022-2023:6_War
- HU 2014–2023 (all Fidesz supermajority): 2014-2017:1_Fidesz3, 2018-2021:2_Fidesz4,
  2022-2023:3_Fidesz5 (within-hegemony dynamics only; pre-2010 needs ParlLawSpeech)
- PL 2015–2022 (all PiS): 2015-2019:1_PiS_I (judiciary capture), 2020-2022:2_PiS_II
  (COVID, abortion ruling protests, war)
- TR 2011–2022: 2011-2014:1_AKP_predominance (Gezi 2013), 2015-2017:2_Crisis
  (June/Nov 2015 elections, coup attempt 2016), 2018-2022:3_Presidential_system
- GB 2015–2022: 2015-2016:1_Cameron (referendum), 2016-2019:2_Brexit_wars (May),
  2020-2022:3_Johnson_COVID
- GR 2015–2022: 2015-2018:1_SYRIZA_bailout, 2019-2022:2_ND_restoration
- AT 1996–2022: 1996-1999:1_GrandCoalition, 2000-2006:2_Schuessel_FPO (sanctions),
  2007-2016:3_GrandCoalition2, 2017-2019:4_Kurz_FPO (Ibiza 2019), 2020-2022:5_Kurz_Greens
- BA 1998–2022: 1998-2005:1_PostDayton_HighRep, 2006-2013:2_Stagnation,
  2014-2022:3_Crisis_Dodik
- SI 2014?/2015-2022 (ParlaMint) / 1990-2022 (siParl): for siParl:
  1990-1992:1_Independence, 1993-2004:2_Consolidation_EU, 2005-2011:3_Alternation,
  2012-2019:4_Crisis_era, 2020-2022:5_Jansa_COVID
- HR 2003–2022 (ParlaMint-HR longer span per ParlLawSpeech; ParlaMint ~2003+):
  2003-2011:1_HDZ_era, 2012-2015:2_SDP, 2016-2022:3_HDZ_Plenkovic
- CZ 2013–2022: 2013-2017:1_Sobotka, 2018-2021:2_Babis, 2021-2022:3_Fiala
- BG 2014–2022: 2014-2020:1_Borisov, 2021-2022:2_Instability (4 elections)
- EE, LV, FI, SE, DK, NO, IS, NL, BE, FR, IT, ES, PT: single-era or election-split;
  define at first analysis pass.
- TR-deep (Demirtas 1950–2023): 1950-1960:DP_era, 1961-1980:Coup_cycles,
  1983-2002:Restoration, 2002-2013:AKP_rise, 2014-2023:Erdogan_presidential
- JP (Kokkai 1947–): 1947-1955:PostWar, 1955-1993:LDP_55system, 1993-2009:Transition,
  2009-2012:DPJ, 2012-2020:Abe, 2021-:Post_Abe
- IL (Knesset 1992–2023): 1992-1995:Oslo, 1996-2008:Alternation, 2009-2018:Netanyahu,
  2019-2022:Deadlock (5 elections), 2023:Judicial_reform
- HK (LegCo 1985–2025): 1985-1997:Colonial_transition, 1997-2013:SAR_early,
  2014-2019:Umbrella_to_protests, 2020-2025:NSL_era (patriots-only from 2021)
- RU (Duma 1994–2023): 1994-1999:Yeltsin, 2000-2011:Putin_consolidation,
  2012-2021:Managed, 2022-2023:War
