# Parliamentary corpora — verified sources (agents, 2026-07-31)

## In hand / downloading (akdeniz:~/ALL_PARL/corpora/parlamint50)
**ParlaMint 5.0** — hdl.handle.net/11356/2004, CC BY 4.0, 29 corpora, 1.2B words, 8.07M
utterances, mostly 2015–mid-2022. TEI + plain text + TSV metadata (party, coalition/
opposition status, L-R orientation, CHES, role, gender, birth, CAP topic).
Long-span members: **RS 1997–2022** (parsed: 316k speeches, 1,493 speakers, 84.8M words),
UA 2002–2023(4.x)/2022, others mostly 2015+. English MT variant: handle 11356/2006.

## Priority secondary corpora (long spans / span political transitions)
- **siParl 4.0** (Slovenia 1990–2022, ~1M speeches, 230M words, TEI, CC BY 4.0):
  hdl.handle.net/11356/1936 — new-democracy institutionalization from scratch.
- **ParlSpeech V2** (Harvard Dataverse doi:10.7910/DVN/L4OAKN, RDS): 9 chambers
  (AT, CZ, DE, DK, NL, NZ, ES, SE, UK) 1987–2018, 6.3M speeches, party labels.
- **ParlLawSpeech** (GESIS doi:10.7802/2824, RDS, CC BY 4.0): speeches linked to bills+laws:
  AT 1996–2019, HR 2003–2020, CZ 2013–2023, DK 2007–2022, DE 2009–2021, **HU 1994–2022
  (487,877)**, ES 1996–2023, **EP 1999–2024 (574,119)**.
- **Greek Parliament 1989–2020** (Dritsa et al., Zenodo doi:10.5281/zenodo.4311577, CSV,
  2.4GB, CC BY-NC 4.0): 1.28M speeches, party/govt/role/gender — SYRIZA + crisis arc.
- **IGC-Parl Iceland 1911–2019** (hdl.handle.net/20.500.12537/14, TEI, CC BY 4.0): 406k
  speeches, 219M words, party + coalition/opposition — longest series anywhere.
- **GermaParl v2** (Zenodo 10416536, 1949–2021, 270M tokens) — Bundestag full arc; AfD entry.
- **ParlEE V1–V3** (Harvard Dataverse ZY3RV7 / VOPK0E / IETNNB, CSV, CC0): 20 chambers
  2009–2019 sentence-level with CAP labels.
- **MAPLE** (doi:10.7910/DVN/9MN0RL, .Rda): BE DE ES GR IE PT, ~2000–2017.
- **SRBCorp** (Zenodo 6521795) — independent Serbian corpus, cross-check for ParlaMint-RS.
- **UK Hansard**: ParlParse XML (data.theyworkforyou.com) to extend GB past 2022 and back
  decades; Goet/Peterson-Spirling used 1811–2015.
- Others: ParCzech 2013–23 (CC0), Saeima 1993–2017, Lithuanian Seimas 1990–2013,
  PTPARL 1970–2008 (restricted), Turkish TBMM corpora (1920–2015 diachronic; 2002+ TLR),
  lipad.ca (Canada 1901–), Swedish Riksdag API, US Congress (Gentzkow-Shapiro-Taddy 1873–2016),
  Italian Camera SPARQL (dati.camera.it), EP Open Data (data.europarl.europa.eu).

## License notes
Greek corpus CC BY-NC (fine for research); PTPARL restricted; ParlaSpeech-HR CC BY-SA;
everything else used: CC0/CC BY.

## Reference implementation
NTR reference: github.com/CogentMentat/NTRexample_FRevNCA (Barron's own example on the
FRevNCA data) — use to validate our ntr.py.
