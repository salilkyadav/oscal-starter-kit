#!/usr/bin/env python3
r"""Validate OSCAL JSON and YAML documents against pinned NIST OSCAL JSON schemas.

Note: Official NIST OSCAL JSON schemas include Unicode property escapes (such as
\p{L} and \p{N}) in regex patterns. Python's standard 're' module does not support
\p{...}, so this validator extends Draft7Validator with the 'regex' engine.

Usage:
    python3 scripts/validate.py [path ...]
    python3 scripts/validate.py --schema-dir schemas/v1.2.3 examples templates
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import regex
import yaml
from jsonschema import Draft7Validator, FormatChecker, ValidationError, validators

PINNED_OSCAL_VERSION = "1.2.3"
DEFAULT_SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas" / f"v{PINNED_OSCAL_VERSION}"

ROOT_TO_SCHEMA: dict[str, str] = {
    "catalog": "oscal_catalog_schema.json",
    "profile": "oscal_profile_schema.json",
    "mapping-collection": "oscal_mapping_schema.json",
    "component-definition": "oscal_component_schema.json",
    "system-security-plan": "oscal_ssp_schema.json",
    "assessment-plan": "oscal_assessment-plan_schema.json",
    "assessment-results": "oscal_assessment-results_schema.json",
    "plan-of-action-and-milestones": "oscal_poam_schema.json",
}

SUPPORTED_SUFFIXES = {".json", ".yaml", ".yml"}


def _unicode_pattern(validator: Any, patrn: str, instance: Any, schema: Any) -> Any:
    if validator.is_type(instance, "string") and not regex.search(patrn, instance):
        yield ValidationError(f"{instance!r} does not match {patrn!r}")


OscalDraft7Validator = validators.extend(Draft7Validator, {"pattern": _unicode_pattern})


def load_document(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    return yaml.safe_load(text)


def detect_root_key(doc: Any) -> str | None:
    if not isinstance(doc, dict):
        return None
    for key in ROOT_TO_SCHEMA:
        if key in doc:
            return key
    return None


def collect_files(targets: list[Path]) -> tuple[list[Path], list[Path]]:
    """Return (files to validate, requested paths that do not exist)."""
    files: list[Path] = []
    missing: list[Path] = []
    for target in targets:
        if target.is_file():
            if target.suffix.lower() in SUPPORTED_SUFFIXES:
                files.append(target)
        elif target.is_dir():
            for p in sorted(target.rglob("*")):
                if p.is_file() and p.suffix.lower() in SUPPORTED_SUFFIXES:
                    files.append(p)
        else:
            print(f"[ERROR] Path not found: {target}", file=sys.stderr)
            missing.append(target)
    return files, missing


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate OSCAL JSON/YAML documents against pinned NIST OSCAL JSON schemas."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["examples", "templates"],
        help="Files or directories to validate (default: examples templates)",
    )
    parser.add_argument(
        "--schema-dir",
        type=Path,
        default=DEFAULT_SCHEMA_DIR,
        help=f"Directory containing OSCAL JSON schemas (default: {DEFAULT_SCHEMA_DIR})",
    )
    parser.add_argument(
        "--expected-version",
        default=PINNED_OSCAL_VERSION,
        help=f"Expected metadata.oscal-version value (default: {PINNED_OSCAL_VERSION})",
    )
    parser.add_argument(
        "--strict-version",
        action="store_true",
        help="Fail if metadata.oscal-version does not match --expected-version",
    )
    args = parser.parse_args()

    if not args.schema_dir.is_dir():
        print(
            f"[ERROR] Schema directory not found: {args.schema_dir}\n"
            f"Run './scripts/fetch_schemas.sh v{PINNED_OSCAL_VERSION}' first.",
            file=sys.stderr,
        )
        return 2

    repo_root = Path(__file__).resolve().parent.parent
    targets = [Path(p) for p in args.paths]
    files, missing = collect_files(targets)
    if missing:
        print(
            f"[ERROR] {len(missing)} requested path(s) not found; refusing to report success.",
            file=sys.stderr,
        )
        return 2
    if not files:
        print("[ERROR] No JSON/YAML files found to validate.", file=sys.stderr)
        return 2

    schema_validators: dict[str, Any] = {}
    passed = 0
    failed = 0

    for file_path in files:
        rel = file_path.resolve().relative_to(repo_root) if file_path.resolve().is_relative_to(repo_root) else file_path
        try:
            doc = load_document(file_path)
        except Exception as exc:
            print(f"[FAIL] {rel} — parse error: {exc}")
            failed += 1
            continue

        root_key = detect_root_key(doc)
        if root_key is None:
            print(f"[FAIL] {rel} — unrecognized OSCAL root key (expected one of {', '.join(ROOT_TO_SCHEMA)})")
            failed += 1
            continue

        if root_key not in schema_validators:
            schema_path = args.schema_dir / ROOT_TO_SCHEMA[root_key]
            if not schema_path.is_file():
                print(f"[FAIL] {rel} — missing schema {schema_path}")
                failed += 1
                continue
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            schema_validators[root_key] = OscalDraft7Validator(schema, format_checker=FormatChecker())

        errors = sorted(schema_validators[root_key].iter_errors(doc), key=lambda e: list(e.absolute_path))
        oscal_ver = doc.get(root_key, {}).get("metadata", {}).get("oscal-version")

        version_mismatch = args.strict_version and oscal_ver != args.expected_version
        if errors or version_mismatch:
            print(f"[FAIL] {rel} ({root_key})")
            if version_mismatch:
                print(f"       oscal-version={oscal_ver!r}, expected {args.expected_version!r}")
            for err in errors[:10]:
                loc = ".".join(str(p) for p in err.absolute_path) or "<root>"
                print(f"       at {loc}: {err.message}")
            if len(errors) > 10:
                print(f"       ... and {len(errors) - 10} more error(s)")
            failed += 1
        else:
            ver_note = f"v{oscal_ver}" if oscal_ver else "version?"
            print(f"[PASS] {rel} ({root_key}, {ver_note})")
            passed += 1

    print(f"\nSummary: {passed} passed, {failed} failed (schemas: {args.schema_dir.name})")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
