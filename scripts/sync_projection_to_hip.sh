#!/usr/bin/env bash
# Regenerate the projection and copy it into the Healthcare Intelligence Platform.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HIP="${ROOT}/../healthcare_intel_platform"
# shellcheck disable=SC1091
source "${ROOT}/.venv/bin/activate"
cd "$ROOT"
ctkg-project
mkdir -p "${HIP}/data/terminology"
cp "${ROOT}/data/projections/synthetic-acs-2026.12.1.json" "${HIP}/data/terminology/"
cp "${ROOT}/schemas/hip_projection.schema.json" "${HIP}/data/terminology/"
echo "Synced projection + schema to ${HIP}/data/terminology/"
