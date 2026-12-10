#!/usr/bin/env bash
# The whole v0.1.0 surface, from the repository root.
set -euo pipefail
cd "$(dirname "$0")/.."
teachvox style init --from fixtures/ --out style/
teachvox style show --style style/
