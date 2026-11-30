# T5-17 — LUOSHU keymap and three-role firmware set

All three files are local candidates, not hardware-accepted releases. Each UF2 is role-specific.

| UF2 | Role | Change | State |
|---|---|---|---|
| `prospector-dongle-t5-17-luoshu.uf2` | Dongle | Renames NUMNAV to LUOSHU; positions RIGHT immediately right of DOWN; moves COPY to the former LEFT position; removes WIN/GAME selectors from FN; keeps bilateral home-row mods with 280ms tapping and 250ms prior-idle | Build PASS; hardware acceptance pending |
| `prospector-left-t5-17-peripheral.uf2` | Left half | Rebuilt left BLE peripheral, same qwerty position reporting | Build PASS; hardware acceptance pending |
| `prospector-right-t5-17-angle25.uf2` | Right half | Existing daily 800 CPI / ATT3 / 8ms / clockwise 25° image; no diagnostics | UF2 reverified; hardware acceptance pending |

The three images were each checked against the nRF52840 UF2 bootloader limit (`0xAD000`). Dongle build reports 223,840 bytes RAM and image end `0xA4400`; left reports 37,808 bytes RAM and `0x54500`; right reports 38,616 bytes RAM and `0x56700`. No BLE settings reset was added. Do not flash the left or right file to the Dongle.

The LUOSHU name refers to the Luo Shu nine-square number pattern associated with directions. The left-hand arrow remap follows the requested key positions: prior COPY→UP, prior UP→DOWN, prior DOWN→LEFT, and prior RIGHT remains RIGHT immediately beside DOWN. The COPY shortcut moves to the prior LEFT position. FN retains the MAC shortcut; choose WIN/GAME in the Dongle device page.

Home-row mods remain on AOEU/HTNS because moving Command/Shift to FN would make them harder to reach. This candidate uses bilateral positional triggers and a 250ms recent-input tap window. It still needs real typing tests after pauses and during cross-hand chords.

Build/test note: Dongle and left peripheral built successfully in the pinned Docker/West environment. All three UF2s passed range verification. `test_input_modes.py` and `test_device_service.py` both passed inside the Docker builder. Their native C harnesses could not run on the macOS host because the local Xcode license has not been accepted. No device was flashed or tested in hardware.
