# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `make resolve-profile-oscal-cli` to resolve and validate every example profile with oscal-cli.
- Pinned every Python dependency, including transitive ones, to an exact version with SHA-256 hashes in `requirements.txt`, generated from `requirements.in`. `make setup` and CI install with `--require-hashes`.
- oscal-cli 3.2.0 validation of all examples and templates, and oscal-cli resolution of every example profile, in CI. CI downloads the pinned release from Maven Central and verifies its SHA-256 checksum.
- SHA-256 checksums for the vendored schemas (`schemas/v1.2.3/SHA256SUMS`). `scripts/fetch_schemas.sh` now verifies downloads against them before replacing the vendored files.
- `NOTICE` and `schemas/README.md` attributing the vendored NIST OSCAL JSON schemas as U.S. Government public-domain works.
- `new_id.py --init-from` options `--keep-refs-from` (extra documents to scan for shared UUIDs) and `--regenerate-all` (restore the previous behavior of replacing every UUID).

### Changed
- The offline demo resolver keeps the source catalog's group structure, like oscal-cli, instead of flattening grouped controls into a top-level `controls` list. It also indexes controls in nested groups.
- The resolved catalog's `source-profile` link is now a `#<resource-uuid>` reference to a back-matter resource whose rlink points to the profile relative to the output file, instead of a bare file name.
- `new_id.py --init-from` now keeps UUIDs that also appear in another document under `examples/` or `templates/`, so copying a linked example no longer breaks cross-document references. Template behavior is unchanged.
- `scripts/validate.py` now fails with exit code 2 when any requested path does not exist, even if other files validated successfully.
- Documented that the YAML component definition is a separate, shorter example, and that a real SSP addresses every baseline control and records control origination.


### Fixed
- Removed the stale `docs/ci/` entry from the README repository map, and changed the README and cheat sheet quick-start commands to use `.venv/bin/python`, because `make setup` installs dependencies only in `.venv`.
- Used the OSCAL-defined FedRAMP facet namespace `http://fedramp.gov/ns/oscal` in the Assessment Results example.
- Restored the POA&M risk statement to the risk statement recorded in Assessment Results, and kept the remediation plan in the remediation description.
- Added SSP implementations for the profile's `pn-ac-1` and `pn-ac-2` controls, so every control selected by the PulseNote profile is addressed.
- Corrected the cheat sheet component type list (`process-procedure`) and UUID note.
- Made the offline resolver follow `#<resource-uuid>` profile imports into back matter, so a remote import now reports a clear message instead of a missing-file error.
- Replaced the README link to `GSA/fedramp-automation`, which is no longer publicly available, and listed the related mapping and CBOM projects.
- Corrected the SI-02 parameter ID and moved the quarterly AC-02 review value to the account-review parameter in the PulseNote profile.
- Replaced the SSP template's nonexistent profile placeholder with an existing profile, and preserved that reference when initializing a file from the template.
- Made `make validate-oscal-cli` include YAML files and fail if any document is invalid.
- Split the mapping example into access control and audit mappings for compatibility with oscal-cli 3.2.0.
- Rewrote the compliance-trestle Markdown authoring walkthrough as a complete, runnable sequence.

## [0.1.0] - 2026-12-30

### Added
- Initial release pinned to **NIST OSCAL `v1.2.3`** and referencing **`usnistgov/oscal-content` `v1.6.0`**.
- End-to-end **PulseNote Cloud API** examples across all 8 OSCAL models:
  - Catalog (JSON + YAML), Profile (SP 800-53 Rev 5 + custom, plus offline demo), Mapping (`mapping-collection`), Component Definition (JSON + YAML), SSP, Assessment Plan, Assessment Results, and POA&M.
- Vendored official NIST OSCAL `v1.2.3` JSON schemas (`schemas/v1.2.3/`) and `scripts/fetch_schemas.sh`.
- Strict JSON/YAML validator (`scripts/validate.py`) with Unicode `\p{...}` regex support, offline profile resolver demo (`scripts/resolve_profile.py`), and UUID/timestamp + template bootstrap helper (`scripts/new_id.py`).
- Schema-valid starter templates for SSP and Component Definition (`templates/`).
- 4-part guided learning path, 1-page cheat sheet, optional `compliance-trestle` quick start, and GitHub Actions CI workflow (`.github/workflows/validate.yml`).
