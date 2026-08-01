#!/usr/bin/env python3
"""Freeze ParlaMint temporal coverage for the paper's appendix."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "data/derived/speaker_identity"
PRIMARY = "AT BA BE BG CZ DK ES ES-CT ES-GA ES-PV FI FR GB GR HU IT LV NL PL PT RS SI TR UA".split()
SYSTEM_NAMES = {
    "AT": "Austria", "BA": "Bosnia and Herzegovina", "BE": "Belgium",
    "BG": "Bulgaria", "CZ": "Czechia", "DK": "Denmark", "ES": "Spain",
    "ES-CT": "Catalonia", "ES-GA": "Galicia", "ES-PV": "Basque Country",
    "FI": "Finland", "FR": "France", "GB": "United Kingdom (Commons)",
    "GR": "Greece", "HU": "Hungary", "IT": "Italy", "LV": "Latvia",
    "NL": "Netherlands", "PL": "Poland", "PT": "Portugal", "RS": "Serbia",
    "SI": "Slovenia", "TR": "Turkey", "UA": "Ukraine",
}
def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parsed_inventory() -> dict[str, dict[str, object]]:
    pattern = re.compile(
        r"^\| (?P<code>[A-Z0-9-]+) \| (?P<n>[0-9]+) \| "
        r"(?P<start>\d{4}-\d{2}-\d{2}) \| (?P<end>\d{4}-\d{2}-\d{2}) \|"
    )
    rows: dict[str, dict[str, object]] = {}
    for line in (ROOT / "MANIFEST.md").read_text().splitlines():
        match = pattern.match(line)
        if not match:
            continue
        record = {
            "corpus_code": match.group("code"),
            "n_speeches_inventory": int(match.group("n")),
            "start_date": match.group("start"),
            "end_date": match.group("end"),
        }
        # If an inventory ever contains multiple parses, retain the largest
        # standard-format corpus deterministically.
        previous = rows.get(record["corpus_code"])
        if previous is None or record["n_speeches_inventory"] > previous["n_speeches_inventory"]:
            rows[record["corpus_code"]] = record
    return rows


def main() -> None:
    inventory = parsed_inventory()
    missing = sorted(set(PRIMARY) - set(inventory))
    if missing:
        raise ValueError(f"coverage inventory is missing corpora: {missing}")

    rows: list[dict[str, object]] = []
    for code in PRIMARY:
        rows.append({
            "system": code,
            "system_name": SYSTEM_NAMES[code],
            **inventory[code],
            "source_family": "ParlaMint 5.0",
            "source_name": f"ParlaMint-{code}",
            "analysis_use": "Analyzed in paper",
        })
    frame = pd.DataFrame(rows).sort_values(
        ["system", "analysis_use", "corpus_code"], kind="stable",
    )
    if set(frame.loc[frame.analysis_use == "Analyzed in paper", "system"]) != set(PRIMARY):
        raise ValueError("primary coverage does not match the paper's 24 systems")
    if (pd.to_datetime(frame.start_date) > pd.to_datetime(frame.end_date)).any():
        raise ValueError("coverage start occurs after end")

    OUTDIR.mkdir(parents=True, exist_ok=True)
    output = OUTDIR / "corpus_coverage.tsv"
    frame.to_csv(output, sep="\t", index=False)
    manifest = {
        "schema": "allparl-speaker-identity-coverage-v2",
        "coverage_definition": (
            "Earliest and latest dated rows in the parsed standard-format corpus inventory; "
            "these are access ranges, not continuous-observation or exact estimation ranges."
        ),
        "source": "ParlaMint 5.0; all 24 systems analyzed in the paper",
        "source_record": "CLARIN.SI handle 11356/2004; Erjavec et al. (2025)",
        "primary_systems": PRIMARY,
        "inputs": {
            "MANIFEST.md": sha256(ROOT / "MANIFEST.md"),
            "PROVENANCE.md": sha256(ROOT / "PROVENANCE.md"),
        },
        "output": str(output.relative_to(ROOT)),
        "output_rows": len(frame),
        "output_sha256": sha256(output),
        "script_sha256": sha256(Path(__file__)),
        "status": "PASS",
    }
    target = OUTDIR / "CORPUS_COVERAGE_MANIFEST.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n")
    print(frame.to_string(index=False))


if __name__ == "__main__":
    main()
