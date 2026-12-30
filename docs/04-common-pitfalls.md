# 4. Common OSCAL Pitfalls (and How to Avoid Them)

Even experienced GRC engineers hit the same handful of schema and tooling traps when starting with OSCAL. Here are the most common ones and how to avoid them.

## 1. Invalid UUID Versions
OSCAL's `UUIDDatatype` regex enforces **RFC 4122 Version 4 or Version 5 UUIDs** (the 13th hex digit must be `4` or `5`, and the 17th must be `8`, `9`, `a`, or `b`). Made-up strings like `12345678-1234-1234-1234-123456789012` fail validation.
- **Fix:** Always generate UUIDs with `make new-id` or `.venv/bin/python scripts/new_id.py`.
- **Cross-document UUIDs:** `.venv/bin/python scripts/new_id.py --init-from <file> -o <new-file>` regenerates the UUIDs in a file, but by default keeps any UUID that also appears in another document under `examples/` or `templates/` (or a path given with `--keep-refs-from`), so links between documents survive. Pass `--regenerate-all` to replace every UUID, including shared ones. See the README for details.

## 2. Timestamps Missing a Timezone Offset
Fields like `metadata.last-modified`, `collected`, `start`, `end`, and `deadline` require **RFC 3339 date-time with timezone** (e.g., `2026-12-30T12:00:00Z` or `+05:30`). Bare dates (`2026-12-30`) or naive timestamps (`2026-12-30T12:00:00`) fail validation.
- **Fix:** Use UTC timestamps ending in `Z` from `make new-id`.

## 3. Python `jsonschema` Failing on `\p{L}` Regex Patterns
Official NIST OSCAL JSON schemas (generated from Metaschema) include Unicode property escapes like `\p{L}` and `\p{N}`. Python's built-in `re` module raises `re.error: bad escape \p` if you run plain `Draft7Validator` directly.
- **Fix:** Use the third-party `regex` package with a custom `pattern` validator — `scripts/validate.py` already does this for you.

## 4. `oscal-version` Mismatch
`metadata.oscal-version` is a plain string, so a file declaring `"1.1.2"` might silently pass a `v1.2.3` schema (or fail unexpectedly if it uses v1.2 features like `mapping-collection`).
- **Fix:** Pin one OSCAL release in your repo and run `scripts/validate.py --strict-version` in CI.

## 5. Confusing `props` vs `parts`
- Use **`props`** for short, typed key-value metadata (`name`, `value`, optional `ns` / `class`) — e.g., `label`, `method`, `sort-id`.
- Use **`parts`** for structured prose (`statement`, `guidance`, `objective`) that can contain nested sub-parts.

## 6. `control-id` Case Sensitivity
In NIST's official SP 800-53 Rev 5 OSCAL catalog, control IDs are **lowercase** (`ac-2`, `au-2`, `si-2`, `ac-2.1`), while human labels are uppercase (`AC-2`). Writing `"control-id": "AC-2"` will pass JSON Schema syntax checks, but profile resolvers and assessment tools will fail to match the control!
- **Fix:** Always check the exact `id` attribute in the source catalog (lowercase for NIST SP 800-53).

## 7. Missing Required `this-system` Component or `origin` on Risk Characterizations
- In an SSP, `system-implementation.components` should include a component of `type: "this-system"` representing the system boundary itself.
- In Assessment Results, every entry in `risks[].characterizations[]` **requires** an `origin` object with `actors`, and findings link to risks via `related-risks` (not `associated-risks`).

## 8. Treating a Profile as a Resolved Catalog
A Profile only contains *instructions* (`imports`, `modify`). Downstream tools that need full control prose and substituted parameters require **profile resolution**.
- **Fix:** Test resolution early with `make resolve-profile` (for learning) or `oscal-cli resolve-profile` / `compliance-trestle` (for production).

## 9. Incorrect Parameter Identifiers
A Profile can pass JSON Schema validation while setting a parameter that does not exist in the imported catalog. For example, SI-02 (Flaw Remediation) defines `si-02_odp`, not `si-02_odp.01`. Parameter numbers are also not interchangeable: in AC-02, `ac-02_odp.01` is the prerequisite for group and role membership, while `ac-02_odp.10` is the account review frequency.
- **Fix:** Look up each parameter ID and its statement in the imported catalog, then run `make resolve-profile-oscal-cli`.

## 10. Tool Differences for Mapping Collections
OSCAL 1.2.3 requires `mapping-collection.mappings` to be an array. The older OSCAL 1.2.1 schema bundled with oscal-cli 3.2.0 rejects an array containing exactly one mapping. The example mapping separates access control and audit mappings into two entries so that both tools accept it. Use `make validate` to check against the OSCAL release pinned by this repository.

---

**Next:** [OSCAL Quick-Reference Cheat Sheet](./cheat-sheet.md)
