#!/usr/bin/env python3
"""Create a compact, provenance-recorded metadata extract for remote analysis.

The extract preserves identifiers, temporal ordering fields, role, speaker, and
party fields while omitting speech text.  It is intended for staging alongside
documents, speech IDs, chamber groups, and topic mixtures on compute clusters.
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
from datetime import datetime, timezone

csv.field_size_limit(10**9)


COLUMNS = [
    "ID", "Date", "Term", "Session", "Meeting", "Speaker_role",
    "Speaker_ID", "Speaker_name", "Speaker_party", "Speaker_party_name",
    "Party_status",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--base", default=os.environ.get(
        "ALLPARL_BASE", os.path.expanduser("~/ALL_PARL")))
    args = ap.parse_args()
    cdir = os.path.join(os.path.abspath(os.path.expanduser(args.base)),
                        "corpora", args.cc)
    source = os.path.join(cdir, "speeches.tsv.gz")
    output = os.path.join(cdir, "analysis_metadata.tsv.gz")
    manifest = os.path.join(cdir, "analysis_metadata.provenance.json")

    rows = 0
    with gzip.open(source, "rt", encoding="utf-8", newline="") as src, \
            gzip.open(output, "wt", encoding="utf-8", newline="") as dst:
        reader = csv.DictReader(src, delimiter="\t")
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing required columns: {missing}")
        writer = csv.DictWriter(dst, fieldnames=COLUMNS, delimiter="\t",
                                lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in reader:
            writer.writerow({c: row.get(c, "-") for c in COLUMNS})
            rows += 1

    record = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "cc": args.cc,
        "columns": COLUMNS,
        "rows": rows,
        "source": {"path": source, "size": os.path.getsize(source),
                   "sha256": sha256(source)},
        "output": {"path": output, "size": os.path.getsize(output),
                   "sha256": sha256(output)},
        "script": {"path": os.path.abspath(__file__),
                   "sha256": sha256(os.path.abspath(__file__))},
    }
    with open(manifest, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{args.cc}: wrote {rows} rows to {output}")


if __name__ == "__main__":
    main()
