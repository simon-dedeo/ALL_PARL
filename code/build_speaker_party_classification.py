#!/usr/bin/env python3
"""Classify speaker identifiers by observed party continuity.

The production speaker-year files intentionally omit party to keep actor and
party aggregations separate.  This script reconstructs a frozen, provenance-
checked speaker-to-party crosswalk from the exact selected transcript
population.  A ``stable_party`` speaker has exactly one nonmissing party code
across every retained speech in the corpus; ``multiple_parties`` means two or
more observed codes and may reflect a real switch, merger, or coding change.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CODES = "AT BA BE BG CZ DK ES ES-CT ES-GA ES-PV FI FR GB GR HU IT LV NL PL PT RS SI TR UA".split()
MISSING = {"", "-", "NA", "N/A", "nan", "None"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def usable(series: pd.Series) -> pd.Series:
    return ~series.fillna("").astype(str).str.strip().isin(MISSING)


def classify(code: str) -> tuple[pd.DataFrame, dict[str, object]]:
    manifest_path = ROOT / f"results/speaker_identity/{code}_w36_h50.json"
    manifest = json.loads(manifest_path.read_text())
    corpus = ROOT / "corpora" / code
    lengths_path = corpus / "documents.txt"
    ids_path = corpus / "speech_ids.txt"
    groups_path = corpus / "speech_groups.txt"
    metadata_path = ROOT / manifest["population"]["metadata_source"]

    lengths = np.asarray([int(line.split(" ", 2)[1]) for line in lengths_path.open()])
    ids = np.asarray([line.rstrip("\n") for line in ids_path.open()])
    groups = np.asarray([line.rstrip("\n") for line in groups_path.open()])
    columns = [
        "ID", "Date", "Speaker_role", "Speaker_ID", "Speaker_name",
        "Speaker_party", "Speaker_party_name",
    ]
    metadata = pd.read_csv(
        metadata_path, sep="\t", dtype=str, quoting=csv.QUOTE_NONE, usecols=columns,
    ).set_index("ID").reindex(ids)
    if not (len(lengths) == len(ids) == len(groups) == len(metadata)):
        raise ValueError(f"{code}: source arrays do not align")
    dates = metadata.Date.fillna("").str[:10]
    selected = (
        (lengths >= 50)
        & dates.str.match(r"^\d{4}-\d{2}-\d{2}$").to_numpy()
        & metadata.Speaker_role.ne("Chairperson").to_numpy()
    )
    target = manifest["population"].get("target_group")
    if target is not None:
        selected &= groups == target
    metadata = metadata.loc[selected].copy()
    if len(metadata) != manifest["population"]["n_selected"]:
        raise ValueError(f"{code}: selected population differs from production")

    speaker_id = metadata.Speaker_ID.fillna("").astype(str).str.strip()
    speaker_name = metadata.Speaker_name.fillna("").astype(str).str.strip()
    metadata["speaker_key"] = speaker_id.where(~speaker_id.isin(MISSING), speaker_name)
    party_id = metadata.Speaker_party.fillna("").astype(str).str.strip()
    party_name = metadata.Speaker_party_name.fillna("").astype(str).str.strip()
    metadata["party_key"] = party_id.where(~party_id.isin(MISSING), party_name)
    metadata = metadata.loc[usable(metadata.speaker_key)].copy()

    rows: list[dict[str, object]] = []
    for speaker, frame in metadata.groupby("speaker_key", sort=True):
        parties = sorted(frame.loc[usable(frame.party_key), "party_key"].unique())
        n_parties = len(parties)
        classification = (
            "stable_party" if n_parties == 1 else
            "multiple_parties" if n_parties > 1 else "missing_party"
        )
        rows.append({
            "cc": code,
            "speaker_key": speaker,
            "party_classification": classification,
            "n_observed_parties": n_parties,
            "party_keys_json": json.dumps(parties, ensure_ascii=False),
            "n_selected_speeches": len(frame),
            "first_year": int(frame.Date.str[:4].min()),
            "last_year": int(frame.Date.str[:4].max()),
        })
    result = pd.DataFrame(rows)
    if result.duplicated(["cc", "speaker_key"]).any():
        raise ValueError(f"{code}: duplicate speaker classification")
    provenance = {
        "production_manifest": str(manifest_path.relative_to(ROOT)),
        "production_manifest_sha256": sha256(manifest_path),
        "metadata_source": str(metadata_path.relative_to(ROOT)),
        "metadata_source_record": manifest["inputs"].get(
            str(metadata_path.relative_to(ROOT))),
        "documents_source_record": manifest["inputs"].get(
            str(lengths_path.relative_to(ROOT))),
        "ids_source_record": manifest["inputs"].get(str(ids_path.relative_to(ROOT))),
        "groups_source_record": manifest["inputs"].get(str(groups_path.relative_to(ROOT))),
        "n_selected": int(selected.sum()),
        "n_classified_speakers": len(result),
    }
    return result, provenance


def main() -> None:
    frames, provenance = [], {}
    for code in CODES:
        frame, record = classify(code)
        frames.append(frame)
        provenance[code] = record
        counts = frame.party_classification.value_counts().to_dict()
        print(code, len(frame), counts, flush=True)
    result = pd.concat(frames, ignore_index=True)
    output = ROOT / "data/derived/speaker_identity/speaker_party_classification.tsv.gz"
    result.to_csv(
        output, sep="\t", index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    manifest = {
        "schema": "allparl-speaker-party-classification-v1",
        "definition": {
            "stable_party": "exactly one nonmissing party identifier across all selected speeches",
            "multiple_parties": "two or more identifiers; may be switching, merger, or metadata change",
            "missing_party": "no nonmissing party identifier",
        },
        "selection": "production w=36, h=50 population; window does not affect selection",
        "corpora": CODES,
        "provenance": provenance,
        "output": str(output.relative_to(ROOT)),
        "output_sha256": sha256(output),
        "script_sha256": sha256(Path(__file__)),
        "status": "PASS",
    }
    target = ROOT / "data/derived/speaker_identity/SPEAKER_PARTY_CLASSIFICATION_MANIFEST.json"
    target.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
