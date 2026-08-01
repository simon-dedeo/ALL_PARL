#!/usr/bin/env python3
"""Fail-closed validator for the inventory-wide cognitive-timescale outputs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


EXPECTED = """AT BA BE BG CZ DK EE ES ES-CT ES-GA ES-PV FI FR GB GR GRDEEP
HK HR HU IL IS IT LV NL NO PL PSAT PSCZ PSDK PSES PSGB PSNL PSNZ PSSE PT RS
SE SI TR TR50 UA ZA""".split()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def local_input(root: Path, recorded: str) -> Path:
    path = Path(recorded)
    parts = path.parts
    for anchor in ("corpora", "results"):
        if anchor in parts:
            return root.joinpath(*parts[parts.index(anchor):])
    raise AssertionError(f"cannot localize input path: {recorded}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--outdir", default="results/comparative_cognition")
    parser.add_argument("--skip-input-hashes", action="store_true")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    outdir = root / args.outdir
    expected_script = sha256(root / "code/comparative_cognition.py")
    expected_ntr = sha256(root / "code/ntr.py")
    failures: list[str] = []
    total_speeches = total_years = 0

    for code in EXPECTED:
        try:
            stem = outdir / f"{code}_w36_h50"
            for suffix in (".json", ".tsv", "_annual.tsv"):
                require(Path(f"{stem}{suffix}").is_file(), f"missing {stem}{suffix}")
            manifest = json.loads(Path(f"{stem}.json").read_text())
            design = manifest["args"]
            require(design["code"] == code, f"{code}: wrong code")
            require((design["window"], design["minlen"], design["nperm"],
                     design["nperm_dayblocks"], design["seed"]) ==
                    (36, 50, 500, 250, 20260801), f"{code}: wrong design")
            require(manifest["script"]["sha256"] == expected_script,
                    f"{code}: script hash mismatch")
            require(manifest["dependencies"][0]["sha256"] == expected_ntr,
                    f"{code}: ntr.py hash mismatch")
            dataset = manifest["dataset"]
            if code == "GB":
                require(dataset["scope"] == "selected_group" and
                        dataset["target_group"] == "commons", f"{code}: not Commons")
            else:
                require(dataset["scope"] == "all_groups" and
                        dataset["target_group"] is None, f"{code}: not all groups")
            require(dataset["within_group_date_backsteps"] == 0,
                    f"{code}: date reversals")
            require(dataset["n_analysis"] >= 300, f"{code}: too few speeches")
            require(0 <= dataset["speech_permutable_share"] <= 1,
                    f"{code}: bad permutable share")

            global_row = pd.read_csv(f"{stem}.tsv", sep="\t")
            annual = pd.read_csv(f"{stem}_annual.tsv", sep="\t")
            require(len(global_row) == 1 and str(global_row.cc.iloc[0]) == code,
                    f"{code}: malformed global row")
            require(annual.period.astype(int).tolist() == dataset["report_years"],
                    f"{code}: annual year mismatch")
            frame = pd.concat([global_row, annual], ignore_index=True)
            valid = frame.gamma.notna()
            require(np.all(frame.loc[valid, "n_within"] == 500) and
                    np.all(frame.loc[valid, "n_day"] == 250),
                    f"{code}: incomplete valid permutations")
            require(np.all(frame.loc[~valid, "n_within"] == 0) and
                    np.all(frame.loc[~valid, "n_day"] == 0),
                    f"{code}: malformed complete-window-ineligible cell")
            analytic = ["gamma", "within_day_null_mean", "within_day_null_lo",
                        "within_day_null_hi", "within_day_premium",
                        "p_within_greater", "p_within_less", "day_null_mean",
                        "day_null_lo", "day_null_hi", "day_chronology_premium",
                        "p_day_greater", "p_day_less"]
            require(frame.loc[~valid, analytic].isna().all(axis=None),
                    f"{code}: partially populated ineligible annual cell")
            require(np.allclose(frame.within_day_premium,
                                frame.gamma - frame.within_day_null_mean,
                                equal_nan=True),
                    f"{code}: within premium identity")
            require(np.allclose(frame.day_chronology_premium,
                                frame.gamma - frame.day_null_mean,
                                equal_nan=True),
                    f"{code}: day premium identity")
            for column in ("p_within_greater", "p_within_less",
                           "p_day_greater", "p_day_less"):
                require(np.all((frame.loc[valid, column] > 0) &
                               (frame.loc[valid, column] <= 1)),
                        f"{code}: invalid {column}")
            if not args.skip_input_hashes:
                for item in manifest["inputs"]:
                    require("sha256" in item, f"{code}: unhashed input")
                    local = local_input(root, item["path"])
                    require(local.is_file(), f"{code}: missing local input {local}")
                    require(local.stat().st_size == item["size"],
                            f"{code}: input size mismatch {local}")
                    require(sha256(local) == item["sha256"],
                            f"{code}: input hash mismatch {local}")
            total_speeches += int(dataset["n_analysis"])
            total_years += int(annual.gamma.notna().sum())
        except Exception as error:
            failures.append(str(error))

    extra = sorted(path.name for path in outdir.glob("*_w36_h50.json")
                   if path.name.removesuffix("_w36_h50.json") not in EXPECTED)
    if extra:
        failures.append("unexpected manifests: " + ", ".join(extra))
    if failures:
        raise SystemExit("COMPARATIVE VALIDATION FAILED\n- " + "\n- ".join(failures))
    print(f"PASS: {len(EXPECTED)} corpora, {total_speeches:,} speeches, "
          f"{total_years:,} annual cells; scripts, designs, identities, and inputs verified")


if __name__ == "__main__":
    main()
