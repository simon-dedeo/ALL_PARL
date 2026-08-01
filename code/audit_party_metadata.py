#!/usr/bin/env python3
"""Inventory speaker, role, party, and status metadata for focal corpora."""
import argparse
import csv
import gzip
import json
import os
from collections import Counter
from datetime import datetime, timezone

csv.field_size_limit(10**9)
MISSING = {"", "-", "NA", "N/A", "nan", "None"}


def present(value):
    return str(value or "").strip() not in MISSING


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("codes", nargs="+")
    ap.add_argument("--base", default=os.path.expanduser("~/ALL_PARL"))
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    records = []
    for cc in args.codes:
        cdir = os.path.join(os.path.abspath(os.path.expanduser(args.base)), "corpora", cc)
        path = os.path.join(cdir, "analysis_metadata.tsv.gz")
        if not os.path.exists(path):
            path = os.path.join(cdir, "speeches.tsv.gz")
        if not os.path.exists(path):
            raise FileNotFoundError(f"no metadata source for {cc}: {path}")
        roles, statuses, parties = Counter(), Counter(), Counter()
        rows = speaker_rows = party_rows = status_rows = 0
        speaker_ids = set()
        with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f, delimiter="\t")
            for row in reader:
                rows += 1
                roles[row.get("Speaker_role", "-")] += 1
                status = row.get("Party_status", "-")
                party = row.get("Speaker_party", "-")
                speaker = row.get("Speaker_ID", "-")
                statuses[status] += 1
                parties[party] += 1
                if present(status): status_rows += 1
                if present(party): party_rows += 1
                if present(speaker):
                    speaker_rows += 1
                    speaker_ids.add(speaker)
        records.append({
            "cc": cc, "rows": rows,
            "metadata_source": os.path.relpath(path, os.path.abspath(os.path.expanduser(args.base))),
            "speaker_id_coverage": speaker_rows / max(1, rows),
            "unique_speaker_ids": len(speaker_ids),
            "party_coverage": party_rows / max(1, rows),
            "status_coverage": status_rows / max(1, rows),
            "roles": roles.most_common(), "party_status": statuses.most_common(),
            "top_parties": parties.most_common(20),
            "semantic_validation": "coverage inventory only; country-specific meaning requires source documentation",
        })
    record = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "records": records}
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")
    for x in records:
        print(x["cc"], f"speaker={x['speaker_id_coverage']:.3f}",
              f"party={x['party_coverage']:.3f}", f"status={x['status_coverage']:.3f}",
              x["party_status"][:5])


if __name__ == "__main__":
    main()
