# Contributing to OSCAL Starter Kit

Contributions that make NIST OSCAL easier to learn and adopt are very welcome!

## Ways to Contribute

- **Improve documentation:** Clarify explanations, add diagrams, or document new pitfalls in `docs/`.
- **Add or refine examples:** Keep examples minimal, realistic, and consistent with the PulseNote Cloud API narrative.
- **Enhance tooling:** Improve `scripts/validate.py`, `scripts/resolve_profile.py`, or `scripts/new_id.py`.
- **Upgrade OSCAL schemas:** Update the pinned schema release when NIST publishes a new OSCAL version.

## Before Opening a Pull Request

1. Set up the local environment:
   ```bash
   make setup
   ```
2. Validate every example and template against the pinned OSCAL schemas:
   ```bash
   make validate
   make resolve-profile
   ```
3. Keep all examples fictional and free of proprietary, confidential, or real organizational data.
4. Generate real RFC 4122 v4/v5 UUIDs and RFC 3339 UTC timestamps using `make new-id`.

## Licensing

By contributing to this repository, you agree that your code/example contributions are licensed under the **Apache License 2.0** and your documentation contributions under **CC BY 4.0**.
