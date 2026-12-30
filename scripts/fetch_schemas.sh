#!/usr/bin/env bash
# Download official NIST OSCAL JSON schemas for a pinned release tag.
# Usage: ./scripts/fetch_schemas.sh [v1.2.3]
set -euo pipefail

VERSION="${1:-v1.2.3}"
OUT_DIR="schemas/${VERSION}"
BASE_URL="https://github.com/usnistgov/OSCAL/releases/download/${VERSION}"

SCHEMAS=(
  "oscal_catalog_schema.json"
  "oscal_profile_schema.json"
  "oscal_mapping_schema.json"
  "oscal_component_schema.json"
  "oscal_ssp_schema.json"
  "oscal_assessment-plan_schema.json"
  "oscal_assessment-results_schema.json"
  "oscal_poam_schema.json"
  "oscal_complete_schema.json"
)

mkdir -p "${OUT_DIR}"
echo "Fetching OSCAL ${VERSION} JSON schemas into ${OUT_DIR}/ ..."

for schema in "${SCHEMAS[@]}"; do
  echo "  - ${schema}"
  curl -fsSL "${BASE_URL}/${schema}" -o "${OUT_DIR}/${schema}"
done

echo "Done. Downloaded ${#SCHEMAS[@]} schemas for OSCAL ${VERSION}."
