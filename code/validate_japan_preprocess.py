#!/usr/bin/env python3
"""Validate the order-preserving Japanese preprocessing expansion.

The check is intentionally streaming except for the processed ID/date mapping,
which permits an exhaustive subset and date-alignment check against the parsed
source.  It records content hashes for every modeled file and raw monthly
archive so the result can serve as a provenance manifest.
"""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import os
import re
from datetime import datetime, timezone

csv.field_size_limit(10**9)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file_record(path):
    return {"path": os.path.abspath(path), "size": os.path.getsize(path),
            "sha256": sha256(path)}


def read_metadata(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            key, value = line.rstrip("\n").split("=", 1)
            out[key] = value
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=os.path.expanduser("~/ALL_PARL/corpora/JP"))
    ap.add_argument("--repo", default=os.path.expanduser("~/ALL_PARL"))
    ap.add_argument("--executed-script-sha", required=True)
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    corpus = os.path.abspath(os.path.expanduser(args.corpus))
    repo = os.path.abspath(os.path.expanduser(args.repo))
    output = args.output or os.path.join(corpus, "preprocess_validation.json")
    paths = {name: os.path.join(corpus, name) for name in
             ("speeches.tsv.gz", "summary.json", "documents.txt", "speech_ids.txt",
              "speech_dates.txt", "vocab.txt", "metadata.txt")}
    for path in paths.values():
        if not os.path.exists(path):
            raise FileNotFoundError(path)

    metadata = read_metadata(paths["metadata.txt"])
    vocab_n = sum(1 for _ in open(paths["vocab.txt"], encoding="utf-8"))
    processed_dates = {}
    duplicate_ids = 0
    invalid_docs = 0
    invalid_dates = 0
    date_backsteps = 0
    prior_date = ""
    n_processed = 0
    with open(paths["documents.txt"], encoding="utf-8") as fd, \
            open(paths["speech_ids.txt"], encoding="utf-8") as fi, \
            open(paths["speech_dates.txt"], encoding="utf-8") as ft:
        for doc, sid, date in itertools.zip_longest(fd, fi, ft):
            if doc is None or sid is None or date is None:
                raise ValueError("documents, IDs, and dates have unequal line counts")
            n_processed += 1
            sid, date = sid.rstrip("\n"), date.rstrip("\n")
            if sid in processed_dates:
                duplicate_ids += 1
            else:
                processed_dates[sid] = date
            if not DATE.match(date):
                invalid_dates += 1
            elif prior_date and date < prior_date:
                date_backsteps += 1
            if DATE.match(date):
                prior_date = date
            parts = doc.split()
            try:
                year, declared = int(parts[0]), int(parts[1])
                token_ids = [int(x) for x in parts[2:]]
                if (declared != len(token_ids) or declared < 5 or
                        year != int(date[:4]) or
                        any(x < 0 or x >= vocab_n for x in token_ids)):
                    invalid_docs += 1
            except (ValueError, IndexError):
                invalid_docs += 1

    raw_rows = 0
    raw_min, raw_max = None, None
    raw_duplicate_ids = 0
    raw_seen = set()
    processed_date_mismatches = 0
    found_processed = 0
    with gzip.open(paths["speeches.tsv.gz"], "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            raw_rows += 1
            sid, date = row["ID"], row["Date"][:10]
            if sid in raw_seen:
                raw_duplicate_ids += 1
            else:
                raw_seen.add(sid)
            raw_min = date if raw_min is None or date < raw_min else raw_min
            raw_max = date if raw_max is None or date > raw_max else raw_max
            expected = processed_dates.pop(sid, None)
            if expected is not None:
                found_processed += 1
                if expected != date:
                    processed_date_mismatches += 1

    raw_dir = os.path.join(corpus, "raw")
    raw_archives = []
    for name in sorted(os.listdir(raw_dir)):
        if name.endswith(".jsonl.gz"):
            raw_archives.append(file_record(os.path.join(raw_dir, name)))
    with open(paths["summary.json"], encoding="utf-8") as f:
        summary = json.load(f)
    checks = {
        "line_counts_equal": True,
        "processed_count_matches_metadata": n_processed == int(metadata["num_documents"]),
        "vocab_count_matches_metadata": vocab_n == int(metadata["vocab_size"]),
        "raw_count_matches_summary": raw_rows == int(summary["n_speeches"]),
        "all_processed_ids_found_in_raw": not processed_dates,
        "processed_dates_match_raw": processed_date_mismatches == 0,
        "processed_ids_unique": duplicate_ids == 0,
        "raw_ids_unique": raw_duplicate_ids == 0,
        "documents_valid": invalid_docs == 0,
        "dates_valid": invalid_dates == 0,
        "dates_monotonic": date_backsteps == 0,
        "raw_range_matches_summary": (raw_min == summary["date_min"] and
                                      raw_max == summary["date_max"]),
        "monthly_archive_count": len(raw_archives) == 214,
    }
    record = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "counts": {"raw_rows": raw_rows, "processed_rows": n_processed,
                   "found_processed": found_processed, "vocab": vocab_n,
                   "raw_archives": len(raw_archives), "duplicate_ids": duplicate_ids,
                   "raw_duplicate_ids": raw_duplicate_ids,
                   "invalid_documents": invalid_docs, "invalid_dates": invalid_dates,
                   "date_backsteps": date_backsteps,
                   "processed_date_mismatches": processed_date_mismatches,
                   "processed_ids_missing_from_raw": len(processed_dates)},
        "date_range": {"min": raw_min, "max": raw_max},
        "preprocess_script_sha256_executed": args.executed_script_sha,
        "validator": file_record(__file__),
        "parser": file_record(os.path.join(repo, "code", "parse_secondary.py")),
        "files": {name: file_record(path) for name, path in paths.items()},
        "raw_archives": raw_archives,
    }
    with open(output, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps({"status": record["status"], **record["counts"],
                      **record["date_range"]}, ensure_ascii=False))
    print(f"wrote {output}")
    if record["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
