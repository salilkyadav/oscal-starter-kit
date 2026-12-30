# 1. What Is NIST OSCAL?

**OSCAL** (**Open Security Controls Assessment Language**) is a set of standardized, machine-readable formats developed by the **National Institute of Standards and Technology (NIST)** to represent security controls, control baselines, system implementations, and assessment artifacts as structured data.

## Why Compliance-as-Code?

Traditional GRC workflows rely on Word documents, spreadsheets, and PDFs:
- Control narratives are copied by hand across systems and drift out of sync.
- Auditors spend weeks re-reading static prose instead of verifying live evidence.
- Diffing what changed between two authorization packages is nearly impossible.

OSCAL replaces static documents with **schema-validated JSON, YAML, or XML** files that live in Git alongside infrastructure-as-code:
- **Versioned & reviewable:** Pull requests show exact diffs when a control implementation or risk changes.
- **Composable:** Shared components (an OIDC gateway, a logging pipeline, a Kubernetes platform) are documented once and reused across System Security Plans.
- **Automatable:** CI pipelines validate structure against official NIST schemas, resolve profiles into baselines, and ingest scanner results as structured observations.

## Formats and Metaschema

OSCAL models are defined using NIST's **Metaschema** framework. From one canonical model definition, NIST publishes:
- **JSON Schemas** (Draft-07) — used directly for JSON and YAML validation (this starter kit pins **OSCAL v1.2.3**).
- **XML Schemas (XSD)** — for XML-first toolchains.
- **Converters (XSLT / oscal-cli)** — lossless conversion between XML, JSON, and YAML.

> **Tip:** JSON is the most widely supported interchange format across OSCAL tools. YAML is great for human-authored Git diffs (see `examples/01-catalog/custom-catalog.yaml`, the YAML rendering of the JSON catalog, and `examples/04-component-definition/pulsenote-components.yaml`, a separate, shorter YAML example that describes only the OIDC Identity Gateway component) and validates against the exact same JSON Schema once parsed.

## Who Uses OSCAL?

- **GRC practitioners & ISSOs** building reusable control libraries, baselines, SSPs, and POA&Ms.
- **Security & platform engineers** publishing Component Definitions for cloud services, containers, and internal platforms.
- **Assessors & auditors** authoring repeatable Assessment Plans and structured Assessment Results.
- **Regulated programs** such as FedRAMP, which publishes OSCAL templates and validation rules for authorization packages.

---

**Next:** [2. The OSCAL Model Layers](./02-model-layers.md)
