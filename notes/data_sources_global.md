# Non-European parliamentary sources (verified 2026-07-31)

## Ready to use (download/harvest queued or done)
- **Japan** 1947–present: Kokkai Kaigiroku API (kokkai.ndl.go.jp/api/speech, JSON, no key,
  speakerGroup=faction inline; sparse pre-2000s → join member lists). HARVESTER RUNNING
  (~2 days, monthly jsonl.gz into corpora/JP/raw/).
- **Israel** 1992–2023: IsraParlTweet (HF guymorlan/IsraParlTweet, CSV 22GB, CC BY 4.0,
  party+chair flags; ~4.5M utterances). DOWNLOADING. Bigger alt: HaifaCLGroup/KnessetCorpus
  1992–2024 (145GB with morphology; use non-morph subsets). Pre-1992: scans only.
- **Turkey** 1950–2023: Demirtas TBMM (Zenodo 21529855, parquet, 2.42M turns, party links
  84%, CC BY 4.0). DOWNLOADED. Extensions: TBMM Watch 2023–2026 (Zenodo 21505402);
  TLR 2002–2026 (Dataverse KPTFP3, only term 27 open); GNACT 1920– (doc-level, no speakers).
- **Australia** HoR 1998–2025: Katz & Alexander parquet (Zenodo 17351233, CC BY 4.0,
  party columns). DOWNLOADING. Historic: wragge/hansard-xml 1901–2005 both chambers
  (CC BY-NC-ND, party via external join); OpenAustralia XML 2006–.
- **Canada**: openparliament.ca SQL dump 1994–present (DOWNLOADING). LiPaD 1901–2016
  CSV is Cloudflare-gated — needs manual browser download (flagged for Simon).
- **US** 1873–2011(+daily 1981–2017): Stanford hein-bound/hein-daily (ODC-By). DOWNLOADING.
- **Russia** Duma 1994–2023: Comai Zenodo 14012169 (csv.gz, ODC-BY, transcript-level;
  speaker parsing needed). DOWNLOADED.
- **New Zealand** 1987–2019: ParlSpeech V2 Corp_NZHoR_V2.rds (CC0). DOWNLOADING.

## Buildable with modest harvesters
- **South Africa** ~2000s–2026: PMG API (api.pmg.org.za/hansard/, JSON w/ HTML full text,
  CC BY 3.0 ZA, 2,537 plenary records; party via /member/ join). Curl works, WebFetch 403.
- **Chile** 1965–present: BCN Labor Parlamentaria — per-MP interventions, BOTH chambers,
  Akoma Ntoso XML (bcn.cl/laborparlamentaria, datos.bcn.cl SPARQL for party joins). Best
  in Latin America.
- **Brazil**: Senate API discursos w/ party-at-time ~1991– (legis.senado.leg.br/dadosabertos);
  Câmara API/SOAP full text ~2000s– (dadosabertos.camara.leg.br; pre-2000 = scanned images).
- **Taiwan** 2012–present: OpenFun v2.ly.govapi.tw (gazette full text CC BY 4.0, legislators
  with party per term; HF mirrors under openfun/*). 1990s democratization era = OCR project.
- **South Korea** 1948–present exists (record.assembly.go.kr XML since 2025) but no bulk
  API; 16.5M-speech "Speech Big Data" behind login (contact cloud@nanet.go.kr).
  Party join table: open.assembly.go.kr ALLNAMEMBER (verified, key-free).
- **Mexico** 1917–present: Diario de los Debates HTML (cronica.diputados.gob.mx/DDebates/),
  estenográficas 2000–; party inline in text ("El diputado X (PRI):"). Scrape.
- **India** 1952–present (+CAD 1946, colonial 1921–): elibrary.sansad.in DSpace
  (OAI-PMH + REST verified) but PDF/OCR-heavy; shortcut: Dataverse OSDL3T
  (1952–2026 yearly ZIPs, CC0, provenance unaudited). TCPD Question Hour 1999–2019.
- **Kenya** 2006–2025: Mzalendo (info.mzalendo.com/hansard, SayIt HTML, speaker-attributed).
- **Argentina**: Senate VTs 1983– (PDF), Deputies ~2001– (HTML at www4.hcdn.gob.ar).

## Gaps (no machine-readable text)
Apartheid-era South Africa (pre-1994), Serbia 1990–97 (pre-ParlaMint; SRBCorp also starts
1997), pre-1992 Israel, Nigeria/Ghana (unstable portals), Uruguay (bot-blocked PDFs),
Korea 1948– (login-walled), Taiwan pre-2012, no harmonized Latin-America corpus exists.
