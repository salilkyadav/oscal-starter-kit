# OSCAL v1.2.3 Quick-Reference Cheat Sheet

## Model Root Keys & Schemas

| Model | Root Key | Schema (`schemas/v1.2.3/`) | Imports From |
| :--- | :--- | :--- | :--- |
| Catalog | `catalog` | `oscal_catalog_schema.json` | — |
| Profile | `profile` | `oscal_profile_schema.json` | `imports[].href` (Catalog/Profile) |
| Mapping | `mapping-collection` | `oscal_mapping_schema.json` | `source-resource.href`, `target-resource.href` |
| Component Definition | `component-definition` | `oscal_component_schema.json` | `control-implementations[].source` |
| System Security Plan | `system-security-plan` | `oscal_ssp_schema.json` | `import-profile.href` |
| Assessment Plan | `assessment-plan` | `oscal_assessment-plan_schema.json` | `import-ssp.href` |
| Assessment Results | `assessment-results` | `oscal_assessment-results_schema.json` | `import-ap.href` |
| POA&M | `plan-of-action-and-milestones` | `oscal_poam_schema.json` | `import-ssp.href` |

## Required `metadata` Fields (Every Model)

```json
"metadata": {
  "title": "Human-readable document title",
  "last-modified": "2026-12-30T12:00:00Z",
  "version": "1.0.0",
  "oscal-version": "1.2.3"
}
```

## Datatype Rules

- **UUID (`uuid`):** RFC 4122 v4 or v5, hex (lowercase by convention): `xxxxxxxx-xxxx-4xxx-[89ab]xxx-xxxxxxxxxxxx`
- **Timestamp:** RFC 3339 with timezone: `YYYY-MM-DDTHH:MM:SSZ`
- **URI Reference (`href`):** Relative path (`../02-profile/pulsenote-profile.json`), URL (`https://...`), or back-matter fragment (`#<resource-uuid>`)
- **Markup prose:** Supports CommonMark-style inline formatting and parameter insertion `{{ insert: param, <param-id> }}`

## Common Enum Values

- **Party `type`:** `organization`, `person`
- **Component `type`:** `this-system`, `software`, `service`, `hardware`, `policy`, `process-procedure`, `interconnection`, `validation`
- **Implementation status `state`:** `implemented`, `partial`, `planned`, `alternative`, `not-applicable`
- **Assessment `methods`:** `EXAMINE`, `INTERVIEW`, `TEST`
- **Finding target status `state`:** `satisfied`, `not-satisfied`
- **Risk `status`:** `open`, `investigating`, `remediating`, `deviation-requested`, `deviation-approved`, `closed`
- **Mapping `relationship`:** `equivalent-to`, `equal-to`, `subset-of`, `superset-of`, `intersects-with`, `no-relationship`

## Starter Kit Commands

```bash
make setup            # Create .venv and install pinned jsonschema, PyYAML, regex (hash-checked)
make validate         # Validate all examples/ and templates/ against v1.2.3 schemas
make validate-oscal-cli # Validate all examples and templates (JSON + YAML) with oscal-cli
make resolve-profile-oscal-cli # Resolve and validate all example profiles with oscal-cli
make resolve-profile  # Resolve examples/02-profile/custom-profile.json -> resolved/
make new-id           # Print a fresh UUIDv4 + RFC 3339 UTC timestamp
make fetch-schemas    # Re-download pinned OSCAL schemas from usnistgov/OSCAL
```

### Create a New SSP or Component Definition from a Template

```bash
.venv/bin/python scripts/new_id.py --init-from templates/ssp.template.json -o my-ssp.json
.venv/bin/python scripts/new_id.py --init-from templates/component-definition.template.json -o my-component.json
.venv/bin/python scripts/validate.py my-ssp.json my-component.json
```

`--init-from` regenerates UUIDs but keeps UUIDs shared with other documents in `examples/` or `templates/`; add `--regenerate-all` to replace every UUID.
