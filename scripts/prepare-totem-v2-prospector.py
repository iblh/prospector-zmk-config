#!/usr/bin/env python3
"""Prepare upstream TOTEM shields for a Prospector-central split build."""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path


PROSPECTOR_MODULE_REVISION = "1345b3e91e23b8686f2b8b3e121515c6b3e52e84"


def fail(message: str) -> None:
    raise SystemExit(f"TOTEM Prospector preparation failed: {message}")


def add_module_project(manifest_path: Path) -> None:
    manifest = manifest_path.read_text()
    if "  projects:" not in manifest or "  self:" not in manifest:
        fail(f"unexpected west manifest structure: {manifest_path}")
    projects_start = manifest.index("  projects:")
    self_start = manifest.index("  self:", projects_start)
    projects = manifest[projects_start:self_start]
    if re.search(r"(?m)^    - name: prospector-zmk-module\s*$", projects):
        fail("TOTEM manifest already contains prospector-zmk-module; review before proceeding")

    module = (
        "    - name: prospector-zmk-module\n"
        "      remote: iblh\n"
        f"      revision: {PROSPECTOR_MODULE_REVISION}\n\n"
    )
    manifest = manifest[:projects_start] + projects + module + manifest[self_start:]
    if not re.search(r"(?m)^    - name: iblh\s*$", manifest[:projects_start]):
        manifest = manifest[:projects_start] + (
            "    - name: iblh\n"
            "      url-base: https://github.com/iblh\n\n"
        ) + manifest[projects_start:]
    manifest_path.write_text(manifest)


TOTEM_DONGLE_OVERLAY = """/* TOTEM 38-key transform for a Prospector dongle central.
 * Matrix positions follow GEIGEIGEIST/zmk-config-totem's totem.dtsi (MIT).
 */
#include <dt-bindings/zmk/matrix_transform.h>

/ {
    chosen {
        zmk,kscan = &kscan0;
        zmk,matrix_transform = &default_transform;
    };

    kscan0: kscan_0 {
        compatible = "zmk,kscan-mock";
        columns = <0>;
        rows = <0>;
        events = <0>;
    };

    default_transform: keymap_transform_0 {
        compatible = "zmk,matrix-transform";
        columns = <10>;
        rows = <4>;
        map = <
            RC(0,0) RC(0,1) RC(0,2) RC(0,3) RC(0,4) RC(0,5) RC(0,6) RC(0,7) RC(0,8) RC(0,9)
            RC(1,0) RC(1,1) RC(1,2) RC(1,3) RC(1,4) RC(1,5) RC(1,6) RC(1,7) RC(1,8) RC(1,9)
            RC(3,0) RC(2,0) RC(2,1) RC(2,2) RC(2,3) RC(2,4) RC(2,5) RC(2,6) RC(2,7) RC(2,8) RC(2,9) RC(3,9)
            RC(3,2) RC(3,3) RC(3,4) RC(3,5) RC(3,6) RC(3,7)
        >;
    };

    central: bt_central {
        compatible = "zmk,ble-central";
        peripherals = <&totem_left_peripheral &totem_right_peripheral>;
    };

    totem_left_peripheral: bt_left {
        compatible = "zmk,ble-peripheral";
        local-name = "TOTEM_LEFT";
    };

    totem_right_peripheral: bt_right {
        compatible = "zmk,ble-peripheral";
        local-name = "TOTEM_RIGHT";
    };
};
"""

SHIELD_KCONFIG = """config SHIELD_TOTEM_DONGLE
    def_bool $(shields_list_contains,totem_dongle)
"""

SHIELD_DEFCONFIG = """if SHIELD_TOTEM_DONGLE

config ZMK_KEYBOARD_NAME
    default "TOTEM Prospector"

config ZMK_SPLIT_ROLE_CENTRAL
    default y

config ZMK_SPLIT
    default y

endif
"""

TOTEM_DONGLE_CONF = """CONFIG_ZMK_SPLIT=y
CONFIG_ZMK_SPLIT_ROLE_CENTRAL=y
CONFIG_ZMK_SPLIT_BLE_CENTRAL_PERIPHERALS=2
CONFIG_ZMK_SPLIT_BLE_CENTRAL_BATTERY_LEVEL_FETCHING=y
CONFIG_ZMK_SPLIT_BLE_CENTRAL_BATTERY_LEVEL_PROXY=y
"""

LEFT_PERIPHERAL_CONF = """CONFIG_ZMK_SPLIT_ROLE_CENTRAL=n
CONFIG_ZMK_USB=n
CONFIG_ZMK_KEYBOARD_NAME="TOTEM_LEFT"
CONFIG_ZMK_KEYBEACON=n
CONFIG_ZMK_KEYBEACON_CONNECTIVITY=n
CONFIG_ZMK_KEYBEACON_BATTERY=n
CONFIG_ZMK_KEYBEACON_HOST_LINK=n
"""

RIGHT_PERIPHERAL_CONF = """CONFIG_ZMK_SPLIT_ROLE_CENTRAL=n
CONFIG_ZMK_USB=n
CONFIG_ZMK_KEYBOARD_NAME="TOTEM_RIGHT"
"""

PROSPECTOR_CONF = """CONFIG_PROSPECTOR_RELEASE_TAG="TOTEM-PROSP"
CONFIG_PROSPECTOR_KEYMAP_LABEL="DVORAK"
CONFIG_PROSPECTOR_LEFT_PERIPHERAL_SLOT=0
"""


def write_new(path: Path, contents: str) -> None:
    if path.exists():
        fail(f"refusing to overwrite existing TOTEM Prospector file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents)


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: prepare-totem-v2-prospector.py <upstream-totem-config-dir>")

    root = Path(sys.argv[1]).resolve()
    config = root / "config"
    manifest = config / "west.yml"
    totem_keymap = config / "totem.keymap"
    if not manifest.is_file() or not totem_keymap.is_file():
        fail("upstream TOTEM config must contain config/west.yml and config/totem.keymap")

    add_module_project(manifest)
    shield = config / "boards/shields/totem_dongle"
    write_new(shield / "Kconfig.shield", SHIELD_KCONFIG)
    write_new(shield / "Kconfig.defconfig", SHIELD_DEFCONFIG)
    write_new(shield / "totem_dongle.overlay", TOTEM_DONGLE_OVERLAY)
    write_new(config / "totem_dongle.conf", TOTEM_DONGLE_CONF)
    write_new(config / "totem_dongle.keymap", totem_keymap.read_text())
    write_new(config / "totem_left_prospector.conf", LEFT_PERIPHERAL_CONF)
    write_new(config / "totem_right_prospector.conf", RIGHT_PERIPHERAL_CONF)
    write_new(config / "totem_dongle_prospector.conf", PROSPECTOR_CONF)

    repo = Path(__file__).resolve().parents[1]
    config_sources = (
        "dongle_prospector/dongle_prospector_common.conf",
        "dongle_prospector/dongle_prospector_no_sensor.conf",
        "dongle_prospector/dongle_prospector_touch.conf",
        "dongle_prospector/dongle_prospector_no_sensor.overlay",
        "dongle_prospector/dongle_prospector_touch.overlay",
        "dongle_prospector_layouts/dongle_prospector_layout_operator.conf",
    )
    for relative in config_sources:
        source = repo / "config" / relative
        destination = config / relative
        if not source.is_file():
            fail(f"required Prospector config not found: {source}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)

    print(
        "Prepared TOTEM Prospector build: left/right are BLE peripherals, "
        f"Prospector central uses prospector-zmk-module {PROSPECTOR_MODULE_REVISION}."
    )


if __name__ == "__main__":
    main()
