# Vendored NIST OSCAL JSON Schemas

This directory contains the official **NIST OSCAL JSON schemas**, vendored so that
`make validate` works offline.

| Item | Value |
| :--- | :--- |
| OSCAL release | [`v1.2.3`](https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3) (pinned) |
| Source | <https://github.com/usnistgov/OSCAL> |
| Location | `schemas/v1.2.3/` |
| Integrity | `schemas/v1.2.3/SHA256SUMS` (SHA-256 of each vendored file) |

## Files

- `oscal_catalog_schema.json`
- `oscal_profile_schema.json`
- `oscal_mapping_schema.json`
- `oscal_component_schema.json`
- `oscal_ssp_schema.json`
- `oscal_assessment-plan_schema.json`
- `oscal_assessment-results_schema.json`
- `oscal_poam_schema.json`
- `oscal_complete_schema.json` (all models in one schema)

## Refreshing or verifying

```bash
make fetch-schemas
cd schemas/v1.2.3 && sha256sum --check --strict SHA256SUMS
```

`scripts/fetch_schemas.sh` downloads the release assets into a temporary directory,
checks them against `SHA256SUMS`, and only then replaces the vendored files. If a
checksum does not match, the script fails and leaves the existing files unchanged.

## License and attribution

These schemas are works of the U.S. Government produced by NIST and are not subject
to copyright protection in the United States (public domain). They are redistributed
here unmodified. NIST does not endorse this project. See [`NOTICE`](../NOTICE).

The repository's own code is licensed under Apache-2.0, and its documentation under
CC BY 4.0; neither license changes the public-domain status of these schemas.
