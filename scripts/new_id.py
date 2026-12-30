#!/usr/bin/env python3
"""Generate OSCAL-compliant UUIDs (v4 or deterministic v5) and RFC 3339 UTC timestamps.

Examples:
    python3 scripts/new_id.py                 # 1 UUIDv4 + current UTC timestamp
    python3 scripts/new_id.py -n 5            # 5 UUIDv4 values + timestamp
    python3 scripts/new_id.py --name "ssp-1"  # deterministic UUIDv5
    python3 scripts/new_id.py --init-from templates/ssp.template.json -o my-ssp.json

Behavior of --init-from:
    Every UUID in the source file is replaced with a fresh UUIDv4, and the same
    old UUID is always replaced by the same new UUID, so references inside the
    file stay consistent.

    By default, a UUID that also appears in another OSCAL document under
    examples/ or templates/ (or in a document named with --keep-refs-from) is
    treated as a cross-document reference and is kept unchanged. This matters
    when the source is a linked example: for instance, the SSP defines component
    UUIDs that the component definition, assessment plan and assessment results
    also use, and the POA&M reuses observation and risk UUIDs from the
    assessment results. Pass --regenerate-all to replace every UUID, which is
    the right choice for the standalone templates (their placeholder UUIDs are
    not shared with any other file, so both modes behave the same on them).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC_SUFFIXES = {".json", ".yaml", ".yml"}
UUID_ANY_RE = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[45][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}",
    re.IGNORECASE,
)
UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[45][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def utc_now_rfc3339() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def uuids_in_file(path: Path) -> set[str]:
    """Return the lowercase UUIDs that appear anywhere in a text document."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set()
    return {m.lower() for m in UUID_ANY_RE.findall(text)}


def find_shared_uuids(source: Path, output: Path, extra: list[Path]) -> tuple[set[str], list[Path]]:
    """Find UUIDs in the source that also appear in other OSCAL documents.

    Other documents are the JSON/YAML files under examples/ and templates/, plus any
    files or directories given with --keep-refs-from. The source and output files are
    never compared with themselves.
    """
    skip = {source.resolve(), output.resolve()}
    candidates: list[Path] = []
    for folder in (ROOT / "examples", ROOT / "templates"):
        if folder.is_dir():
            candidates.extend(p for p in sorted(folder.rglob("*")) if p.is_file() and p.suffix.lower() in DOC_SUFFIXES)
    for item in extra:
        if item.is_dir():
            candidates.extend(p for p in sorted(item.rglob("*")) if p.is_file() and p.suffix.lower() in DOC_SUFFIXES)
        elif item.is_file():
            candidates.append(item)
        else:
            raise FileNotFoundError(f"--keep-refs-from path not found: {item}")

    source_uuids = uuids_in_file(source)
    shared: set[str] = set()
    scanned: list[Path] = []
    seen: set[Path] = set()
    for cand in candidates:
        resolved = cand.resolve()
        if resolved in skip or resolved in seen:
            continue
        seen.add(resolved)
        scanned.append(cand)
        shared |= source_uuids & uuids_in_file(cand)
    return shared, scanned


def rewrite_uuids_and_timestamps(
    obj: object, now: str, mapping: dict[str, str], preserved: set[str] | None = None
) -> object:
    """Replace every UUID string consistently (preserving internal cross-references) and update timestamps.

    UUIDs in ``preserved`` (lowercase) are cross-document references and are left unchanged.
    """
    preserved = preserved or set()
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in ("last-modified", "published") and isinstance(v, str):
                out[k] = now
            else:
                out[k] = rewrite_uuids_and_timestamps(v, now, mapping, preserved)
        return out
    if isinstance(obj, list):
        return [rewrite_uuids_and_timestamps(item, now, mapping, preserved) for item in obj]
    if isinstance(obj, str) and UUID_RE.match(obj):
        if obj.lower() in preserved:
            return obj
        if obj not in mapping:
            mapping[obj] = str(uuid.uuid4())
        return mapping[obj]
    return obj


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate OSCAL UUIDs and RFC 3339 timestamps.")
    parser.add_argument("-n", "--count", type=int, default=1, help="Number of UUIDv4 values to print (default: 1)")
    parser.add_argument("--name", help="Generate a deterministic UUIDv5 from this name (DNS namespace)")
    parser.add_argument("--init-from", type=Path, help="Copy a template JSON file with fresh UUIDs and timestamp")
    parser.add_argument("-o", "--output", type=Path, help="Output path when using --init-from")
    parser.add_argument(
        "--keep-refs-from",
        type=Path,
        action="append",
        default=[],
        metavar="PATH",
        help=(
            "With --init-from, also treat UUIDs found in this file or directory as cross-document "
            "references to keep (repeatable). examples/ and templates/ are always checked."
        ),
    )
    parser.add_argument(
        "--regenerate-all",
        action="store_true",
        help="With --init-from, replace every UUID, including ones shared with other documents",
    )
    args = parser.parse_args()

    if (args.keep_refs_from or args.regenerate_all) and not args.init_from:
        parser.error("--keep-refs-from and --regenerate-all require --init-from")

    now = utc_now_rfc3339()

    if args.init_from:
        if not args.output:
            parser.error("--output is required with --init-from")
        if args.keep_refs_from and args.regenerate_all:
            parser.error("--keep-refs-from cannot be combined with --regenerate-all")
        doc = json.loads(args.init_from.read_text(encoding="utf-8"))
        mapping: dict[str, str] = {}
        preserved: set[str] = set()
        if not args.regenerate_all:
            try:
                preserved, _ = find_shared_uuids(args.init_from, args.output, args.keep_refs_from)
            except FileNotFoundError as exc:
                print(f"[ERROR] {exc}", file=sys.stderr)
                return 2
        updated = rewrite_uuids_and_timestamps(doc, now, mapping, preserved)
        # Keep a local SSP profile reference valid when the template is copied elsewhere.
        if isinstance(updated, dict):
            ssp = updated.get("system-security-plan")
            imported = ssp.get("import-profile") if isinstance(ssp, dict) else None
            href = imported.get("href") if isinstance(imported, dict) else None
            if isinstance(href, str) and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", href) and not href.startswith(("#", "/")):
                source = (args.init_from.resolve().parent / href).resolve()
                if source.is_file():
                    imported["href"] = Path(os.path.relpath(source, args.output.resolve().parent)).as_posix()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(updated, indent=2) + "\n", encoding="utf-8")
        kept = f", {len(preserved)} cross-document UUID(s) kept" if not args.regenerate_all else ""
        print(f"[OK] Created {args.output} ({len(mapping)} UUID(s) regenerated{kept}, last-modified={now})")
        for u in sorted(preserved):
            print(f"     kept {u} (also used by another document)")
        return 0

    print(f"timestamp: {now}")
    if args.name:
        print(f"uuid (v5): {uuid.uuid5(uuid.NAMESPACE_DNS, args.name)}")
    else:
        for i in range(args.count):
            prefix = f"uuid[{i + 1}]" if args.count > 1 else "uuid (v4)"
            print(f"{prefix}: {uuid.uuid4()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
