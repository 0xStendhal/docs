#!/usr/bin/env bash
# Propagate the CLMM-release English edits to the 8 locales.
#
# Run from the repo root.
#
#   export ANTHROPIC_API_KEY=sk-ant-...
#   bash scripts/translate-clmm-release.sh
#
# 13 English pages × 8 locales = 104 jobs. ~$15-20 of API spend at Sonnet pricing,
# ~10-15 min wall-time at concurrency 8.

set -euo pipefail

PAGES=(
  products/clmm/overview.mdx
  products/clmm/accounts.mdx
  products/clmm/instructions.mdx
  products/clmm/fees.mdx
  products/clmm/math.mdx
  products/clmm/code-demos.mdx
  algorithms/clmm-math.mdx
  sdk-api/typescript-sdk.mdx
  api-reference/api-v3/overview.mdx
  api-reference/temp-api-v1/overview.mdx
  reference/error-codes.mdx
  reference/changelog.mdx
  security/admin-and-multisig.mdx
)

PATHS_CSV=$(IFS=, ; echo "${PAGES[*]}")

python3 scripts/translate.py \
  --paths "$PATHS_CSV" \
  --overwrite \
  "$@"
