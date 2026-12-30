# OSCAL Starter Kit

**A hands-on, schema-validated starter kit for [NIST OSCAL](https://pages.nist.gov/OSCAL/) (pinned to `v1.2.3`).**

Go from zero to a working, end-to-end compliance-as-code pipeline in 5 minutes — covering all **8 OSCAL models** (Catalog, Profile, Mapping, Component Definition, SSP, Assessment Plan, Assessment Results, and POA&M) with real schema validation, starter templates, a profile resolver demo, and a guided learning path for GRC practitioners and security engineers.

[![OSCAL Version](https://img.shields.io/badge/OSCAL-v1.2.3-blue)](https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3)
[![License: Apache-2.0](https://img.shields.io/badge/Code%20License-Apache--2.0-green)](./LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/Docs%20License-CC%20BY%204.0-lightgrey)](./LICENSE-DOCS)

---

## Why This Starter Kit?

NIST's official OSCAL documentation and schemas are comprehensive, but newcomers often struggle to see how all the pieces fit together in one small, readable system. This repository gives you:

- **One cohesive fictional system (`PulseNote Cloud API`)** flowing end-to-end through all 8 OSCAL v1.2.3 models with consistent UUIDs and cross-references.
- **Offline, strict JSON Schema validation** against pinned official NIST OSCAL `v1.2.3` schemas (including Unicode `\p{...}` regex support and YAML validation).
- **Working Profile Resolution demo** (`make resolve-profile`) that resolves a profile into a schema-valid catalog.
- **Ready-to-use templates** for your own **SSP** and **Component Definition**, plus a UUID/timestamp generator that refreshes every internal cross-reference automatically.
- **A concise 4-part learning path + 1-page cheat sheet** explaining every model layer and the real-world pitfalls to avoid.

---

## 5-Minute Quick Start

### 1. Clone & install validation dependencies

```bash
git clone https://github.com/salilkyadav/oscal-starter-kit.git
cd oscal-starter-kit
make setup
```

*(Requires Python 3.10+ and `make`; uses `uv` if installed, otherwise standard `venv` + `pip`.)*

Dependencies are pinned to exact versions with SHA-256 hashes in `requirements.txt`, which is generated from the direct dependencies in `requirements.in`:

```bash
uv pip compile requirements.in --python-version 3.10 --generate-hashes -o requirements.txt --annotation-style line
```

`make setup` and CI install with `--require-hashes`, so an install fails if a downloaded package does not match its recorded hash.

### 2. Validate every example and template against OSCAL v1.2.3

```bash
make validate
```

### 3. Run the offline Profile Resolution demo

```bash
make resolve-profile
```

This resolves `examples/02-profile/custom-profile.json` against `examples/01-catalog/custom-catalog.json`, applies parameter values and control alterations, writes `resolved/custom-resolved-catalog.json`, and validates the output against `oscal_catalog_schema.json`.

The demo resolver keeps the source catalog's groups, as oscal-cli does, and drops groups with no selected controls. It records each parameter value on the parameter itself and leaves `{{ insert: param, ... }}` placeholders in prose unchanged, which is also what oscal-cli does. The resolved catalog's `source-profile` link is a `#<resource-uuid>` reference to a `back-matter` resource whose `rlink` points back to the profile, relative to the output file. It is a teaching tool: for chained profiles, merge rules, or production use, resolve profiles with oscal-cli or compliance-trestle.

### 4. Bootstrap your own SSP or Component Definition

```bash
.venv/bin/python scripts/new_id.py --init-from templates/ssp.template.json -o my-ssp.json
.venv/bin/python scripts/validate.py my-ssp.json
```

`--init-from` gives every UUID in the file a fresh value, using the same new UUID wherever the old one appeared, so references inside the file stay consistent. "
"By default it keeps any UUID that also appears in another document under `examples/` or `templates/` (or in a file or directory named with `--keep-refs-from`), because that UUID links documents together. "
"For example, copying `examples/05-ssp/pulsenote-ssp.json` keeps the component UUIDs shared with the component definition, assessment plan, and assessment results. "
"Use `--regenerate-all` to replace every UUID. The templates use placeholder UUIDs that no other file shares, so both modes produce the same result for them. "
"When you copy a linked example and want a fully independent set of documents, copy every related document and update the shared UUIDs together.

---

## How the OSCAL Models Connect

```mermaid
flowchart LR
  subgraph Control["Control Layer"]
    CAT["01. Catalog<br/>(SP 800-53 Rev 5 + Custom)"]
    PROF["02. Profile<br/>(Baseline & Tailoring)"]
    MAP["03. Mapping (v1.2+)<br/>(Control Crosswalk)"]
    CAT -->|imports| PROF
    CAT -.->|source & target| MAP
  end

  subgraph Impl["Implementation Layer"]
    COMP["04. Component Definition<br/>(Reusable Building Blocks)"]
    SSP["05. System Security Plan<br/>(System Boundary & Controls)"]
    PROF -->|source| COMP
    PROF -->|import-profile| SSP
    COMP -.->|component UUIDs| SSP
  end

  subgraph Assess["Assessment Layer"]
    AP["06. Assessment Plan<br/>(Scope, Methods, Schedule)"]
    AR["07. Assessment Results<br/>(Observations, Findings, Risks)"]
    POAM["08. POA&M<br/>(Remediation & Milestones)"]
    SSP -->|import-ssp| AP
    AP -->|import-ap| AR
    SSP -->|import-ssp| POAM
    AR -.->|open risks & observations| POAM
  end
```

---

## Additional Validation with oscal-cli

[oscal-cli](https://github.com/metaschema-framework/oscal-cli) checks OSCAL constraints in addition to the schema. Install it following its README (requires Java 11 or later) and add it to your `PATH`. Tested with oscal-cli 3.2.0.

```bash
make validate-oscal-cli
make resolve-profile-oscal-cli
```

CI runs both targets on every push and pull request with oscal-cli 3.2.0, downloaded from Maven Central and checked against a pinned SHA-256 checksum.

These targets need network access to read the NIST SP 800-53 Rev 5 catalog referenced by the main PulseNote profile. Alternatively, resolve a single profile directly:

```bash
mkdir -p resolved
oscal-cli resolve-profile --to=JSON --overwrite --pretty-print examples/02-profile/custom-profile.json resolved/custom-profile.oscal-cli.json
```

## Repository Map

```text
oscal-starter-kit/
├── docs/                              # Guided learning path & reference
│   ├── 01-what-is-oscal.md            # What OSCAL is & compliance-as-code basics
│   ├── 02-model-layers.md             # All 8 OSCAL v1.2.3 model layers explained
│   ├── 03-how-layers-connect.md       # End-to-end PulseNote walkthrough & UUID map
│   ├── 04-common-pitfalls.md          # Real-world schema & tooling traps to avoid
│   ├── cheat-sheet.md                 # 1-page quick reference (roots, enums, commands)
│   └── trestle-quickstart.md          # Optional compliance-trestle workflow
├── examples/                          # End-to-end PulseNote Cloud API examples (v1.2.3)
│   ├── 01-catalog/                    # Custom catalog (JSON + YAML)
│   ├── 02-profile/                    # SP 800-53 Rev 5 + custom profile & offline demo
│   ├── 03-mapping/                    # OSCAL v1.2 mapping-collection crosswalk
│   ├── 04-component-definition/       # Reusable components (JSON); YAML is a separate, shorter example
│   ├── 05-ssp/                        # PulseNote System Security Plan
│   ├── 06-assessment-plan/            # Q1 Assessment Plan
│   ├── 07-assessment-results/         # Observations, findings (satisfied/not-satisfied), risks
│   └── 08-poam/                       # Remediation plan & milestones for SI-2
├── templates/                         # Schema-valid starter templates (SSP & Component Def)
├── schemas/                           # Pinned official NIST OSCAL v1.2.3 JSON schemas, checksums & attribution
├── scripts/                           # Validator, profile resolver, UUID/timestamp helper, schema fetcher
├── Makefile                           # Common tasks (setup, validate, resolve-profile, new-id)
├── requirements.in                    # Direct Python dependencies (input for pinning)
├── requirements.txt                   # Pinned Python dependencies with SHA-256 hashes
└── NOTICE                             # Attribution for the vendored NIST schemas (public domain)
```

---

## Official NIST & Community Resources

- **NIST OSCAL Home:** <https://pages.nist.gov/OSCAL/>
- **NIST OSCAL Repository & Releases:** <https://github.com/usnistgov/OSCAL> (pinned: [`v1.2.3`](https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3))
- **Official OSCAL Content (SP 800-53 Rev 5, baselines):** <https://github.com/usnistgov/oscal-content> (referenced: [`v1.6.0`](https://github.com/usnistgov/oscal-content/releases/tag/v1.6.0))
- **OSCAL CLI (Java / Metaschema validator & converter):** <https://github.com/metaschema-framework/oscal-cli>
- **OSCAL Compass / compliance-trestle:** <https://github.com/oscal-compass/compliance-trestle>
- **FedRAMP Consolidated Rules for 2026:** <https://www.fedramp.gov/2026/> (the former `GSA/fedramp-automation` repository is no longer publicly available)

## Related Projects

- [**`salilkyadav/iso27001-42001-crosswalk`**](https://github.com/salilkyadav/iso27001-42001-crosswalk) — Control-mapping helper bridging ISO/IEC 27001 and ISO/IEC 42001 (AI Management System) requirements.
- [**`salilkyadav/nist-800-53-mapping-hub`**](https://github.com/salilkyadav/nist-800-53-mapping-hub) — Hub-and-spoke control mappings centered on NIST SP 800-53 Rev 5.
- [**`salilkyadav/cbom-pqc-readiness`**](https://github.com/salilkyadav/cbom-pqc-readiness) — Cryptography Bill of Materials (CBOM) and post-quantum cryptography readiness tooling.

## Maintainer & Licensing

Maintained by **Salil Kumar Yadav** ([@salilkyadav](https://github.com/salilkyadav)), a GRC and cybersecurity practitioner.

- **Code, scripts, templates, and examples:** [Apache License 2.0](./LICENSE)
- **Documentation (`docs/` and `README.md`):** [Creative Commons Attribution 4.0 International (CC BY 4.0)](./LICENSE-DOCS)
- **Vendored NIST OSCAL JSON schemas (`schemas/v1.2.3/`):** Public domain works of the U.S. Government (NIST). See [`NOTICE`](./NOTICE) and [`schemas/README.md`](./schemas/README.md).
