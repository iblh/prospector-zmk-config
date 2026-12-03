#!/usr/bin/env python3
"""Apply the pinned KeyBeacon integration to a cloned upstream TOTEM config."""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path


ZMK_REVISION = "4dd95d7840eb3d5a3f59bb29fbf1ab054715ef85"
KEYBEACON_REVISION = "v1.2.1"
KEYBEACON_CONF = "totem_left_keybeacon.conf"


def fail(message: str) -> None:
    raise SystemExit(f"TOTEM KeyBeacon preparation failed: {message}")


def patch_manifest(path: Path) -> None:
    manifest = path.read_text()
    if "manifest:" not in manifest or "  projects:" not in manifest or "  self:" not in manifest:
        fail(f"unexpected west manifest structure: {path}")

    projects_start = manifest.index("  projects:")
    self_start = manifest.index("  self:", projects_start)
    projects = manifest[projects_start:self_start]
    zmk_start = re.search(r"(?m)^    - name: zmk\s*$", projects)
    if not zmk_start:
        fail("could not find the zmk project in upstream config/west.yml")
    next_project = re.search(r"(?m)^    - name:", projects[zmk_start.end():])
    zmk_end = zmk_start.end() + next_project.start() if next_project else len(projects)
    zmk_project = projects[zmk_start.start():zmk_end]
    revision_match = re.search(r"(?m)^(\s+revision:)\s+[^\n]+", zmk_project)
    if not revision_match:
        fail("could not find the ZMK revision in upstream config/west.yml")
    zmk_project = (
        zmk_project[:revision_match.start()]
        + f"{revision_match.group(1)} {ZMK_REVISION}"
        + zmk_project[revision_match.end():]
    )
    projects = projects[:zmk_start.start()] + zmk_project + projects[zmk_end:]

    keybeacon_block = (
        f"    - name: zmk-keybeacon\n"
        f"      remote: ykiewang\n"
        f"      revision: {KEYBEACON_REVISION}\n\n"
    )
    if re.search(r"(?m)^    - name: zmk-keybeacon\s*$", projects):
        fail("upstream manifest already contains zmk-keybeacon; review before proceeding")
    manifest = manifest[:projects_start] + projects + keybeacon_block + manifest[self_start:]

    if not re.search(r"(?m)^    - name: ykiewang\s*$", manifest[:projects_start]):
        manifest = manifest[:projects_start] + (
            "    - name: ykiewang\n"
            "      url-base: https://github.com/ykiewang\n\n"
        ) + manifest[projects_start:]
    path.write_text(manifest)


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: prepare-totem-v2-keybeacon.py <upstream-totem-config-dir>")

    root = Path(sys.argv[1]).resolve()
    config = root / "config"
    manifest = config / "west.yml"
    target_keymap = config / "totem.keymap"
    source_dir = Path(__file__).resolve().parents[1] / "config/keyboards/totem-v2"
    source_keymap = source_dir / "totem.keymap"
    source_conf = source_dir / KEYBEACON_CONF
    left_conf = config / "boards/shields/totem/totem_left.conf"

    for required in (manifest, target_keymap, left_conf, source_keymap, source_conf):
        if not required.is_file():
            fail(f"required file not found: {required}")

    patch_manifest(manifest)
    shutil.copyfile(source_keymap, target_keymap)

    existing = left_conf.read_text()
    if "CONFIG_ZMK_KEYBEACON" in existing or "# PROSPECTOR TOTEM V2 KEYBEACON" in existing:
        fail("upstream left-half config already contains KeyBeacon settings")
    with left_conf.open("a") as output:
        if existing and not existing.endswith("\n"):
            output.write("\n")
        output.write("\n# PROSPECTOR TOTEM V2 KEYBEACON\n")
        output.write(source_conf.read_text())

    print(f"Prepared TOTEM KeyBeacon with ZMK {ZMK_REVISION} and zmk-keybeacon {KEYBEACON_REVISION}.")


if __name__ == "__main__":
    main()
