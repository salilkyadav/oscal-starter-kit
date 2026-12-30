# Optional: compliance-trestle Quick Start

Once you outgrow hand-editing raw JSON/YAML files, [**compliance-trestle**](https://github.com/oscal-compass/compliance-trestle) (an OpenSSF / OSCAL Compass project) provides a Git-native Markdown authoring workflow for OSCAL catalogs, profiles, component definitions, and SSPs.

## Install

```bash
pip install compliance-trestle
trestle version
```

## Initialize a Workspace & Import an Example

```bash
mkdir my-trestle-workspace && cd my-trestle-workspace
trestle init

# Import the custom catalog from this starter kit
trestle import -f ../examples/01-catalog/custom-catalog.json -o custom_catalog

# Validate the imported catalog with trestle
trestle validate -t catalog -n custom_catalog
```

## Author in Markdown & Assemble Back to OSCAL JSON

```bash
# Generate editable Markdown from a profile/SSP
trestle author ssp-generate -p <profile_name> -o md_ssp

# Assemble edited Markdown back into schema-valid OSCAL JSON
trestle author ssp-assemble -m md_ssp -o my_ssp -n <profile_name>
```

> **Note:** Always check which OSCAL version your installed `compliance-trestle` release targets — trestle periodically upgrades its bundled OSCAL version behind the latest NIST release.
