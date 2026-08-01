#!/usr/bin/env python3
"""Create or compare deterministic SHA-256 manifests for a directory tree.

Regular files are hashed by content.  Symbolic links are hashed as links (using
their target text), so this program never follows a link outside the requested
tree.  The manifest's tree digest excludes machine-specific root paths and
timestamps and can therefore certify a byte-identical mirror.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import hashlib
import io
import json
import os
import platform
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path


CHUNK = 8 * 1024 * 1024


def digest_path(item: tuple[str, str]) -> tuple[str, str, int, str]:
    root_text, rel = item
    path = Path(root_text) / rel
    if path.is_symlink():
        target = os.readlink(path)
        digest = hashlib.sha256(("SYMLINK\0" + target).encode("utf-8")).hexdigest()
        return rel, "symlink", len(os.fsencode(target)), digest
    if not path.is_file():
        raise ValueError(f"unsupported filesystem entry: {path}")
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(CHUNK), b""):
            size += len(block)
            h.update(block)
    return rel, "file", size, h.hexdigest()


def inventory(root: Path, includes: list[str] | None = None) -> list[str]:
    entries: list[str] = []
    starts = [root] if includes is None else [root / rel for rel in includes]
    for start in starts:
        try:
            start.relative_to(root)
        except ValueError as exc:
            raise ValueError(f"include escapes root: {start}") from exc
        if not start.exists() and not start.is_symlink():
            raise ValueError(f"included path does not exist: {start}")
        if start.is_symlink() or start.is_file():
            entries.append(start.relative_to(root).as_posix())
            continue
        for base, dirs, files in os.walk(start, followlinks=False):
            base_path = Path(base)
            linked_dirs = [name for name in dirs if (base_path / name).is_symlink()]
            dirs[:] = [name for name in dirs if name not in linked_dirs]
            for name in files + linked_dirs:
                entries.append((base_path / name).relative_to(root).as_posix())
    return sorted(entries)


def deterministic_gzip_text(path: Path):
    raw = path.open("wb")
    compressed = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0)
    text = io.TextIOWrapper(compressed, encoding="utf-8", newline="")
    return raw, compressed, text


def create_manifest(root: Path, output: Path, workers: int,
                    includes: list[str] | None = None) -> dict[str, object]:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"not a directory: {root}")
    if includes is not None:
        includes = sorted(set(includes))
        for rel in includes:
            candidate = Path(rel)
            if candidate.is_absolute() or ".." in candidate.parts:
                raise ValueError(f"include must be relative and cannot contain '..': {rel}")
    paths = inventory(root, includes)
    if len(paths) != len(set(paths)):
        raise ValueError("included paths overlap; manifest would contain duplicates")
    output.parent.mkdir(parents=True, exist_ok=True)
    tree = hashlib.sha256()
    total_bytes = 0
    raw, compressed, text = deterministic_gzip_text(output)
    try:
        text.write("path\ttype\tbytes\tsha256\n")
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
            rows = pool.map(digest_path, ((str(root), rel) for rel in paths), chunksize=8)
            for rel, kind, size, digest in rows:
                line = f"{rel}\t{kind}\t{size}\t{digest}\n"
                text.write(line)
                tree.update(line.encode("utf-8"))
                total_bytes += size
    finally:
        text.close()
        compressed.close()
        raw.close()
    return {
        "schema": "allparl-tree-manifest-v1",
        "root": str(root),
        "manifest": str(output.resolve()),
        "file_or_link_count": len(paths),
        "content_bytes": total_bytes,
        "included_paths": includes,
        "tree_sha256": tree.hexdigest(),
        "manifest_sha256": file_sha256(output),
        "workers": workers,
        "host": socket.gethostname(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "generated_utc": datetime.now(timezone.utc).isoformat(),
    }


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def compare_manifests(left: Path, right: Path) -> dict[str, object]:
    left_hash = file_sha256(left)
    right_hash = file_sha256(right)
    first_difference = None
    line_number = 0
    with gzip.open(left, "rt", encoding="utf-8", newline="") as a, gzip.open(
        right, "rt", encoding="utf-8", newline=""
    ) as b:
        while True:
            line_number += 1
            la, lb = a.readline(), b.readline()
            if la != lb:
                first_difference = {"line": line_number, "left": la.rstrip("\n"),
                                    "right": lb.rstrip("\n")}
                break
            if not la:
                break
    return {
        "status": "PASS" if first_difference is None else "FAIL",
        "left": str(left.resolve()),
        "right": str(right.resolve()),
        "left_manifest_sha256": left_hash,
        "right_manifest_sha256": right_hash,
        "first_difference": first_difference,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--root", type=Path, help="tree to hash")
    mode.add_argument("--compare", nargs=2, type=Path, metavar=("LEFT", "RIGHT"))
    parser.add_argument("--output", type=Path,
                        help=".tsv.gz manifest path (required with --root)")
    parser.add_argument("--metadata", type=Path,
                        help="optional JSON record for creation or comparison")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    parser.add_argument("--include-from", type=Path,
                        help="newline-delimited relative paths to include under --root")
    args = parser.parse_args()

    if args.root is not None:
        if args.output is None:
            parser.error("--output is required with --root")
        if args.workers < 1:
            parser.error("--workers must be positive")
        includes = None
        if args.include_from:
            includes = [line.strip() for line in
                        args.include_from.read_text(encoding="utf-8").splitlines()
                        if line.strip() and not line.lstrip().startswith("#")]
            if not includes:
                parser.error("--include-from contains no paths")
        record = create_manifest(args.root, args.output, args.workers, includes)
    else:
        if args.output is not None:
            parser.error("--output is not used with --compare")
        if args.include_from is not None:
            parser.error("--include-from is not used with --compare")
        record = compare_manifests(*args.compare)

    if args.metadata:
        args.metadata.parent.mkdir(parents=True, exist_ok=True)
        args.metadata.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    if record.get("status") == "FAIL":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
