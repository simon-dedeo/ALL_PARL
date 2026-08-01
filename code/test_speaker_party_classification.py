#!/usr/bin/env python3
"""Fail-closed invariants for the frozen speaker/party-continuity crosswalk."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/derived/speaker_identity/speaker_party_classification.tsv.gz"
MANIFEST = ROOT / "data/derived/speaker_identity/SPEAKER_PARTY_CLASSIFICATION_MANIFEST.json"
ESTIMATES = ROOT / "data/derived/speaker_identity/switcher_estimates.tsv"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    manifest = json.loads(MANIFEST.read_text())
    assert manifest["status"] == "PASS"
    assert manifest["output_sha256"] == sha256(DATA)

    frame = pd.read_csv(DATA, sep="\t")
    assert not frame.duplicated(["cc", "speaker_key"]).any()
    expected = {
        "stable_party": lambda value: value == 1,
        "multiple_parties": lambda value: value >= 2,
        "missing_party": lambda value: value == 0,
    }
    for label, rule in expected.items():
        values = frame.loc[
            frame.party_classification == label, "n_observed_parties"]
        assert len(values) > 0
        assert values.map(rule).all()

    estimates = pd.read_csv(ESTIMATES, sep="\t")
    novelty = estimates[estimates.metric == "novelty_z"].set_index("level")
    all_speakers = int(novelty.loc["speaker", "n_switchers"])
    stable = int(novelty.loc["speaker_stable_party", "n_switchers"])
    multiple = int(novelty.loc["speaker_multiple_parties", "n_switchers"])
    assert all_speakers == stable + multiple
    print(
        "PASS: party-continuity classes are exhaustive for role-switching "
        f"speakers ({stable} stable + {multiple} multiple = {all_speakers})"
    )


if __name__ == "__main__":
    main()
