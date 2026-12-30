#!/usr/bin/env python3
"""Minimal educational OSCAL Profile Resolver.

Demonstrates how an OSCAL Profile selects controls from an imported Catalog,
applies parameter settings (modify.set-parameters) and control alterations
(modify.alters), and emits a schema-valid resolved OSCAL Catalog.

Note: For production profile resolution with full OSCAL specification coverage
(chained profiles, complex merge/group rules, XPath/Metapath), use NIST oscal-cli
or compliance-trestle.

Usage:
    python3 scripts/resolve_profile.py \
        examples/02-profile/custom-profile.json \
        --output resolved/custom-resolved-catalog.json
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import sys
import uuid
from pathlib import Path
from typing import Any


def index_controls(catalog: dict[str, Any]) -> dict[str, tuple[dict[str, Any], str | None]]:
    """Return {control_id: (control_obj, group_id)} for top-level and grouped controls."""
    found: dict[str, tuple[dict[str, Any], str | None]] = {}

    def walk_controls(controls: list[dict[str, Any]], group_id: str | None) -> None:
        for ctrl in controls:
            cid = ctrl.get("id")
            if cid:
                found[cid] = (ctrl, group_id)
            if "controls" in ctrl:
                walk_controls(ctrl["controls"], group_id)

    walk_controls(catalog.get("controls", []), None)
    for grp in catalog.get("groups", []):
        walk_controls(grp.get("controls", []), grp.get("id"))
    return found


def apply_set_parameters(control: dict[str, Any], set_params: dict[str, dict[str, Any]]) -> None:
    for param in control.get("params", []):
        pid = param.get("id")
        if pid in set_params:
            sp = set_params[pid]
            if "values" in sp:
                param["values"] = copy.deepcopy(sp["values"])
            if "label" in sp:
                param["label"] = sp["label"]
            if "props" in sp:
                param.setdefault("props", []).extend(copy.deepcopy(sp["props"]))


def apply_alters(control: dict[str, Any], alters: list[dict[str, Any]]) -> None:
    cid = control.get("id")
    for alter in alters:
        if alter.get("control-id") != cid:
            continue
        for add in alter.get("adds", []):
            if "parts" in add:
                control.setdefault("parts", []).extend(copy.deepcopy(add["parts"]))
            if "props" in add:
                control.setdefault("props", []).extend(copy.deepcopy(add["props"]))
            if "links" in add:
                control.setdefault("links", []).extend(copy.deepcopy(add["links"]))


def resolve_back_matter_href(profile: dict[str, Any], fragment: str) -> str:
    """Resolve a '#<resource-uuid>' profile import to the resource's first rlink href."""
    resource_uuid = fragment[1:]
    for resource in profile.get("back-matter", {}).get("resources", []):
        if resource.get("uuid") == resource_uuid:
            for rlink in resource.get("rlinks", []):
                if rlink.get("href"):
                    return rlink["href"]
            raise ValueError(f"Back-matter resource '{fragment}' has no rlinks.")
    raise ValueError(f"Profile import '{fragment}' does not match any back-matter resource UUID.")


def resolve_profile(profile_path: Path) -> dict[str, Any]:
    raw = json.loads(profile_path.read_text(encoding="utf-8"))
    if "profile" not in raw:
        raise ValueError(f"{profile_path} is not an OSCAL profile document.")

    profile = raw["profile"]
    modify = profile.get("modify", {})
    set_params = {sp["param-id"]: sp for sp in modify.get("set-parameters", [])}
    alters = modify.get("alters", [])

    selected_controls: list[dict[str, Any]] = []
    source_hrefs: list[str] = []

    for imp in profile.get("imports", []):
        href = imp["href"]
        source_hrefs.append(href)
        if href.startswith("#"):
            href = resolve_back_matter_href(profile, href)
        if href.startswith(("http://", "https://")):
            raise ValueError(
                f"Remote import '{href}' is not fetched by this offline demo resolver. "
                "Download the catalog locally or use examples/02-profile/custom-profile.json."
            )
        cat_path = (profile_path.parent / href).resolve()
        cat_raw = json.loads(cat_path.read_text(encoding="utf-8"))
        if "catalog" not in cat_raw:
            raise ValueError(f"Imported resource {cat_path} is not an OSCAL catalog.")

        catalog_index = index_controls(cat_raw["catalog"])

        if "include-all" in imp:
            wanted_ids = list(catalog_index.keys())
        else:
            wanted_ids = []
            for inc in imp.get("include-controls", []):
                wanted_ids.extend(inc.get("with-ids", []))

        exclude_ids: set[str] = set()
        for exc in imp.get("exclude-controls", []):
            exclude_ids.update(exc.get("with-ids", []))

        for cid in wanted_ids:
            if cid in exclude_ids:
                continue
            if cid not in catalog_index:
                raise KeyError(f"Control '{cid}' not found in {cat_path}")
            ctrl = copy.deepcopy(catalog_index[cid][0])
            apply_set_parameters(ctrl, set_params)
            apply_alters(ctrl, alters)
            selected_controls.append(ctrl)

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    prof_meta = profile["metadata"]

    resolved_catalog: dict[str, Any] = {
        "catalog": {
            "uuid": str(uuid.uuid4()),
            "metadata": {
                "title": f"{prof_meta['title']} (Resolved Catalog)",
                "last-modified": now,
                "version": prof_meta.get("version", "1.0.0"),
                "oscal-version": prof_meta["oscal-version"],
                "props": [
                    {
                        "name": "resolution-tool",
                        "value": "oscal-starter-kit/scripts/resolve_profile.py",
                    }
                ],
                "links": [
                    {
                        "href": profile_path.name,
                        "rel": "source-profile",
                    }
                ],
            },
            "controls": selected_controls,
        }
    }
    return resolved_catalog


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve a local OSCAL profile into a standalone OSCAL catalog.")
    parser.add_argument("profile", type=Path, help="Path to an OSCAL profile JSON file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("resolved/resolved-catalog.json"),
        help="Output path for the resolved catalog JSON (default: resolved/resolved-catalog.json)",
    )
    args = parser.parse_args()

    try:
        resolved = resolve_profile(args.profile)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(resolved, indent=2) + "\n", encoding="utf-8")
    count = len(resolved["catalog"]["controls"])
    print(f"[OK] Resolved {count} control(s) from {args.profile} -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
