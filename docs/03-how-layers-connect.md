# 3. How the Layers Connect

OSCAL documents form a **directed graph of references**. Instead of copying data from one document to the next, downstream models link to upstream models using three mechanisms:

1. **Document links (`href`):** `imports[].href`, `import-profile.href`, `import-ssp.href`, `import-ap.href`, or `#<back-matter-resource-uuid>` pointing into `back-matter.resources`.
2. **Control identifiers (`control-id` / `id-ref`):** String IDs (such as `ac-2`, `au-2`, `si-2`, `pn-ac-1`) defined in a Catalog and referenced by Profiles, Mappings, Component Definitions, SSPs, APs, and ARs.
3. **Stable UUIDs (`uuid`):** RFC 4122 v4/v5 UUIDs that tie parties, components, observations, risks, and findings together across files.

## PulseNote End-to-End Walkthrough

Every example in `examples/` models the same fictional system — **PulseNote Cloud API** — so you can trace one requirement from catalog definition to POA&M remediation:

### Step 1 — Define & Select Controls
- `examples/01-catalog/custom-catalog.json` defines three internal controls (`pn-ac-1`, `pn-ac-2`, `pn-au-1`).
- `examples/02-profile/pulsenote-profile.json` imports five controls (`ac-2`, `ac-6`, `au-2`, `sc-8`, `si-2`) from the official **NIST SP 800-53 Rev 5** catalog (via `back-matter` resource `#99999999-8005-4305-8005-000000000001`) plus `pn-ac-1` and `pn-ac-2` from the custom catalog. It also sets `si-02_odp` to *"14 days for critical vulnerabilities and 30 days for high vulnerabilities"*.
- `examples/03-mapping/custom-to-sp800-53-mapping.json` maps `pn-ac-1`, `pn-ac-2`, and `pn-au-1` to `ac-2`, `ac-6`, and `au-2`.

### Step 2 — Document Components & the System
- `examples/04-component-definition/pulsenote-components.json` defines two reusable components:
  - **OIDC Identity Gateway** (`bbbb0001-1000-4000-8000-000000000001`) → implements `ac-2`, `ac-6`
  - **Audit Log Pipeline** (`bbbb0002-1000-4000-8000-000000000002`) → implements `au-2`, `sc-8`
- `examples/05-ssp/pulsenote-ssp.json` imports `../02-profile/pulsenote-profile.json`, registers those exact component UUIDs alongside **PulseNote API Runtime** (`bbbb0003-1000-4000-8000-000000000003`), documents implementations for all seven controls selected by the profile, including `pn-ac-1` and `pn-ac-2`, and records `si-2` as `partial`.
- `examples/04-component-definition/pulsenote-components.yaml` is a **separate, shorter YAML example**, not a YAML rendering of the JSON file: it has its own document UUID and describes only the OIDC Identity Gateway component.
- The PulseNote SSP covers only the demo profile's seven controls. A real SSP addresses every control in its baseline and records control origination (for example, system-specific, inherited, or shared) for each implementation.

### Step 3 — Plan, Assess, and Remediate
- `examples/06-assessment-plan/pulsenote-ap.json` imports `../05-ssp/pulsenote-ssp.json` and schedules three assessment activities targeting the three component UUIDs for `ac-2`, `au-2`, and `si-2`.
- `examples/07-assessment-results/pulsenote-ar.json` imports `../06-assessment-plan/pulsenote-ap.json`. It marks `ac-2` and `au-2` as `satisfied`, but records observation `f0010003-1000-4000-8000-000000000003` showing two high-severity OS package CVEs open for 42 days on **PulseNote API Runtime** (`si-2` → `not-satisfied`), opening risk `f0020001-1000-4000-8000-000000000001`.
- `examples/08-poam/pulsenote-poam.json` imports `../05-ssp/pulsenote-ssp.json`, carries forward that exact observation UUID and risk UUID, and defines two dated remediation milestones to automate container base image rebuilds before `2027-01-31`.

## Shared UUID Map in `examples/`

| Entity | UUID | Appears In |
| :--- | :--- | :--- |
| Example Cloud Labs (System Owner) | `aaaa0001-1000-4000-8000-000000000001` | Catalog, Profile, Mapping, CompDef, SSP, POA&M |
| Independent Assurance Team (Assessor) | `aaaa0002-1000-4000-8000-000000000002` | AP, AR |
| OIDC Identity Gateway | `bbbb0001-1000-4000-8000-000000000001` | CompDef, SSP, AP, AR |
| Audit Log Pipeline | `bbbb0002-1000-4000-8000-000000000002` | CompDef, SSP, AP, AR |
| PulseNote API Runtime | `bbbb0003-1000-4000-8000-000000000003` | SSP, AP, AR |
| Overdue CVE Observation (`si-2`) | `f0010003-1000-4000-8000-000000000003` | AR, POA&M |
| Delayed Patching Risk (`si-2`) | `f0020001-1000-4000-8000-000000000001` | AR, POA&M |

---

**Next:** [4. Common Pitfalls & How to Avoid Them](./04-common-pitfalls.md)
