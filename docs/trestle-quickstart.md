# Optional: compliance-trestle Quick Start

Once you outgrow hand-editing raw JSON/YAML files, [**compliance-trestle**](https://github.com/oscal-compass/compliance-trestle) (an OpenSSF / OSCAL Compass project) provides a Git-native Markdown authoring workflow for OSCAL catalogs, profiles, component definitions, and SSPs.

This walkthrough was tested with **compliance-trestle 5.2.2** (OSCAL 1.2.1). The offline custom catalog and profile are used throughout, so no remote catalog is downloaded.

## Install

Create and activate a separate virtual environment for trestle:

```bash
python3 -m venv .venv-trestle
source .venv-trestle/bin/activate
pip install compliance-trestle
trestle version
```

`trestle version` prints the installed trestle version and the OSCAL version it supports, for example:

```text
Trestle version v5.2.2 based on OSCAL version 1.2.1
```

## Initialize a Workspace & Import an Example

Run these commands from the root of this repository:

```bash
mkdir my-trestle-workspace && cd my-trestle-workspace
trestle init

# Import the custom catalog from this starter kit
trestle import -f ../examples/01-catalog/custom-catalog.json -o custom_catalog

# Validate the imported catalog with trestle
trestle validate -t catalog -n custom_catalog
```

The catalog is imported to `catalogs/custom_catalog/catalog.json`, and validation prints a line starting with `VALID:`.

## Author in Markdown & Assemble Back to OSCAL JSON

Continue in `my-trestle-workspace`. Importing a profile copies only the profile itself; its relative catalog reference still points outside the trestle workspace. Update that reference to the catalog you imported before generating Markdown.

```bash
# Import the offline profile and point it to the imported catalog
trestle import -f ../examples/02-profile/custom-profile.json -o custom_profile
trestle href -n custom_profile -hr trestle://catalogs/custom_catalog/catalog.json

# Resolve the profile into a catalog
trestle author profile-resolve -n custom_profile -o custom_resolved

# Generate editable SSP Markdown from the profile
trestle author ssp-generate -p custom_profile -o md_ssp
```

Trestle writes one Markdown file per control: `md_ssp/pn-ac/pn-ac-1.md`, `md_ssp/pn-ac/pn-ac-2.md`, and `md_ssp/pn-au/pn-au-1.md`. Edit the section **What is the solution and how is it implemented?** in any of these files, then assemble and validate the SSP:

```bash
trestle author ssp-assemble -m md_ssp -o my_ssp
trestle validate -t system-security-plan -n my_ssp
```

The assembled SSP is saved to `system-security-plans/my_ssp/system-security-plan.json`.

## Optional: Validate the Mapping Example

```bash
trestle import -f ../examples/03-mapping/custom-to-sp800-53-mapping.json -o mapping
trestle validate -t mapping-collection -n mapping
```

Run `cd ..` and `deactivate` to return to the repository root and leave the trestle environment.

> **Note:** Always check which OSCAL version your installed `compliance-trestle` release targets. With trestle 5.2.2, newly assembled SSPs and resolved catalogs declare `oscal-version` `1.2.1`. They pass validation against the OSCAL 1.2.3 schemas, but the strict version check used by `make validate` would flag that difference. Assembled SSPs also retain workspace-specific `trestle://` references, so adjust those references before distributing the SSP.
