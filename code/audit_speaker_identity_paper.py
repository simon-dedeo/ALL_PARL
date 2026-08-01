#!/usr/bin/env python3
"""Fail closed on the compiled speaker-identity paper and freeze its hashes."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "output/pdf/speaker_identity.pdf"
TEX = ROOT / "output/speaker_identity/speaker_identity.tex"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    extracted = subprocess.run(
        ["pdftotext", "-layout", str(PDF), "-"],
        check=True, capture_output=True, text=True,
    ).stdout
    pages = extracted.rstrip("\f\n").split("\f")
    joined = "\n".join(pages)
    source = TEX.read_text()
    abstract_match = re.search(
        r"\\begin\{abstract\}(.*?)\\end\{abstract\}", source, flags=re.S,
    )
    if not abstract_match:
        raise ValueError("cannot isolate abstract in source")
    abstract = abstract_match.group(1)
    macros_text = (ROOT / "output/speaker_identity/tables/results_macros.tex").read_text()
    macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^{}]*)\}", macros_text))
    for name, value in macros.items():
        abstract = abstract.replace(f"\\{name}{{}}", value)
    abstract = re.sub(r"\\(?:emph|textbf)\{([^{}]*)\}", r"\1", abstract)
    abstract = abstract.replace(r"\%", "%").replace("--", "-")
    abstract = re.sub(r"\\[A-Za-z]+", " ", abstract).replace("{", " ").replace("}", " ")
    abstract_words = re.findall(r"\b[A-Za-z0-9]+(?:[’'-][A-Za-z0-9]+)*\b", abstract)
    reference_pages = [i + 1 for i, text in enumerate(pages) if re.search(r"\bReferences\b", text)]
    if not reference_pages:
        raise ValueError("compiled PDF has no References heading")
    first_reference_page = min(reference_pages)
    main_pages = first_reference_page - 1
    forbidden = [token for token in ("TODO", "PLACEHOLDER", "Claude", "??") if token in joined]
    source_forbidden = [token for token in ("TODO", "PLACEHOLDER", "Claude") if token in TEX.read_text()]
    log_path = ROOT / "output/speaker_identity/speaker_identity.log"
    log_problems: list[str] = []
    if log_path.is_file():
        log = log_path.read_text(errors="replace")
        log_problems = re.findall(r"^(?:!|.*(?:Undefined control sequence|LaTeX Error|Overfull \\[hv]box).*)$", log, re.M)
    checks = {
        "abstract_under_250": len(abstract_words) < 250,
        "main_text_at_most_10_pages": main_pages <= 10,
        "no_forbidden_pdf_tokens": not forbidden,
        "no_forbidden_source_tokens": not source_forbidden,
        "no_latex_errors_or_overfull_boxes": not log_problems,
    }
    if not all(checks.values()):
        raise ValueError(f"paper audit failed: {checks}; log={log_problems[:5]}")
    inputs = [
        TEX,
        ROOT / "output/speaker_identity/tables/results_macros.tex",
        ROOT / "output/speaker_identity/tables/main_results.tex",
        ROOT / "output/speaker_identity/tables/robustness_results.tex",
        ROOT / "output/speaker_identity/figures/figure1_system_forest.pdf",
        ROOT / "output/speaker_identity/figures/figure2_switchers_time.pdf",
        ROOT / "output/speaker_identity/figures/appendix_democracy_diagnostics.pdf",
        ROOT / "data/derived/speaker_identity/MANIFEST.json",
        ROOT / "data/derived/speaker_identity/ROBUSTNESS_MANIFEST.json",
        ROOT / "results/speaker_identity/VALIDATION.json",
        ROOT / "notes/SPEAKER_IDENTITY_CLAIM_AUDIT.md",
    ]
    output = {
        "schema": "allparl-speaker-identity-paper-audit-v1",
        "checks": checks,
        "abstract_words": len(abstract_words),
        "pdf_pages": len(pages),
        "main_text_pages": main_pages,
        "references_begin_page": first_reference_page,
        "inputs": {str(path.relative_to(ROOT)): sha256(path) for path in inputs},
        "pdf_sha256": sha256(PDF),
        "audit_script_sha256": sha256(Path(__file__)),
        "status": "PASS",
    }
    target = ROOT / "output/speaker_identity/PAPER_AUDIT.json"
    target.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
