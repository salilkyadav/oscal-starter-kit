# 2. The OSCAL Model Layers

OSCAL v1.2.3 defines **8 models** organized into **3 architectural layers**. You do not have to adopt all 8 on day one — most teams start with a **Catalog + Profile** or a **Component Definition + SSP** and expand into assessments over time.

| Layer | Model | JSON Root Key | Schema File (`schemas/v1.2.3/`) | Primary Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Control** | **Catalog** | `catalog` | `oscal_catalog_schema.json` | Authoritative library of controls (e.g., NIST SP 800-53 Rev 5 or an internal baseline) |
| **Control** | **Profile** | `profile` | `oscal_profile_schema.json` | Selects and tailors controls/parameters from one or more catalogs into a baseline |
| **Control** | **Mapping** *(v1.2+)* | `mapping-collection` | `oscal_mapping_schema.json` | Machine-readable crosswalk relating controls between two catalogs or profiles |
| **Implementation** | **Component Definition** | `component-definition` | `oscal_component_schema.json` | Reusable security control narratives for a specific software, service, or policy component |
| **Implementation** | **System Security Plan (SSP)** | `system-security-plan` | `oscal_ssp_schema.json` | Complete security architecture and control implementation for a specific system |
| **Assessment** | **Assessment Plan (AP)** | `assessment-plan` | `oscal_assessment-plan_schema.json` | Scope, methods, activities, assets, and schedule for evaluating an SSP |
| **Assessment** | **Assessment Results (AR)** | `assessment-results` | `oscal_assessment-results_schema.json` | Evidence observations, control findings (`satisfied` / `not-satisfied`), and identified risks |
| **Assessment** | **POA&M** | `plan-of-action-and-milestones` | `oscal_poam_schema.json` | Remediation tracking, milestones, and deadlines for open findings and risks |

---

## Layer 1: Control Layer

### Catalog (`examples/01-catalog/`)
A **Catalog** is a structured hierarchy of `groups` and `controls`. Each control contains:
- `id` and `title`
- `params` — organization-defined parameters (e.g., review cadence, retention days) referenced inside prose via `{{ insert: param, <param-id> }}`
- `parts` — typed prose blocks such as `statement`, `guidance`, and `assessment-objective`

In practice, you rarely hand-author NIST SP 800-53 — you import the official public-domain catalog from [`usnistgov/oscal-content`](https://github.com/usnistgov/oscal-content) and only write custom catalogs for internal or proprietary standards.

### Profile (`examples/02-profile/`)
A **Profile** defines a **baseline** without duplicating catalog text. It contains:
- `imports` — points to one or more catalogs (or other profiles) and lists `include-controls` / `exclude-controls`
- `merge` — controls how imported controls are grouped when resolved
- `modify` — sets parameter values (`set-parameters`) and adds/removes control parts or props (`alters`)

A **profile resolver** (see `make resolve-profile`) evaluates a Profile against its imported Catalog(s) to produce a standalone **resolved catalog**.

### Mapping (`examples/03-mapping/`) — Added in OSCAL v1.2
The **Mapping** model (`mapping-collection`) formalizes control crosswalks between a `source-resource` and a `target-resource` (catalogs or profiles). Each mapping records:
- `provenance` — how the crosswalk was produced (`method`, `matching-rationale`, `status`, `mapping-description`)
- `maps` — individual control-to-control relationships such as `equivalent-to`, `subset-of`, `superset-of`, or `intersects-with`

---

## Layer 2: Implementation Layer

### Component Definition (`examples/04-component-definition/`)
A **Component Definition** describes how a reusable building block (an OIDC gateway, a logging pipeline, a Kubernetes distribution, or a corporate policy) implements specific controls. Multiple SSPs can inherit or assemble these narratives instead of rewriting them.

### System Security Plan — SSP (`examples/05-ssp/`)
An **SSP** describes a concrete system's authorization boundary and how it satisfies its baseline profile:
- `import-profile` — links to the governing Profile
- `system-characteristics` — system ID, sensitivity level, FIPS 199 impact levels, operational status, authorization boundary
- `system-implementation` — `users`, `components` (including a `this-system` component), and `inventory-items`
- `control-implementation` — `implemented-requirements` mapped `by-components` using component UUIDs

The PulseNote SSP is deliberately small for teaching: it addresses the seven controls selected by the demo profile. A real SSP addresses **every control in its baseline** (for example, every control in the applicable SP 800-53 or FedRAMP baseline, including controls inherited from providers or marked not applicable) and records **control origination** for each implementation, such as system-specific, inherited, or shared.

---

## Layer 3: Assessment Layer

### Assessment Plan — AP (`examples/06-assessment-plan/`)
An **Assessment Plan** imports an SSP (`import-ssp`) and defines *how* the system will be evaluated: `reviewed-controls`, `assessment-subjects` (component/inventory UUIDs), `assessment-assets` (scanners, platforms), `local-definitions.activities` (EXAMINE, INTERVIEW, TEST), and scheduled `tasks`.

### Assessment Results — AR (`examples/07-assessment-results/`)
**Assessment Results** import the Assessment Plan (`import-ap`) and record what actually happened:
- `observations` — raw evidence collected with timestamps and methods
- `risks` — structured risk statements, likelihood/impact facets, mitigating factors, and remediation deadlines
- `findings` — per-control objective outcomes (`satisfied` or `not-satisfied`) linked to `related-observations` and `related-risks`

### Plan of Action and Milestones — POA&M (`examples/08-poam/`)
A **POA&M** imports the SSP (`import-ssp`) and tracks open risks and `poam-items` carried forward from Assessment Results, complete with planned `remediations` and dated milestone `tasks`.

---

**Next:** [3. How the Layers Connect (PulseNote End-to-End Walkthrough)](./03-how-layers-connect.md)
