#!/usr/bin/env bash
# Download official NIST OSCAL JSON schemas for a pinned release tag.
# When schemas/<version>/SHA256SUMS exists, every downloaded file is checked
# against it and the script fails if any checksum does not match.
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

if command -v sha256sum >/dev/null 2>&1; then
  SHA256_CHECK=(sha256sum)
elif command -v shasum >/dev/null 2>&1; then
  SHA256_CHECK=(shasum -a 256)
else
  echo "Error: sha256sum or shasum is required to verify downloads." >&2
  exit 1
fi

mkdir -p "${OUT_DIR}"
echo "Fetching OSCAL ${VERSION} JSON schemas into ${OUT_DIR}/ ..."

SUMS_FILE="$(cd "${OUT_DIR}" && pwd)/SHA256SUMS"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "${TMP_DIR}"' EXIT

for schema in "${SCHEMAS[@]}"; do
  echo "  - ${schema}"
  curl -fsSL "${BASE_URL}/${schema}" -o "${TMP_DIR}/${schema}"
done

if [[ -f "${OUT_DIR}/SHA256SUMS" ]]; then
  echo "Verifying SHA-256 checksums against ${OUT_DIR}/SHA256SUMS ..."
  if ! (cd "${TMP_DIR}" && "${SHA256_CHECK[@]}" --check --strict "${SUMS_FILE}"); then
    echo "Error: checksum verification failed; existing schemas were left unchanged." >&2
    exit 1
  fi
else
  echo "Warning: no ${OUT_DIR}/SHA256SUMS file; downloaded schemas were not checksum-verified." >&2
fi

for schema in "${SCHEMAS[@]}"; do
  mv "${TMP_DIR}/${schema}" "${OUT_DIR}/${schema}"
done

echo "Done. Downloaded ${#SCHEMAS[@]} schemas for OSCAL ${VERSION}."
