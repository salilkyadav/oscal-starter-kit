# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-30

### Added
- Initial release pinned to **NIST OSCAL `v1.2.3`** and referencing **`usnistgov/oscal-content` `v1.6.0`**.
- End-to-end **PulseNote Cloud API** examples across all 8 OSCAL models:
  - Catalog (JSON + YAML), Profile (SP 800-53 Rev 5 + custom, plus offline demo), Mapping (`mapping-collection`), Component Definition (JSON + YAML), SSP, Assessment Plan, Assessment Results, and POA&M.
- Vendored official NIST OSCAL `v1.2.3` JSON schemas (`schemas/v1.2.3/`) and `scripts/fetch_schemas.sh`.
- Strict JSON/YAML validator (`scripts/validate.py`) with Unicode `\p{...}` regex support, offline profile resolver demo (`scripts/resolve_profile.py`), and UUID/timestamp + template bootstrap helper (`scripts/new_id.py`).
- Schema-valid starter templates for SSP and Component Definition (`templates/`).
- 4-part guided learning path, 1-page cheat sheet, optional `compliance-trestle` quick start, and ready-to-enable GitHub Actions CI workflow (`docs/ci/validate.yml`).
