#!/usr/bin/env python3
"""Convert secondary corpora into the standard corpora/<CODE>/speeches.tsv.gz format.

Codes: TR50 (Turkey 1950-2023), IL (Israel 1992-2023), HK (Hong Kong 1985-2025),
GRDEEP (Greece 1989-2020), PS-<CHAMBER> (ParlSpeech V2: DE NZ SE DK NL ES CZ AT GBL).
IDs embed a chamber token (letters only) so run_pipeline's group derivation
(strip .uN, strip digits/dashes) yields per-chamber NTR sequences.

Usage: parse_secondary.py CODE
"""
import csv, glob, gzip, json, os, re, sys
from collections import Counter

SEC = os.path.expanduser("~/ALL_PARL/corpora/secondary")
OUT = os.path.expanduser("~/ALL_PARL/corpora")
KEEP = ["ID", "Date", "Term", "Session", "Meeting", "Speaker_role", "Speaker_MP",
        "Speaker_minister", "Speaker_party", "Speaker_party_name", "Party_status",
        "Party_orientation", "Speaker_ID", "Speaker_name", "Speaker_gender",
        "Speaker_birth"]

def write_rows(code, rows):
    """rows: list of dicts with at least ID, Date, text; sorted already."""
    d = os.path.join(OUT, code)
    os.makedirs(d, exist_ok=True)
    with gzip.open(os.path.join(d, "speeches.tsv.gz"), "wt", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(KEEP + ["text"])
        for r in rows:
            w.writerow([str(r.get(k, "-")).replace("\t", " ").replace("\n", " ")
                        for k in KEEP] + [r["text"].replace("\t", " ").replace("\n", " ")])
    years = Counter(r["Date"][:4] for r in rows)
    parties = Counter(str(r.get("Speaker_party", "-")) for r in rows)
    summary = dict(cc=code, n_speeches=len(rows),
                   n_speakers=len(set(str(r.get("Speaker_name")) for r in rows)),
                   date_min=rows[0]["Date"], date_max=rows[-1]["Date"],
                   speeches_per_year=dict(sorted(years.items())),
                   top_parties=dict(parties.most_common(25)))
    with open(os.path.join(d, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
    print(f"{code}: {len(rows)} speeches {rows[0]['Date']}..{rows[-1]['Date']}")

def clean_token(s):
    return re.sub(r"[^A-Za-z]", "", str(s)) or "X"

def tr50():
    """Demirtas TBMM 1950-2023. Keep only substantive floor speeches (the corpus's
    own validated flags) -- procedural turns dominate the raw file and add noise.
    NB: meclis_turu is an unreliable chamber label (e.g. 'MILLET' appears in decades
    when the Millet Meclisi did not exist), so chambers are assigned historically:
    Turkey was bicameral 1961-1980 (Millet Meclisi + Cumhuriyet Senatosu) and
    unicameral otherwise; the 1981-83 Consultative Assembly / MGK are kept separate.
    """
    import pandas as pd
    d = pd.read_parquet(os.path.join(SEC, "turkey_tbmm/tbmm_speeches_v1_1_linked.parquet"),
                        columns=["tarih", "file_id", "speech_id_within_doc", "meclis_turu",
                                 "tbmm_donemi", "speaker_name_raw", "speaker_role_raw",
                                 "speech_text", "wiki_parti", "wiki_name", "gender",
                                 "is_floor_speech", "is_substantive"])
    d = d.dropna(subset=["tarih", "speech_text"])
    n0 = len(d)
    d = d[d["is_floor_speech"].astype(bool) & d["is_substantive"].astype(bool)]
    print(f"TR50: {n0} raw -> {len(d)} substantive floor speeches")
    d["Date"] = pd.to_datetime(d["tarih"]).dt.strftime("%Y-%m-%d")
    d["yr"] = pd.to_datetime(d["tarih"]).dt.year

    def chamber(mt, yr):
        if mt == "MGK":
            return "MGK"
        if mt == "DANISMA" and 1981 <= yr <= 1983:
            return "DANISMA"
        if 1961 <= yr <= 1980 and mt == "SENATO":
            return "SENATO"
        return "TBMM"
    d["ch"] = [chamber(m, y) for m, y in zip(d["meclis_turu"], d["yr"])]
    print(d.groupby("ch").size().to_dict())
    d = d.sort_values(["Date", "file_id", "speech_id_within_doc"])
    rows = []
    for i, r in enumerate(d.itertuples(index=False)):
        role = "Chairperson" if "BAŞKAN" in str(r.speaker_role_raw).upper() else "Regular"
        rows.append(dict(
            ID=f"TR{r.ch}_{r.Date}.u{i}", Date=r.Date,
            Term=r.tbmm_donemi, Speaker_role=role,
            Speaker_party=r.wiki_parti if pd.notna(r.wiki_parti) else "-",
            Speaker_ID=r.wiki_name if pd.notna(r.wiki_name) else "-",
            Speaker_name=r.speaker_name_raw,
            Speaker_gender={"male": "M", "female": "F"}.get(str(r.gender), "-"),
            text=str(r.speech_text)))
    write_rows("TR50", rows)

def il():
    import pandas as pd
    meta = pd.read_csv(os.path.join(SEC, "israel_knesset/IsraParlTweet/metadata.csv"))
    meta = meta.dropna(subset=["person_id", "start_date"])
    meta["start_date"] = pd.to_datetime(meta["start_date"], errors="coerce")
    meta["end_date"] = pd.to_datetime(meta["end_date"], errors="coerce")
    spans = {}
    for r in meta.itertuples(index=False):
        spans.setdefault(int(r.person_id), []).append(
            (r.start_date, r.end_date, r.faction, r.gender, r.dob))
    def lookup(pid, date):
        for s, e, fac, g, dob in spans.get(pid, []):
            if (pd.isna(s) or s <= date) and (pd.isna(e) or date <= e):
                return fac, g, dob
        return "-", "-", "-"
    rows = []
    chunks = pd.read_csv(os.path.join(SEC, "israel_knesset/IsraParlTweet/knesset_speeches_v1.1.csv"),
                         chunksize=500000)
    i = 0
    for ch in chunks:
        ch = ch.dropna(subset=["date", "text"])
        for r in ch.itertuples(index=False):
            date = str(r.date)[:10]
            try:
                pid = int(r.person_id)
                fac, g, dob = lookup(pid, pd.Timestamp(date))
            except (ValueError, TypeError):
                pid, (fac, g, dob) = "-", ("-", "-", "-")
            rows.append(dict(
                ID=f"IL_{date}.u{i}", Date=date, Term=r.knesset,
                Speaker_role="Chairperson" if r.chair else "Regular",
                Speaker_party=fac, Speaker_ID=pid, Speaker_name=r.name,
                Speaker_gender={"זכר": "M", "נקבה": "F"}.get(str(g), "-"),
                Speaker_birth=str(dob)[:4], text=str(r.text)))
            i += 1
    rows.sort(key=lambda r: (r["Date"], int(r["ID"].rsplit(".u", 1)[1])))
    write_rows("IL", rows)

def hk():
    import pandas as pd
    d = pd.read_csv(os.path.join(SEC, "hongkong_legco/transcripts.csv"))
    d = d.dropna(subset=["date", "text"])
    d["Date"] = pd.to_datetime(d["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    d = d.dropna(subset=["Date"]).sort_values(["Date"], kind="stable")
    rows = []
    for i, r in enumerate(d.itertuples(index=False)):
        sp = str(r.speaker)
        role = "Chairperson" if sp.upper().startswith(("PRESIDENT", "CHAIRMAN",
                "DEPUTY PRESIDENT", "DEPUTY CHAIRMAN")) else "Regular"
        rows.append(dict(ID=f"HK_{r.Date}.u{i}", Date=r.Date, Speaker_role=role,
                         Speaker_name=sp, text=str(r.text)))
    write_rows("HK", rows)

def grdeep():
    import pandas as pd
    rows = []
    i = 0
    for ch in pd.read_csv(os.path.join(SEC, "greek/Greek_Parliament_Proceedings_1989_2020.csv"),
                          chunksize=300000):
        ch = ch.dropna(subset=["sitting_date", "speech"])
        for r in ch.itertuples(index=False):
            try:
                date = pd.Timestamp(r.sitting_date).strftime("%Y-%m-%d")
            except ValueError:
                continue
            roles = str(r.roles)
            role = "Chairperson" if "προεδρ" in roles.lower() else "Regular"
            rows.append(dict(
                ID=f"GRD_{date}.u{i}", Date=date, Speaker_role=role,
                Speaker_party=r.political_party, Speaker_name=r.member_name,
                Speaker_gender={"male": "M", "female": "F"}.get(str(r.member_gender), "-"),
                Meeting=r.government, text=str(r.speech)))
            i += 1
    rows.sort(key=lambda r: (r["Date"], int(r["ID"].rsplit(".u", 1)[1])))
    write_rows("GRDEEP", rows)

PS_FILES = {"PSDE": ("Corp_Bundestag_V2.rds", "de"), "PSNZ": ("Corp_NZHoR_V2.rds", "en"),
            "PSSE": ("Corp_Riksdagen_V2.rds", "sv"), "PSDK": ("Corp_Folketing_V2.rds", "da"),
            "PSNL": ("Corp_TweedeKamer_V2.rds", "nl"), "PSES": ("Corp_Congreso_V2.rds", "es"),
            "PSCZ": ("Corp_PSP_V2.rds", "cs"), "PSAT": ("Corp_Nationalrat_V2.rds", "de"),
            "PSGB": ("Corp_HouseOfCommons_V2.rds", "en")}

def parlspeech(code):
    import pandas as pd
    fn, _lang = PS_FILES[code]
    csvgz = os.path.join(SEC, "parlspeech", fn.replace(".rds", ".csv.gz"))
    if os.path.exists(csvgz):  # R-converted (pyreadr chokes on these RDS encodings)
        d = pd.read_csv(csvgz)
    else:
        import pyreadr
        res = pyreadr.read_r(os.path.join(SEC, "parlspeech", fn))
        d = list(res.values())[0]
    d = d.dropna(subset=["date", "text"])
    d = d.sort_values(["date", "speechnumber"], kind="stable")
    rows = []
    for i, r in enumerate(d.itertuples(index=False)):
        chair = str(getattr(r, "chair", "")).upper() in ("TRUE", "1", "1.0")
        rows.append(dict(
            ID=f"{code}_{r.date}.u{i}", Date=str(r.date)[:10],
            Speaker_role="Chairperson" if chair else "Regular",
            Speaker_party=getattr(r, "party", "-"), Speaker_name=r.speaker,
            text=str(r.text)))
    write_rows(code, rows)

def jp():
    """Kokkai Kaigiroku monthly JSONL -> speeches. speakerGroup = faction (sparse
    pre-2000s); nameOfHouse separates the two chambers into NTR sequences."""
    rows = []
    i = 0
    for fp in sorted(glob.glob(os.path.join(OUT, "JP/raw/*.jsonl.gz"))):
        with gzip.open(fp, "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                date, text = r.get("date"), r.get("speech")
                if not date or not text:
                    continue
                house = "SANGIIN" if "参議院" in (r.get("nameOfHouse") or "") else "SHUGIIN"
                pos = r.get("speakerPosition") or ""
                role = "Chairperson" if any(k in pos for k in ("議長", "委員長", "主査")) \
                    else "Regular"
                rows.append(dict(
                    ID=f"JP{house}_{date}.u{i}", Date=date[:10],
                    Meeting=r.get("nameOfMeeting"), Session=r.get("issue"),
                    Speaker_role=role, Speaker_party=r.get("speakerGroup") or "-",
                    Speaker_name=r.get("speaker"), Speaker_ID=r.get("speaker"),
                    Speaker_minister="Minister" if "大臣" in pos else "notMinister",
                    text=text))
                i += 1
    rows.sort(key=lambda r: (r["Date"], r["ID"].split(".u")[0],
                             int(r["ID"].rsplit(".u", 1)[1])))
    write_rows("JP", rows)

def za():
    """PMG hansard JSON pages -> speeches. Speaker turns look like
    'The CHAIRPERSON OF THE NCOP:', 'Mr M Q NDLOZI:', 'An HON MEMBER:'."""
    import html as htmllib
    turn = re.compile(r"^((?:The|An|A|Mr|Ms|Mrs|Miss|Dr|Prof|Adv|Rev|Nk|Nks|Nkskz|Mnu|Moh|Mme|Sec)\.?\s+[A-Z][A-Z0-9 .'()’-]{2,60}):\s*(.*)", re.S)
    tag = re.compile(r"<[^>]+>")
    rows = []
    i = 0
    for fp in sorted(glob.glob(os.path.join(OUT, "ZA/raw/hansard_p*.json"))):
        for rec in json.load(open(fp)).get("results", []):
            body, date = rec.get("body"), (rec.get("date") or "")[:10]
            if not body or not date:
                continue
            house = "NCOP" if "NCOP" in (rec.get("title") or "") or rec.get("house_id") == "2" \
                else "NA"
            speaker, buf = None, []
            paras = re.split(r"</p>", body)
            for p in paras:
                txt = htmllib.unescape(tag.sub(" ", p)).strip()
                txt = re.sub(r"\s+", " ", txt)
                if not txt:
                    continue
                m = turn.match(txt)
                if m:
                    if speaker and buf:
                        rows.append(dict(ID=f"ZA{house}_{date}.u{i}", Date=date,
                                         Meeting=rec.get("id"), Speaker_role=(
                                             "Chairperson" if "CHAIRPERSON" in speaker.upper()
                                             or "SPEAKER" in speaker.upper() else "Regular"),
                                         Speaker_name=speaker, text=" ".join(buf)))
                        i += 1
                    speaker, buf = m.group(1).strip(), [m.group(2).strip()]
                elif speaker:
                    buf.append(txt)
            if speaker and buf:
                rows.append(dict(ID=f"ZA{house}_{date}.u{i}", Date=date,
                                 Meeting=rec.get("id"), Speaker_role=(
                                     "Chairperson" if "CHAIRPERSON" in speaker.upper()
                                     or "SPEAKER" in speaker.upper() else "Regular"),
                                 Speaker_name=speaker, text=" ".join(buf)))
                i += 1
    rows.sort(key=lambda r: (r["Date"], r["ID"].split(".u")[0],
                             int(r["ID"].rsplit(".u", 1)[1])))
    write_rows("ZA", rows)

if __name__ == "__main__":
    code = sys.argv[1]
    if code == "TR50":
        tr50()
    elif code == "IL":
        il()
    elif code == "HK":
        hk()
    elif code == "GRDEEP":
        grdeep()
    elif code == "ZA":
        za()
    elif code == "JP":
        jp()
    elif code in PS_FILES:
        parlspeech(code)
    else:
        sys.exit("unknown code " + code)
