#!/usr/bin/env python3
"""Audit how token thresholds and chamber selection change speech populations."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from itertools import zip_longest
from pathlib import Path


CODES = ("GRDEEP", "TR", "TR50", "ZA", "IL", "HK", "PL", "UA",
         "HU", "RS", "HR", "GB")
THRESHOLDS = (0, 20, 50, 100, 200)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()
    base = Path(args.base).resolve()
    outdir = Path(args.outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    inputs: dict[str, dict[str, str | int]] = {}

    for cc in CODES:
        cdir = base / "corpora" / cc
        docs_path = cdir / "documents.txt"
        ids_path = cdir / "speech_ids.txt"
        groups_path = cdir / "speech_groups.txt"
        counts = {h: Counter() for h in THRESHOLDS}
        n_docs = n_ids = n_groups = 0
        blank_ids = 0
        seen_ids: set[str] = set()
        with (docs_path.open(encoding="utf-8") as docs,
              ids_path.open(encoding="utf-8") as ids,
              groups_path.open(encoding="utf-8") as groups):
            for doc, speech_id, group in zip_longest(docs, ids, groups):
                if doc is None or speech_id is None or group is None:
                    raise ValueError(
                        f"{cc}: documents, speech IDs, and groups have different row counts")
                n_docs += 1
                n_ids += 1
                n_groups += 1
                fields = doc.split(" ", 2)
                if len(fields) < 2:
                    raise ValueError(f"{cc}: malformed document row {n_docs}")
                speech_id = speech_id.rstrip("\n")
                if not speech_id:
                    blank_ids += 1
                seen_ids.add(speech_id)
                length = int(fields[1])
                chamber = group.rstrip("\n")
                for h in THRESHOLDS:
                    if length >= h:
                        counts[h][chamber] += 1
        primary = "commons" if cc == "GB" else counts[50].most_common(1)[0][0]
        for chamber in sorted(counts[0]):
            record = {"cc": cc, "chamber": chamber,
                      "primary_chamber": chamber == primary}
            for h in THRESHOLDS:
                record[f"n_h{h}"] = counts[h][chamber]
            record["retention_h50"] = (counts[50][chamber] / counts[0][chamber]
                                       if counts[0][chamber] else None)
            record["retention_h200"] = (counts[200][chamber] / counts[0][chamber]
                                        if counts[0][chamber] else None)
            rows.append(record)
        inputs[cc] = {
            "documents_rows": n_docs, "speech_id_rows": n_ids,
            "speech_id_unique": len(seen_ids), "speech_id_blank": blank_ids,
            "groups_rows": n_groups,
            "documents_sha256": sha256(docs_path),
            "speech_ids_sha256": sha256(ids_path),
            "groups_sha256": sha256(groups_path),
        }
        if blank_ids or len(seen_ids) != n_ids:
            raise ValueError(
                f"{cc}: speech IDs are not complete and unique "
                f"({blank_ids} blank; {n_ids - len(seen_ids)} duplicate rows)")

    tsv = outdir / "speech_selection_by_chamber.tsv"
    fields = ("cc", "chamber", "primary_chamber", "n_h0", "n_h20", "n_h50",
              "n_h100", "n_h200", "retention_h50", "retention_h200")
    with tsv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t",
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    record = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "thresholds": THRESHOLDS,
        "uk_target": "commons",
        "interpretation": ("Retention is defined within chamber before chair removal; "
                           "each aligned input row is one uniquely identified speech; "
                           "windows operate on the retained speech sequence."),
        "inputs": inputs,
        "output_sha256": sha256(tsv),
        "script_sha256": sha256(Path(__file__)),
    }
    with (outdir / "speech_selection_provenance.json").open("w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
        f.write("\n")
    print(f"wrote {len(rows)} chamber rows to {tsv}")


if __name__ == "__main__":
    main()
