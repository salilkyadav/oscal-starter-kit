#!/usr/bin/env python3
"""Validate or resolve this repository's OSCAL documents with oscal-cli."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SUFFIXES = {".json", ".yaml", ".yml"}


def run(args: list[str]) -> bool:
    print("+ oscal-cli " + " ".join(args), flush=True)
    return subprocess.run(["oscal-cli", "--no-color", *args], cwd=ROOT).returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["validate", "resolve"])
    args = parser.parse_args()

    if not shutil.which("oscal-cli"):
        print(
            "[ERROR] oscal-cli not found on PATH. See https://github.com/metaschema-framework/oscal-cli",
            file=sys.stderr,
        )
        return 2

    failed: list[str] = []
    total = 0

    def check(name: str, command: list[str]) -> bool:
        nonlocal total
        total += 1
        ok = run(command)
        if not ok:
            failed.append(name)
        return ok

    if args.action == "validate":
        files = [
            p.relative_to(ROOT).as_posix()
            for folder in ("examples", "templates")
            for p in sorted((ROOT / folder).rglob("*"))
            if p.is_file() and p.suffix.lower() in SUFFIXES
        ]
        for name in files:
            check(name, ["validate", name])
    else:
        output_dir = ROOT / "resolved"
        output_dir.mkdir(exist_ok=True)
        for profile in sorted((ROOT / "examples").rglob("*")):
            if not profile.is_file() or profile.suffix.lower() not in SUFFIXES:
                continue
            doc = yaml.safe_load(profile.read_text(encoding="utf-8"))
            if not isinstance(doc, dict) or "profile" not in doc:
                continue
            name = profile.relative_to(ROOT).as_posix()
            output = f"resolved/{profile.stem}.oscal-cli.json"
            if check(name, ["resolve-profile", "--to=JSON", "--overwrite", "--pretty-print", name, output]):
                check(output, ["validate", output])

    print(f"\noscal-cli: {total - len(failed)} passed, {len(failed)} failed")
    for name in failed:
        print(f"  [FAIL] {name}")
    return 1 if failed or total == 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
