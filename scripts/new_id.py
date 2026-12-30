#!/usr/bin/env python3
"""Generate OSCAL-compliant UUIDs (v4 or deterministic v5) and RFC 3339 UTC timestamps.

Examples:
    python3 scripts/new_id.py                 # 1 UUIDv4 + current UTC timestamp
    python3 scripts/new_id.py -n 5            # 5 UUIDv4 values + timestamp
    python3 scripts/new_id.py --name "ssp-1"  # deterministic UUIDv5
    python3 scripts/new_id.py --init-from templates/ssp.template.json -o my-ssp.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import uuid
from pathlib import Path

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[45][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def utc_now_rfc3339() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rewrite_uuids_and_timestamps(obj: object, now: str, mapping: dict[str, str]) -> object:
    """Replace every UUID string consistently (preserving internal cross-references) and update timestamps."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in ("last-modified", "published") and isinstance(v, str):
                out[k] = now
            else:
                out[k] = rewrite_uuids_and_timestamps(v, now, mapping)
        return out
    if isinstance(obj, list):
        return [rewrite_uuids_and_timestamps(item, now, mapping) for item in obj]
    if isinstance(obj, str) and UUID_RE.match(obj):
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
    args = parser.parse_args()

    now = utc_now_rfc3339()

    if args.init_from:
        if not args.output:
            parser.error("--output is required with --init-from")
        doc = json.loads(args.init_from.read_text(encoding="utf-8"))
        mapping: dict[str, str] = {}
        updated = rewrite_uuids_and_timestamps(doc, now, mapping)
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
        print(f"[OK] Created {args.output} ({len(mapping)} UUID(s) regenerated, last-modified={now})")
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
