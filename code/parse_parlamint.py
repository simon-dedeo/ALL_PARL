#!/usr/bin/env python3
"""Parse a ParlaMint 5.0 plain-text corpus into a single chronological speech table.

Usage: parse_parlamint.py CC [--root DIR] [--out DIR]
Reads  {root}/ParlaMint-{CC}.txt/{year}/*.txt (+ -meta-en.tsv), joins text with
metadata, sorts chronologically (date, file, utterance number), writes
{out}/{CC}/speeches.tsv.gz and {out}/{CC}/summary.json.
"""
import argparse, csv, glob, gzip, json, os, re, sys
from collections import Counter, defaultdict

KEEP = ["ID", "Date", "Term", "Session", "Meeting", "Speaker_role", "Speaker_MP",
        "Speaker_minister", "Speaker_party", "Speaker_party_name", "Party_status",
        "Party_orientation", "Speaker_ID", "Speaker_name", "Speaker_gender", "Speaker_birth"]

def unum(uid):
    m = re.search(r"\.u(\d+)$", uid)
    return int(m.group(1)) if m else 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--root", default=os.path.expanduser("~/ALL_PARL/corpora/parlamint50"))
    ap.add_argument("--out", default=os.path.expanduser("~/ALL_PARL/corpora"))
    args = ap.parse_args()

    base = os.path.join(args.root, f"ParlaMint-{args.cc}.txt")
    if not os.path.isdir(base):
        sys.exit(f"missing {base}")
    rows = []
    meta_files = sorted(glob.glob(os.path.join(base, "*", "*-meta-en.tsv")))
    if not meta_files:  # some corpora may lack -en metadata
        meta_files = sorted(glob.glob(os.path.join(base, "*", "*-meta.tsv")))
    for mf in meta_files:
        txtf = re.sub(r"-meta(-en)?\.tsv$", ".txt", mf)
        if not os.path.exists(txtf):
            continue
        texts = {}
        with open(txtf, encoding="utf-8") as f:
            for line in f:
                parts = line.rstrip("\n").split("\t", 1)
                if len(parts) == 2:
                    texts[parts[0]] = parts[1]
        with open(mf, encoding="utf-8") as f:
            rdr = csv.DictReader(f, delimiter="\t")
            for r in rdr:
                t = texts.get(r["ID"], "")
                if not t.strip():
                    continue
                rows.append([r.get(k, "") for k in KEEP] + [t])
    # chronological order: date, then source file id, then utterance number
    rows.sort(key=lambda r: (r[1], r[0].rsplit(".u", 1)[0], unum(r[0])))

    outdir = os.path.join(args.out, args.cc)
    os.makedirs(outdir, exist_ok=True)
    with gzip.open(os.path.join(outdir, "speeches.tsv.gz"), "wt", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(KEEP + ["text"])
        w.writerows(rows)

    years = Counter(r[1][:4] for r in rows)
    parties = Counter(r[KEEP.index("Speaker_party")] for r in rows)
    status = Counter(r[KEEP.index("Party_status")] for r in rows)
    orient = Counter(r[KEEP.index("Party_orientation")] for r in rows)
    nspk = len(set(r[KEEP.index("Speaker_ID")] for r in rows))
    wc = sum(len(r[-1].split()) for r in rows)
    summary = dict(cc=args.cc, n_speeches=len(rows), n_speakers=nspk, n_words=wc,
                   date_min=rows[0][1], date_max=rows[-1][1],
                   speeches_per_year=dict(sorted(years.items())),
                   top_parties=dict(parties.most_common(25)),
                   party_status=dict(status), party_orientation=dict(orient))
    with open(os.path.join(outdir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
    print(f"{args.cc}: {len(rows)} speeches, {nspk} speakers, {wc/1e6:.1f}M words, "
          f"{rows[0][1]}..{rows[-1][1]}")

if __name__ == "__main__":
    main()
