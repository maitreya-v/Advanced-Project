"""Stage the runtime files for the existing Hugging Face Docker Space."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEPLOY = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / ".hf-space-dist"
RUNTIME_FILES = (
    ".streamlit/config.toml",
    "ADHD_Literature_Corpus_Batch1.xlsx",
    "clusters.json",
    "requirements.txt",
)
RUNTIME_DIRECTORIES = (
    "dashboard_graph_component",
    "dashboard_validation_popup",
    "dashboard_v2_viewport",
    "storytelling",
    "lib",
    "stories",
    "evaluation/stories",
)


def tracked_files() -> set[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True
    )
    return {Path(item.decode("utf-8")) for item in result.stdout.split(b"\0") if item}


def stage(output: Path) -> tuple[int, int]:
    output = output.resolve()
    if output != DEFAULT_OUTPUT.resolve():
        raise ValueError(f"Staging is limited to {DEFAULT_OUTPUT}")
    tracked = tracked_files()
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    copied: set[Path] = set()

    def add(source: Path) -> None:
        source = source.resolve()
        relative = source.relative_to(ROOT)
        if relative not in tracked or not source.is_file():
            raise FileNotFoundError(f"Required tracked deployment file is missing: {relative}")
        if relative not in copied:
            target = output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            copied.add(relative)

    for name in RUNTIME_FILES:
        add(ROOT / name)
    for source in ROOT.glob("*.py"):
        if source.name != "streamlit_year_age_graph_explorer.py":
            add(source)
    for directory in RUNTIME_DIRECTORIES:
        for relative in sorted(tracked):
            if relative.is_relative_to(directory):
                add(ROOT / relative)

    for folder in sorted(ROOT.glob("validation_*_age*")):
        report = folder / "edge_validation.json"
        if not report.exists():
            continue
        add(report)
        data = json.loads(report.read_text(encoding="utf-8"))
        metadata = data["metadata"]
        source = ROOT / f"{metadata['graph_year']}_{metadata['age']} yo.py"
        raw = source.read_bytes()
        normalized = raw.replace(b"\r\n", b"\n")
        hashes = {hashlib.sha256(value).hexdigest() for value in
                  (raw, normalized, normalized.replace(b"\n", b"\r\n"))}
        if metadata["graph_sha256"] not in hashes:
            raise ValueError(f"Stale validation report: {report.relative_to(ROOT)}")
        for reference in data["references"]:
            for key in ("local_pdf", "local_html"):
                if reference.get(key):
                    add(folder / reference[key])

    shutil.copy2(DEPLOY / "Dockerfile", output / "Dockerfile")
    shutil.copy2(DEPLOY / "README.space.md", output / "README.md")
    (output / "dashboard_validation_popup" / "references").mkdir(exist_ok=True)
    size = sum((output / path).stat().st_size for path in copied)
    return len(copied) + 2, size


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    count, size = stage(args.output)
    print(f"Staged {count} files ({size / 2**20:.1f} MiB) in {args.output}")
