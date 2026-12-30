#!/usr/bin/env python3
"""Minimal educational OSCAL Profile Resolver.

Demonstrates how an OSCAL Profile selects controls from an imported Catalog,
applies parameter settings (modify.set-parameters) and control alterations
(modify.alters), and emits a schema-valid resolved OSCAL Catalog.

The resolved catalog keeps the source catalog's group structure (groups that
contain no selected controls are dropped), like oscal-cli. Parameter values are
recorded on each parameter's `values`; `{{ insert: param, ... }}` placeholders in
prose are left in place, which is also what oscal-cli does. The resolved
catalog links back to the profile with a `source-profile` link whose href is a
`#<resource-uuid>` fragment pointing at a back-matter resource.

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
import os
import sys
import uuid
from pathlib import Path
from typing import Any


def index_controls(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Return {control_id: control_obj} for top-level, grouped, nested-group and enhanced controls."""
    found: dict[str, dict[str, Any]] = {}

    def walk_controls(controls: list[dict[str, Any]]) -> None:
        for ctrl in controls:
            cid = ctrl.get("id")
            if cid:
                found[cid] = ctrl
            walk_controls(ctrl.get("controls", []))

    def walk_groups(groups: list[dict[str, Any]]) -> None:
        for grp in groups:
            walk_controls(grp.get("controls", []))
            walk_groups(grp.get("groups", []))

    walk_controls(catalog.get("controls", []))
    walk_groups(catalog.get("groups", []))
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


class Selection:
    """Controls selected from the imported catalogs, kept in catalog order and structure."""

    def __init__(self, set_params: dict[str, dict[str, Any]], alters: list[dict[str, Any]]) -> None:
        self.set_params = set_params
        self.alters = alters
        self.selected: set[str] = set()
        self.emitted: set[str] = set()

    def controls(self, controls: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Keep selected controls, and unselected parents only as containers for selected enhancements."""
        kept: list[dict[str, Any]] = []
        for ctrl in controls:
            children = self.controls(ctrl.get("controls", []))
            cid = ctrl.get("id")
            is_selected = cid in self.selected and cid not in self.emitted
            if not is_selected and not children:
                continue
            new = copy.deepcopy(ctrl)
            new.pop("controls", None)
            if is_selected:
                self.emitted.add(cid)
                apply_set_parameters(new, self.set_params)
                apply_alters(new, self.alters)
            if children:
                new["controls"] = children
            kept.append(new)
        return kept

    def group(self, group: dict[str, Any]) -> dict[str, Any] | None:
        """Return a copy of the group holding only selected controls, or None if nothing is kept."""
        subgroups = [g for g in (self.group(s) for s in group.get("groups", [])) if g is not None]
        controls = self.controls(group.get("controls", []))
        if not subgroups and not controls:
            return None
        new = copy.deepcopy(group)
        new.pop("groups", None)
        new.pop("controls", None)
        if subgroups:
            new["groups"] = subgroups
        if controls:
            new["controls"] = controls
        return new


def merge_groups(target: list[dict[str, Any]], incoming: list[dict[str, Any]]) -> None:
    """Append groups, merging into an existing group when the same group id was already added."""
    by_id = {g.get("id"): g for g in target if g.get("id")}
    for grp in incoming:
        existing = by_id.get(grp.get("id")) if grp.get("id") else None
        if existing is None:
            target.append(grp)
            if grp.get("id"):
                by_id[grp["id"]] = grp
            continue
        existing.setdefault("controls", []).extend(grp.get("controls", []))
        if grp.get("groups"):
            merge_groups(existing.setdefault("groups", []), grp["groups"])


def count_controls(node: dict[str, Any]) -> int:
    total = 0
    for ctrl in node.get("controls", []):
        total += 1 + count_controls(ctrl)
    for grp in node.get("groups", []):
        total += count_controls(grp)
    return total


def source_profile_reference(profile_path: Path, output_path: Path, profile: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build a source-profile link and the back-matter resource it points to."""
    resource_uuid = str(uuid.uuid4())
    href = Path(os.path.relpath(profile_path.resolve(), output_path.resolve().parent)).as_posix()
    link = {"href": f"#{resource_uuid}", "rel": "source-profile"}
    resource: dict[str, Any] = {"uuid": resource_uuid}
    title = profile.get("metadata", {}).get("title")
    if title:
        resource["title"] = title
    rlink: dict[str, Any] = {"href": href}
    suffix = profile_path.suffix.lower()
    if suffix == ".json":
        rlink["media-type"] = "application/json"
    elif suffix in (".yaml", ".yml"):
        rlink["media-type"] = "application/yaml"
    resource["rlinks"] = [rlink]
    return link, resource


def resolve_profile(profile_path: Path, output_path: Path) -> dict[str, Any]:
    raw = json.loads(profile_path.read_text(encoding="utf-8"))
    if "profile" not in raw:
        raise ValueError(f"{profile_path} is not an OSCAL profile document.")

    profile = raw["profile"]
    modify = profile.get("modify", {})
    set_params = {sp["param-id"]: sp for sp in modify.get("set-parameters", [])}
    alters = modify.get("alters", [])

    selection = Selection(set_params, alters)
    catalogs: list[dict[str, Any]] = []

    for imp in profile.get("imports", []):
        href = imp["href"]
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

        catalog = cat_raw["catalog"]
        catalog_index = index_controls(catalog)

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
            selection.selected.add(cid)
        catalogs.append(catalog)

    resolved_groups: list[dict[str, Any]] = []
    resolved_controls: list[dict[str, Any]] = []
    for catalog in catalogs:
        merge_groups(resolved_groups, [g for g in (selection.group(g) for g in catalog.get("groups", [])) if g])
        resolved_controls.extend(selection.controls(catalog.get("controls", [])))

    missing = sorted(selection.selected - selection.emitted)
    if missing:
        raise KeyError(f"Selected control(s) could not be placed in the resolved catalog: {', '.join(missing)}")

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    prof_meta = profile["metadata"]
    link, resource = source_profile_reference(profile_path, output_path, profile)

    catalog_out: dict[str, Any] = {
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
            "links": [link],
        },
    }
    if resolved_groups:
        catalog_out["groups"] = resolved_groups
    if resolved_controls:
        catalog_out["controls"] = resolved_controls
    catalog_out["back-matter"] = {"resources": [resource]}
    return {"catalog": catalog_out}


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
        resolved = resolve_profile(args.profile, args.output)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(resolved, indent=2) + "\n", encoding="utf-8")
    count = count_controls(resolved["catalog"])
    print(f"[OK] Resolved {count} control(s) from {args.profile} -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
