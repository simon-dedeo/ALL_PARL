#!/usr/bin/env python3
"""Fail-closed validation and freeze manifest for speaker-identity outputs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


CODES = "AT BA BE BG CZ DK ES ES-CT ES-GA ES-PV FI FR GB GR HR HU IT LV NL PL PT RS SI TR UA".split()
REMOTE_CODES = {"GB", "HR", "HU", "PL", "RS", "TR", "UA"}
METRICS = {
    "novelty_z", "resonance_z", "excess_resonance",
    "directed_to_coalition_z", "directed_to_opposition_z",
    "cross_direction", "innovation_reward_slope",
}
LEVELS = {"power", "party", "speaker", "minister", "orientation", "mp", "gender", "reward"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def read_table(path: Path) -> pd.DataFrame:
    try:
        return pd.read_csv(path, sep="\t")
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--nperm", type=int, default=200)
    parser.add_argument("--window", type=int, default=36)
    parser.add_argument("--minlen", type=int, default=50)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    outdir = root / "results/speaker_identity"
    expected_script = sha256(root / "code/speaker_identity.py")
    expected_ntr = sha256(root / "code/ntr.py")
    errors: list[str] = []
    frozen: list[Path] = []
    verified_inputs = 0
    remote_input_records = 0
    empty_optional_outputs = 0

    for code in CODES:
        stem = outdir / f"{code}_w{args.window}_h{args.minlen}"
        manifest_path = Path(f"{stem}.json")
        require(manifest_path.is_file(), f"{code}: missing manifest", errors)
        if not manifest_path.is_file():
            continue
        frozen.append(manifest_path)
        manifest = json.loads(manifest_path.read_text())
        design = manifest.get("args", {})
        require(manifest.get("schema") == "allparl-speaker-identity-v1",
                f"{code}: schema", errors)
        require(design.get("code") == code, f"{code}: manifest code", errors)
        require(design.get("window") == args.window, f"{code}: window", errors)
        require(design.get("minlen") == args.minlen, f"{code}: minlen", errors)
        require(design.get("nperm") == args.nperm, f"{code}: nperm", errors)
        require(design.get("hash_inputs") is True, f"{code}: unhashed inputs", errors)
        require(manifest.get("script_sha256") == expected_script,
                f"{code}: script hash", errors)
        require(manifest.get("dependency_sha256", {}).get("code/ntr.py") == expected_ntr,
                f"{code}: ntr hash", errors)
        require(set(manifest.get("outputs", {})) == LEVELS,
                f"{code}: output level set", errors)
        if code == "GB":
            require(manifest.get("population", {}).get("target_group") == "commons",
                    "GB: Commons override absent", errors)
        for relative, record in manifest.get("inputs", {}).items():
            require(len(record.get("sha256", "")) == 64,
                    f"{code}: missing input hash {relative}", errors)
            if code in REMOTE_CODES:
                remote_input_records += 1
                continue
            path = root / relative
            require(path.is_file(), f"{code}: missing local input {relative}", errors)
            if path.is_file():
                require(path.stat().st_size == record.get("size"),
                        f"{code}: input size {relative}", errors)
                require(sha256(path) == record.get("sha256"),
                        f"{code}: input hash {relative}", errors)
                verified_inputs += 1

        for level, relative in manifest.get("outputs", {}).items():
            path = root / relative
            require(path.is_file(), f"{code}: missing {level} output", errors)
            if not path.is_file():
                continue
            frozen.append(path)
            frame = read_table(path)
            if frame.empty and level in {"minister", "orientation", "mp", "gender"}:
                empty_optional_outputs += 1
                continue
            require(not frame.empty, f"{code}: unexpectedly empty {level}", errors)
            require(set(frame.get("cc", [])) <= {code},
                    f"{code}: foreign cc in {level}", errors)
            if level in {"power", "reward"} and not frame.empty:
                require(set(frame.Party_status) <= {"Coalition", "Opposition"},
                        f"{code}: invalid power label in {level}", errors)
            if level == "reward" and not frame.empty:
                lhs = frame["innovation_reward_slope_sequence_excess"]
                rhs = frame["innovation_reward_slope"] - frame["innovation_reward_slope_null"]
                require(np.allclose(lhs, rhs, equal_nan=True, atol=1e-10),
                        f"{code}: reward null identity", errors)
                require(frame.nperm.eq(args.nperm).all(),
                        f"{code}: reward replicate count", errors)
            elif not frame.empty:
                for metric in METRICS - {"cross_direction", "innovation_reward_slope"}:
                    needed = {metric, metric + "_null", metric + "_sequence_excess", metric + "_n"}
                    require(needed <= set(frame.columns),
                            f"{code}: missing {metric} columns in {level}", errors)

        gaps_path = root / manifest.get("gap_output", "")
        require(gaps_path.is_file(), f"{code}: missing gap output", errors)
        if gaps_path.is_file():
            frozen.append(gaps_path)
            gaps = read_table(gaps_path)
            require(set(gaps.metric) == METRICS, f"{code}: gap metric set", errors)
            require(gaps.metric.is_unique, f"{code}: duplicate gap metric", errors)
            require(gaps.nperm.eq(args.nperm).all(), f"{code}: gap replicate count", errors)
            require(np.allclose(
                gaps.sequence_excess,
                gaps.opposition_minus_coalition - gaps.null_mean,
                equal_nan=True, atol=1e-10), f"{code}: gap null identity", errors)
            require(gaps.p_greater.between(0, 1).all() and gaps.p_less.between(0, 1).all(),
                    f"{code}: invalid permutation p", errors)

    if errors:
        raise SystemExit("VALIDATION FAILED\n" + "\n".join(f"- {e}" for e in errors))

    frozen.extend([
        root / "code/speaker_identity.py",
        root / "code/test_speaker_identity.py",
        root / "code/ntr.py",
    ])
    frozen = sorted(set(frozen), key=lambda path: str(path.relative_to(root)))
    records = [{
        "path": str(path.relative_to(root)), "bytes": path.stat().st_size,
        "sha256": sha256(path),
    } for path in frozen]
    freeze_path = outdir / "PRODUCTION_FILES.tsv"
    pd.DataFrame(records).to_csv(freeze_path, sep="\t", index=False)
    summary = {
        "schema": "allparl-speaker-identity-validation-v1",
        "corpora": CODES,
        "corpus_count": len(CODES),
        "design": {"window": args.window, "minlen": args.minlen, "nperm": args.nperm},
        "execution": {
            "local_mac": sorted(set(CODES) - REMOTE_CODES),
            "akdeniz_niced_single_core": ["GB"],
            "orchard_slurm": sorted(REMOTE_CODES - {"GB"}),
        },
        "verified_local_input_files": verified_inputs,
        "remote_input_hash_records": remote_input_records,
        "empty_optional_outputs": empty_optional_outputs,
        "frozen_files": len(records),
        "freeze_manifest": str(freeze_path.relative_to(root)),
        "freeze_manifest_sha256": sha256(freeze_path),
        "status": "PASS",
    }
    summary_path = outdir / "VALIDATION.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
