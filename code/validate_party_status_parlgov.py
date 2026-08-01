#!/usr/bin/env python3
"""Conservative external audit of ParlaMint power labels against ParlGov 2024."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import unicodedata
from datetime import date
from pathlib import Path

import pandas as pd


CODES = "AT BA BE BG CZ DK ES FI FR GB GR HR HU IT LV NL PL PT RS SI TR UA".split()
ALIASES = ("party_name_short", "party_name", "party_name_english", "party_name_ascii")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", str(value)).encode(
        "ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", value)


def variants(code: str, label: str) -> list[tuple[str, str]]:
    """Documented conservative variants; composites remain deliberately unmatched."""
    if ";" in label:
        return []
    result = [("exact_normalized", normalize(label))]
    if code == "PT" and label.upper().startswith("GP-"):
        result.append(("strip_PT_group_prefix", normalize(label[3:])))
    if code == "HU" and label.lower().endswith("-frakció"):
        result.append(("strip_HU_group_suffix", normalize(label[:-8])))
    return list(dict.fromkeys(result))


def cabinet_intervals(cabinets: pd.DataFrame) -> pd.DataFrame:
    starts = cabinets[["country_name_short", "cabinet_id", "start_date"]].drop_duplicates()
    starts["start_date"] = pd.to_datetime(starts.start_date)
    starts = starts.sort_values(["country_name_short", "start_date"])
    starts["end_date"] = starts.groupby("country_name_short").start_date.shift(-1)
    starts["end_date"] = starts.end_date.fillna(pd.Timestamp(date(2024, 12, 31)))
    return cabinets.merge(starts, on=["country_name_short", "cabinet_id", "start_date"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    database = root / "data/external/parlgov_2024/parlgov-stable.db"
    crosswalk = pd.read_csv(
        root / "data/derived/vdem_v16/comparative_crosswalk.csv").set_index("cc")
    connection = sqlite3.connect(database)
    parties = pd.read_sql("select * from view_party", connection)
    cabinets = pd.read_sql("select * from view_cabinet", connection)
    cabinets["start_date"] = pd.to_datetime(cabinets.start_date)
    cabinets["party_id"] = pd.to_numeric(cabinets.party_id, errors="coerce")
    cabinets["cabinet_party"] = pd.to_numeric(cabinets.cabinet_party, errors="coerce")
    cabinets = cabinet_intervals(cabinets)
    rows = []

    for code in CODES:
        iso3 = str(crosswalk.loc[code, "country_text_id"])
        available = parties[parties.country_name_short == iso3]
        alias_map: dict[str, set[int]] = {}
        for record in available.itertuples():
            for column in ALIASES:
                value = getattr(record, column)
                if pd.notna(value) and normalize(value):
                    alias_map.setdefault(normalize(value), set()).add(int(record.party_id))
        annual = pd.read_csv(
            root / f"results/speaker_identity/{code}_w36_h50_party_annual.tsv.gz",
            sep="\t")
        for record in annual.itertuples():
            methods, candidates = [], set()
            for method, value in variants(code, str(record.Speaker_party)):
                found = alias_map.get(value, set())
                if len(found) == 1:
                    methods.append(method)
                    candidates |= found
            matched = len(candidates) == 1
            party_id = next(iter(candidates)) if matched else None
            statuses: set[str] = set()
            if matched:
                beginning = pd.Timestamp(int(record.year), 1, 1)
                ending = pd.Timestamp(int(record.year) + 1, 1, 1)
                eligible = cabinets[
                    (cabinets.country_name_short == iso3) &
                    (cabinets.party_id == party_id) &
                    (cabinets.start_date < ending) &
                    (cabinets.end_date > beginning)]
                statuses = {"Coalition" if int(value) == 1 else "Opposition"
                            for value in eligible.cabinet_party.dropna()}
            rows.append({
                "cc": code, "iso3": iso3, "year": int(record.year),
                "Speaker_party": record.Speaker_party,
                "Party_status": record.Party_status,
                "n_speeches": int(record.n_speeches),
                "parlgov_party_id": party_id,
                "match_method": ";".join(sorted(set(methods))) if matched else "",
                "parlgov_statuses": ";".join(sorted(statuses)),
                "matched_unique_party": matched,
                "status_comparable": len(statuses) == 1,
                "status_agrees": len(statuses) == 1 and record.Party_status in statuses,
                "within_year_cabinet_transition": len(statuses) > 1,
            })
    audit = pd.DataFrame(rows)
    outdir = root / "data/derived/speaker_identity"
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "parlgov_party_status_audit.tsv"
    audit.to_csv(path, sep="\t", index=False)
    summary_rows = []
    for code, frame in audit.groupby("cc"):
        comparable = frame[frame.status_comparable]
        summary_rows.append({
            "cc": code, "party_year_rows": len(frame),
            "speech_weight": int(frame.n_speeches.sum()),
            "unique_match_speech_share": float(
                frame.loc[frame.matched_unique_party, "n_speeches"].sum() /
                max(1, frame.n_speeches.sum())),
            "comparable_speech_share": float(
                comparable.n_speeches.sum() / max(1, frame.n_speeches.sum())),
            "agreement_speech_share_among_comparable": float(
                comparable.loc[comparable.status_agrees, "n_speeches"].sum() /
                max(1, comparable.n_speeches.sum())),
            "disagreeing_rows": int((frame.status_comparable & ~frame.status_agrees).sum()),
        })
    summary_frame = pd.DataFrame(summary_rows)
    summary_path = outdir / "parlgov_party_status_summary.tsv"
    summary_frame.to_csv(summary_path, sep="\t", index=False)
    comparable = audit[audit.status_comparable]
    summary = {
        "schema": "allparl-parlgov-power-audit-v1",
        "source": {
            "title": "Parliaments and Governments Database: Release 2024",
            "doi": "10.7910/DVN/2VZ5ZC", "version": "1.0",
            "database_sha256": sha256(database),
        },
        "scope": "National systems only; exact normalized aliases plus two documented affix removals; composites not forced.",
        "speech_weighted_unique_match_share": float(
            audit.loc[audit.matched_unique_party, "n_speeches"].sum() /
            audit.n_speeches.sum()),
        "speech_weighted_comparable_share": float(
            comparable.n_speeches.sum() / audit.n_speeches.sum()),
        "speech_weighted_agreement_among_comparable": float(
            comparable.loc[comparable.status_agrees, "n_speeches"].sum() /
            max(1, comparable.n_speeches.sum())),
        "output_sha256": sha256(path), "summary_sha256": sha256(summary_path),
        "script_sha256": sha256(Path(__file__)),
    }
    (outdir / "PARLGOV_AUDIT.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(summary_frame.to_string(index=False))


if __name__ == "__main__":
    main()
