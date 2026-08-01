#!/usr/bin/env python3
"""Derive Japanese chamber labels from validated processed speech IDs."""
import argparse
import hashlib
import json
import os
from collections import Counter
from datetime import datetime, timezone


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=os.path.expanduser("~/ALL_PARL/corpora/JP"))
    args = ap.parse_args()
    corpus = os.path.abspath(os.path.expanduser(args.corpus))
    source = os.path.join(corpus, "speech_ids.txt")
    output = os.path.join(corpus, "speech_groups.txt")
    partial = output + ".partial"
    counts = Counter()
    with open(source, encoding="utf-8") as src, \
            open(partial, "w", encoding="utf-8") as dst:
        for line in src:
            sid = line.rstrip("\n")
            if sid.startswith("JPSANGIIN_"):
                group = "SANGIIN"
            elif sid.startswith("JPSHUGIIN_"):
                group = "SHUGIIN"
            else:
                raise ValueError(f"unrecognized Japanese speech ID: {sid}")
            dst.write(group + "\n")
            counts[group] += 1
    os.replace(partial, output)
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "method": "ID prefix assigned by parse_secondary.py JP from nameOfHouse",
        "counts": dict(counts),
        "source": {"path": source, "sha256": sha256(source)},
        "output": {"path": output, "sha256": sha256(output)},
        "script": {"path": os.path.abspath(__file__), "sha256": sha256(__file__)},
    }
    with open(os.path.join(corpus, "speech_groups.provenance.json"),
              "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(manifest["counts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
