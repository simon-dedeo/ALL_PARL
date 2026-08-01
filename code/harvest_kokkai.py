#!/usr/bin/env python3
"""Polite, resumable harvester for the Japanese National Diet Kokkai Kaigiroku API.

Fetches all speeches month by month (both chambers) into
corpora/JP/raw/YYYY-MM.jsonl.gz with fields: speechID, date, nameOfHouse,
nameOfMeeting, issue, speaker, speakerYomi, speakerGroup, speakerPosition,
speakerRole, speech. A .done marker per month makes reruns resume cleanly.
Rate: one request per SLEEP seconds (NDL asks for politeness).
"""
import gzip, json, os, sys, time, urllib.parse, urllib.request

BASE = "https://kokkai.ndl.go.jp/api/speech"
OUT = os.path.expanduser("~/ALL_PARL/corpora/JP/raw")
SLEEP = 2.0
FIELDS = ["speechID", "date", "nameOfHouse", "nameOfMeeting", "issue", "speaker",
          "speakerYomi", "speakerGroup", "speakerPosition", "speakerRole", "speech"]

def fetch(params, retries=5):
    url = BASE + "?" + urllib.parse.urlencode(params)
    for a in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            wait = 30 * (a + 1)
            print(f"  retry {a+1} after error: {e}; sleeping {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("giving up on " + url)

def month_range(y0=1947, m0=5):
    import datetime
    today = datetime.date.today()
    y, m = y0, m0
    while (y, m) <= (today.year, today.month):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1

def main():
    os.makedirs(OUT, exist_ok=True)
    for y, m in month_range():
        tag = f"{y:04d}-{m:02d}"
        done = os.path.join(OUT, tag + ".done")
        if os.path.exists(done):
            continue
        nxt_y, nxt_m = (y + 1, 1) if m == 12 else (y, m + 1)
        start, n_total = 1, None
        recs = []
        while True:
            data = fetch({"from": f"{tag}-01", "until": f"{nxt_y:04d}-{nxt_m:02d}-01",
                          "startRecord": start, "maximumRecords": 100,
                          "recordPacking": "json"})
            n_total = data.get("numberOfRecords", 0)
            for rec in data.get("speechRecord", []) or []:
                recs.append({k: rec.get(k) for k in FIELDS})
            nxt = data.get("nextRecordPosition")
            time.sleep(SLEEP)
            if not nxt:
                break
            start = nxt
        with gzip.open(os.path.join(OUT, tag + ".jsonl.gz"), "wt", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        open(done, "w").write(str(len(recs)))
        print(f"{tag}: {len(recs)} speeches (api total {n_total})", flush=True)

if __name__ == "__main__":
    main()
