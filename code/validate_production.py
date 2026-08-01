#!/usr/bin/env python3
"""Fail-closed validation and freeze manifest for ALL_PARL production outputs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path


CODES = ("GRDEEP", "TR", "TR50", "ZA", "IL", "HK", "PL", "UA",
         "HU", "RS", "HR", "GB")
LONG_CODES = ("GRDEEP", "TR50", "IL", "HK", "UA", "RS")
SPECS = ((36, 50), (12, 50), (72, 50), (36, 20), (36, 100), (36, 200))
FROZEN_SCRIPT = "b7c5d757d31dbf7bef8e0fe63308923938bc69a9c140547ce284bd067a740be8"
CHAMBER_OVERRIDE_SCRIPT = "9d57312c2cebc43a981bba44b152f797d15dd286890329a3a00188d975d66654"
YEARLY_SCRIPT = "21c761d8e1d70c050a9ccde3a25790a590ef2c1e45e9589cb849f08a07cb1ea0"
COMPOSITION_SCRIPT = "c42b5a84f9d622838bebd837978d73ff902d3f62356e50c3a684cd1b9dadafe6"
SELECTION_SCRIPT = "2948ea2c22a2ec0edf662f43827448ec7010f961e16c6d224adbd1ea87bf50ff"
ROBUST_DEPENDENCIES = {
    "code/ntr.py": "fcfaf58039452ed6de26c140f138c9ea95ba9d485d0ec163afaa6e723b0ad9c0",
    "code/era_harmonized.py": "f9dbfe94c0d8a3607aab174967ab5aad0104ececa18c2ab15b0d775156f8e57d",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def validate_robust(stem: Path, cc: str, w: int, h: int, blocklen: int,
                    nperm: int, nday: int, nboot: int, errors: list[str]) -> dict:
    paths = {ext: Path(f"{stem}{ext}") for ext in (".json", ".tsv", "_contrasts.tsv")}
    for path in paths.values():
        require(path.is_file(), f"missing {path}", errors)
    if not all(path.is_file() for path in paths.values()):
        return {}
    rec = load_json(paths[".json"])
    args = rec.get("args", {})
    expected_args = {"cc": cc, "w": w, "minlen": h, "blocklen": blocklen,
                     "nperm": nperm, "nperm_dayblocks": nday, "nboot": nboot,
                     "seed": 20260801, "hash_inputs": True}
    for key, value in expected_args.items():
        require(args.get(key) == value,
                f"{paths['.json'].name}: args.{key}={args.get(key)!r}, expected {value!r}",
                errors)
    chamber_override = cc == "GB" and blocklen == 720
    expected_script = CHAMBER_OVERRIDE_SCRIPT if chamber_override else FROZEN_SCRIPT
    require(rec.get("script", {}).get("sha256") == expected_script,
            f"{paths['.json'].name}: unexpected robust script hash", errors)
    if cc == "GB":
        require(args.get("chamber") == "commons",
                f"{paths['.json'].name}: every UK specification must explicitly target Commons", errors)
    dataset = rec.get("dataset", {})
    require(dataset.get("date_backsteps") == 0,
            f"{paths['.json'].name}: date_backsteps is not zero", errors)
    require(dataset.get("missing_date_count") == 0,
            f"{paths['.json'].name}: missing dates", errors)
    require(len(rec.get("inputs", [])) == 5,
            f"{paths['.json'].name}: expected five hashed inputs", errors)
    for item in rec.get("inputs", []):
        require(bool(item.get("sha256")) and len(item["sha256"]) == 64,
                f"{paths['.json'].name}: malformed input hash", errors)
    era_rows = rows(paths[".tsv"])
    contrast_rows = rows(paths["_contrasts.tsv"])
    require(bool(era_rows), f"{paths['.tsv'].name}: no era rows", errors)
    require(len({(r.get("cc"), r.get("era")) for r in era_rows}) == len(era_rows),
            f"{paths['.tsv'].name}: duplicate era rows", errors)
    require(all(r.get("cc") == cc for r in era_rows),
            f"{paths['.tsv'].name}: wrong corpus code", errors)
    finite_fields = ("gamma_all_full", "gamma_nonchair_full",
                     "gamma_nonchair_local", "null_mean_nonchair_full",
                     "excess_full", "null_dayblocks_mean", "excess_dayblocks",
                     "boot_lo_local", "boot_hi_local")
    for row in era_rows:
        for field in finite_fields:
            try:
                value = float(row[field])
            except (KeyError, TypeError, ValueError):
                value = math.nan
            require(math.isfinite(value),
                    f"{paths['.tsv'].name}: nonfinite {field} in {row.get('era')}", errors)
        for field, value in (("n_perm", nperm), ("n_boot", nboot),
                             ("n_perm_dayblocks", nday)):
            require(int(row.get(field, -1)) == value,
                    f"{paths['.tsv'].name}: {field} mismatch in {row.get('era')}", errors)
    expected_pairs = len(era_rows) * (len(era_rows) - 1) // 2
    require(len(contrast_rows) == expected_pairs,
            f"{paths['_contrasts.tsv'].name}: {len(contrast_rows)} contrasts, expected {expected_pairs}",
            errors)
    return {item["path"]: item["sha256"] for item in rec.get("inputs", [])}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default="results/derived/production_validation.json")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    errors: list[str] = []
    warnings: list[str] = []
    signatures: dict[str, dict[str, str]] = {}
    main_chambers: dict[str, str] = {}

    for relpath, expected_hash in ROBUST_DEPENDENCIES.items():
        path = root / relpath
        require(path.is_file(), f"missing robust dependency {path}", errors)
        if path.is_file():
            require(sha256(path) == expected_hash,
                    f"{relpath}: dependency hash differs from ORCHARD execution copy",
                    errors)

    rdir = root / "results" / "production_v3"
    for cc in CODES:
        for w, h in SPECS:
            stem = rdir / f"{cc}_w{w}_h{h}"
            sig = validate_robust(stem, cc, w, h, 720, 1000, 500, 500, errors)
            if sig:
                if cc in signatures:
                    require(sig == signatures[cc], f"{cc}: input hashes vary across specifications", errors)
                else:
                    signatures[cc] = sig
            jpath = Path(f"{stem}.json")
            if jpath.is_file():
                main = str(load_json(jpath).get("dataset", {}).get("main"))
                if cc in main_chambers:
                    if main != main_chambers[cc]:
                        errors.append(f"{cc}: largest chamber changes from "
                                      f"{main_chambers[cc]!r} to {main!r} at w={w}, h={h}")
                else:
                    main_chambers[cc] = main

    for blocklen in (180, 2880):
        bdir = root / "results" / f"production_v3_b{blocklen}"
        for cc in LONG_CODES:
            sig = validate_robust(bdir / f"{cc}_w36_h50", cc, 36, 50,
                                  blocklen, 100, 100, 500, errors)
            if sig and cc in signatures:
                require(sig == signatures[cc],
                        f"{cc}: input hashes vary at block length {blocklen}", errors)

    ydir = root / "results" / "yearly_production"
    for cc in LONG_CODES:
        stem = ydir / f"{cc}_yearly_w36_h50"
        for ext in (".json", ".tsv"):
            require(Path(f"{stem}{ext}").is_file(), f"missing {stem}{ext}", errors)
        if Path(f"{stem}.json").is_file():
            rec = load_json(Path(f"{stem}.json"))
            a = rec.get("args", {})
            for key, value in {"cc": cc, "w": 36, "minlen": 50,
                               "nperm": 250, "seed": 20260801}.items():
                require(a.get(key) == value,
                        f"{stem.name}.json: args.{key} mismatch", errors)
            require(rec.get("dataset", {}).get("date_backsteps") == 0,
                    f"{stem.name}.json: date backsteps", errors)
            require(rec.get("script_sha256") == YEARLY_SCRIPT,
                    f"{stem.name}.json: unexpected yearly script hash", errors)
            require(len(rec.get("input_sha256", {})) == 5,
                    f"{stem.name}.json: expected five annual input hashes", errors)

    cdir = root / "results" / "composition_production"
    for cc in CODES:
        for ext in (".json", ".tsv"):
            path = cdir / f"{cc}_w36_h50_composition{ext}"
            require(path.is_file(), f"missing {path}", errors)
        cjson = cdir / f"{cc}_w36_h50_composition.json"
        if cjson.is_file():
            rec = load_json(cjson)
            require(rec.get("script_sha256") == COMPOSITION_SCRIPT,
                    f"{cjson.name}: unexpected composition script hash", errors)
            require(rec.get("args", {}).get("cc") == cc,
                    f"{cjson.name}: corpus code mismatch", errors)
            require(len(rec.get("inputs", {})) == 5,
                    f"{cjson.name}: expected five composition input hashes", errors)

    sdir = root / "data" / "derived" / "selection"
    stsv = sdir / "speech_selection_by_chamber.tsv"
    sjson = sdir / "speech_selection_provenance.json"
    require(stsv.is_file(), f"missing {stsv}", errors)
    require(sjson.is_file(), f"missing {sjson}", errors)
    if stsv.is_file() and sjson.is_file():
        rec = load_json(sjson)
        require(rec.get("script_sha256") == SELECTION_SCRIPT,
                "selection audit script hash mismatch", errors)
        require(rec.get("uk_target") == "commons",
                "selection audit does not target Commons", errors)
        require(rec.get("output_sha256") == sha256(stsv),
                "selection audit output hash mismatch", errors)
        require(len(rec.get("inputs", {})) == len(CODES),
                "selection audit does not cover all focal corpora", errors)
        for cc, item in rec.get("inputs", {}).items():
            n = item.get("documents_rows")
            require(n == item.get("speech_id_rows") == item.get("groups_rows"),
                    f"{cc}: document/ID/chamber rows are not one-to-one", errors)
            require(n == item.get("speech_id_unique") and item.get("speech_id_blank") == 0,
                    f"{cc}: speech IDs are not complete and unique", errors)
            require(len(item.get("speech_ids_sha256", "")) == 64,
                    f"{cc}: missing speech-ID input hash", errors)

    included_dirs = (rdir, root / "results" / "production_v3_b180",
                     root / "results" / "production_v3_b2880", ydir, cdir, sdir)
    files = sorted(p for d in included_dirs if d.exists() for p in d.iterdir()
                   if p.is_file())
    manifest_path = root / "results" / "derived" / "production_file_manifest.tsv"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(("path", "bytes", "sha256"))
        for path in files:
            out.writerow((path.relative_to(root), path.stat().st_size, sha256(path)))

    record = {"status": "PASS" if not errors else "FAIL",
              "robust_script_sha256": FROZEN_SCRIPT,
              "chamber_override_script_sha256": CHAMBER_OVERRIDE_SCRIPT,
              "yearly_script_sha256": YEARLY_SCRIPT,
              "composition_script_sha256": COMPOSITION_SCRIPT,
              "selection_script_sha256": SELECTION_SCRIPT,
              "robust_dependency_sha256": ROBUST_DEPENDENCIES,
              "corpora": len(CODES), "primary_specs": len(CODES) * len(SPECS),
              "block_specs": len(LONG_CODES) * 2,
              "annual_series": len(LONG_CODES),
              "composition_corpora": len(CODES), "manifest_files": len(files),
              "warnings": warnings, "errors": errors}
    outpath = root / args.out
    outpath.parent.mkdir(parents=True, exist_ok=True)
    with outpath.open("w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
        f.write("\n")
    print(json.dumps(record, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
