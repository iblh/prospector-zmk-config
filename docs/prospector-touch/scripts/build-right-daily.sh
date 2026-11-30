#!/usr/bin/env bash
# Build only the right BLE peripheral daily candidate; no device flashing.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
source "$HERE/scripts/workspace.sh"
WORKSPACE="${1:-$(prospector_workspace "$HERE")}"
FW="$WORKSPACE/firmware"
mkdir -p "$FW/build"
mkdir -p "$FW/.local-artifacts/reports"
ANGLE="${PROSPECTOR_POINT_ANGLE_DEG:-15}"
if [[ ! "$ANGLE" =~ ^-?[0-9]{1,3}$ ]] || (( ANGLE < -180 || ANGLE > 180 )); then
  echo 'PROSPECTOR_POINT_ANGLE_DEG must be between -180 and 180' >&2; exit 1
fi
NAME="prospector-right-daily"
if [ "$ANGLE" != 15 ]; then NAME="prospector-right-daily-angle$ANGLE"; fi
DOCKER_DEFAULT_PLATFORM="${DOCKER_DEFAULT_PLATFORM:-linux/amd64}" \
docker compose -f "$FW/local-build/docker-compose.yml" run --rm \
  -e "SKIP_WEST_UPDATE=${SKIP_WEST_UPDATE:-true}" \
  -e "PROSPECTOR_POINT_ANGLE_DEG=$ANGLE" \
  -e "PROSPECTOR_RIGHT_DAILY_NAME=$NAME" \
  -v "$WORKSPACE/module:/workspaces/prospector-local-module:ro" \
  -v "$HERE/scripts/build-right-daily-container.sh:/workspaces/build-right-daily-container.sh:ro" \
  -v "$HERE/scripts/verify-dongle-uf2.py:/workspaces/verify-dongle-uf2.py:ro" \
  --entrypoint bash builder /workspaces/build-right-daily-container.sh \
  2>&1 | tee "$FW/.local-artifacts/reports/$NAME-build.log"
