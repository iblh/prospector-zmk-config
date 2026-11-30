#!/usr/bin/env bash
set -euo pipefail
cd /workspaces/zmk
west zephyr-export
ROOT="$PWD"
ANGLE="${PROSPECTOR_POINT_ANGLE_DEG:-15}"
NAME="${PROSPECTOR_RIGHT_DAILY_NAME:-prospector-right-daily}"
STAGE="$ROOT/build/$NAME-config"
MARKER="$STAGE/.generated-by-prospector-right-daily"
DRIVER="$ROOT/build/$NAME-driver"

if [ -e "$STAGE" ] && [ ! -f "$MARKER" ]; then
  echo "Refusing to replace unmarked config: $STAGE" >&2; exit 1
fi
if [ -e "$STAGE" ]; then rm -rf "$STAGE"; fi
mkdir -p "$STAGE"
cp -R "$ROOT/config/." "$STAGE/"
touch "$MARKER"
for f in "$ROOT"/config/charybdis/*.conf; do
  if [ -f "$f" ]; then cp "$f" "$STAGE/$(basename "$f")"; fi
done
cp "$ROOT/config/keymaps/qwerty.keymap" "$STAGE/charybdis_right_dongle.keymap"
cat > "$STAGE/right-daily.conf" <<'EOF'
# Stable right peripheral settings, explicitly pinned for this candidate.
CONFIG_BT_ATT_TX_COUNT=3
CONFIG_PMW3610_ALT_REPORT_INTERVAL_MIN=8
EOF
python3 "$ROOT/local-build/trackball-profile/prepare_daily_driver.py" \
  --source "$ROOT/zmk-pmw3610-driver" --output "$DRIVER" --angle "$ANGLE"
WEST_MODULES="$(python3 - <<'PY'
from pathlib import Path
import subprocess
projects = subprocess.check_output(['west', 'list', '-f', '{abspath}'], text=True).splitlines()
replace = Path('/workspaces/zmk/zmk-pmw3610-driver').resolve()
print(';'.join(str(Path(path).resolve()) for path in projects if Path(path).resolve() != replace))
PY
)"

west build -p auto -s zmk/app -d "$ROOT/build/$NAME" -b 'nice_nano//zmk' -- \
  "-DZEPHYR_MODULES=$WEST_MODULES" \
  "-DZMK_CONFIG=$STAGE" \
  "-DZMK_EXTRA_MODULES=$ROOT/boards;$DRIVER;/workspaces/prospector-local-module" \
  -DSHIELD=charybdis_right_dongle \
  "-DEXTRA_CONF_FILE=$STAGE/right-daily.conf"

CONFIG="$ROOT/build/$NAME/zephyr/.config"
grep -qx 'CONFIG_BT_ATT_TX_COUNT=3' "$CONFIG"
grep -qx 'CONFIG_PMW3610_ALT_REPORT_INTERVAL_MIN=8' "$CONFIG"
if grep -Eq '^CONFIG_(PROSPECTOR_PIPELINE_PROFILE|PROSPECTOR_PIPELINE_CADENCE|PROSPECTOR_BLE_TX_TRACE|PROSPECTOR_HCI_TRACE)=y$' "$CONFIG"; then
  echo 'Diagnostic instrumentation unexpectedly enabled' >&2; exit 1
fi
python3 /workspaces/verify-dongle-uf2.py "$ROOT/build/$NAME/zephyr/zmk.uf2"
python3 - "$ROOT/build/$NAME-driver/daily-driver-manifest.json" "$ROOT/build/$NAME/driver-manifest.json" <<'PY'
import json, sys
from pathlib import Path
config = Path(sys.argv[1])
manifest = json.loads(config.read_text())
assert manifest['rotation_degrees_clockwise'] == int(__import__('os').environ.get('PROSPECTOR_POINT_ANGLE_DEG', '15'))
Path(sys.argv[2]).write_text(json.dumps(manifest, indent=2) + '\n')
PY
if [ "$ANGLE" = 15 ]; then
  OUT="$ROOT/build/prospector-right-daily.uf2"
else
  OUT="$ROOT/build/$NAME.uf2"
fi
cp "$ROOT/build/$NAME/zephyr/zmk.uf2" "$OUT"
python3 /workspaces/verify-dongle-uf2.py "$OUT"
echo "SUCCESS UF2: $OUT"
