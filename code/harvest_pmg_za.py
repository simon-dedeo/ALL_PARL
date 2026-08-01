#!/usr/bin/env python3
"""Harvest South Africa plenary Hansard from the PMG API (CC BY 3.0 ZA).

api.pmg.org.za/hansard/ is paginated JSON (50/page); each record's `body` holds
full-text HTML. Writes corpora/ZA/raw/hansard_pXXXX.json per page, resumable.
"""
import json, os, time, urllib.request

OUT = os.path.expanduser("~/ALL_PARL/corpora/ZA/raw")
BASE = "https://api.pmg.org.za/hansard/"
UA = {"User-Agent": "Mozilla/5.0 (research; CMU; sdedeo@andrew.cmu.edu)"}

def get(url, retries=5):
    for a in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            print(f"retry {a+1}: {e}", flush=True)
            time.sleep(20 * (a + 1))
    raise RuntimeError(url)

def main():
    os.makedirs(OUT, exist_ok=True)
    url, page = BASE, 0
    while url:
        fp = os.path.join(OUT, f"hansard_p{page:04d}.json")
        if os.path.exists(fp):
            with open(fp) as f:
                url = json.load(f).get("next")
            page += 1
            continue
        data = get(url)
        with open(fp, "w") as f:
            json.dump(data, f)
        print(f"page {page}: {len(data.get('results', []))} records", flush=True)
        url = data.get("next")
        page += 1
        time.sleep(1.5)
    print("ZA harvest complete", flush=True)

if __name__ == "__main__":
    main()
