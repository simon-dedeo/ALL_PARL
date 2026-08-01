#!/usr/bin/env python3
"""Validate and summarize window/recipient-count robustness runs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from synthesize_speaker_identity import bootstrap


CODES = "AT BA BE BG CZ DK ES ES-CT ES-GA ES-PV FI FR GB GR HU IT LV NL PL PT RS SI TR UA".split()
DESIGNS = (
    ("baseline_w36_m3", "results/speaker_identity", 36, 3, 200),
    ("window_12", "results/speaker_identity_robust", 12, 3, 100),
    ("window_72", "results/speaker_identity_robust", 72, 3, 100),
    ("minimum_recipient_2", "results/speaker_identity_robust_m2", 36, 2, 100),
    ("minimum_recipient_5", "results/speaker_identity_robust_m5", 36, 5, 100),
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    root = Path(".").resolve()
    expected_script = sha256(root / "code/speaker_identity.py")
    frames, inputs = [], []
    for design, directory, window, target, nperm in DESIGNS:
        for code in CODES:
            stem = root / directory / f"{code}_w{window}_h50"
            manifest_path = Path(f"{stem}.json")
            gap_path = Path(f"{stem}_gaps.tsv")
            if not manifest_path.is_file() or not gap_path.is_file():
                raise FileNotFoundError(f"missing {design} {code}")
            manifest = json.loads(manifest_path.read_text())
            args = manifest["args"]
            checks = {
                "script": manifest["script_sha256"] == expected_script,
                "code": args["code"] == code, "window": args["window"] == window,
                "target": args["minimum_target"] == target,
                "nperm": args["nperm"] == nperm, "hash_inputs": args["hash_inputs"],
            }
            if not all(checks.values()):
                raise ValueError(f"invalid {design} {code}: {checks}")
            frame = pd.read_csv(gap_path, sep="\t")
            if not frame.nperm.eq(nperm).all():
                raise ValueError(f"replicate count {design} {code}")
            frame["design"] = design
            frames.append(frame)
            inputs.extend((manifest_path, gap_path))
    systems = pd.concat(frames, ignore_index=True)
    baseline = systems[systems.design == "baseline_w36_m3"].set_index(
        ["cc", "metric"]).sequence_excess
    rows = []
    for number, ((design, metric), frame) in enumerate(
            systems.groupby(["design", "metric"])):
        values = frame.sequence_excess.to_numpy()
        lo, hi = bootstrap(values, np.median,
                           np.random.default_rng(20260802 + number))
        matched_baseline = baseline.reindex(
            pd.MultiIndex.from_frame(frame[["cc", "metric"]])).to_numpy()
        correlation = stats.spearmanr(values, matched_baseline).statistic
        rows.append({
            "design": design, "metric": metric, "n_systems": len(values),
            "median_sequence_excess": float(np.median(values)),
            "median_ci_lo": lo, "median_ci_hi": hi,
            "positive_systems": int((values > 0).sum()),
            "sign_test_p": stats.binomtest(int((values > 0).sum()), len(values), .5).pvalue,
            "spearman_with_baseline": correlation,
        })
    summary = pd.DataFrame(rows)
    outdir = root / "data/derived/speaker_identity"
    systems_path = outdir / "robustness_systems.tsv"
    summary_path = outdir / "robustness_summary.tsv"
    systems.to_csv(systems_path, sep="\t", index=False)
    summary.to_csv(summary_path, sep="\t", index=False)
    manifest = {
        "schema": "allparl-speaker-identity-robustness-v1",
        "designs": [item[0] for item in DESIGNS], "corpora": CODES,
        "executed_cells": len(DESIGNS) * len(CODES),
        "script_sha256": sha256(Path(__file__)),
        "inputs": {str(path.relative_to(root)): sha256(path) for path in inputs},
        "outputs": {str(systems_path.relative_to(root)): sha256(systems_path),
                    str(summary_path.relative_to(root)): sha256(summary_path)},
        "status": "PASS",
    }
    (outdir / "ROBUSTNESS_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
