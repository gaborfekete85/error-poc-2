#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="$ROOT_DIR/generated"
mkdir -p "$OUT_DIR"

generate() {
  local spec=$1
  local name=$2
  docker run --rm -v "$ROOT_DIR":/local openapitools/openapi-generator-cli generate \
    -i "/local/openapi/${spec}" \
    -g python-fastapi \
    -o "/local/generated/${name}" \
    --additional-properties=packageName="${name}_stub",projectName="${name}-stub"
}

generate gateway.yaml gateway
generate ordering.yaml ordering
generate factory.yaml factory

echo "Stubs generated under $OUT_DIR"
