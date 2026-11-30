# T5-16 — key discovery and trackball direction candidates

Two independent candidates are provided. They target different boards and are built separately, so test one change at a time if you want to isolate the effect.

| UF2 | Target | Changes | State |
|---|---|---|---|
| `firmware/build/prospector-dongle-quick-find-caps.uf2` | Dongle only | Adds Caps Lock at FN / left home-row E; labels modes MAC/WIN; removes Command/Ctrl QWERTY letter morph; unifies MAC/WIN home-row timing at 220ms; USB Studio remains enabled | Build PASS; hardware acceptance pending |
| `firmware/build/prospector-right-daily-angle25.uf2` | Right keyboard only | 800 CPI, ATT3, 8ms, clockwise 25° motion mapping; keeps fractional motion and sampling-gap accumulation fixes; no diagnostic instrumentation | Build PASS; hardware acceptance pending |

T5-15 remains the Dongle rollback candidate; `prospector-right-daily.uf2` remains the right-side 15° rollback candidate. Do not flash either UF2 to the other board role.

## Dongle candidate

- SHA256: `3e99484a9ac86223cf9b5ea1d7e48d3b9f09419d36d2c3352b62ea3bcb206493`
- Build: `PROSPECTOR_BUILD_NAME=prospector-dongle-quick-find-caps`, keymap `touch_modes`, Studio USB enabled, West update skipped.
- RAM: 223,840 / 262,144 bytes; flash image ends at `0xA4400`, 35,840 bytes below the existing bootloader application limit.
- UF2 range verification and central startup-order check passed.
- Input-mode test static keymap assertions passed; its native C harness could not run because the local Xcode license is unaccepted. The firmware cross-build itself passed.
- Visible layer labels are `MAC`, `WIN`, and `GAME`. MAC/WIN always emit Dvorak letters, including with Command/Ctrl held; the old QWERTY modifier morph is removed. GAME remains QWERTY.
- MAC/WIN home-row mod-taps use 220ms tapping, 175ms quick-tap and 150ms prior-idle; the WIN group is reduced from 280ms to 220ms to match MAC.
- Caps Lock location: hold left thumb Space/FN, then press the left home-row physical position labeled E in MAC; it is the fourth key from the outside edge on the left home row.

## Right peripheral candidate

- SHA256: `bd22ea8c5b4f67cfe2d1b85a7bb84f41e2bacb0c4f33655c118d897921ec7f25`
- Driver base: `f6e234367b22508b5c0a6bcc82437c64f320089b`.
- RAM: 38,616 / 262,144 bytes; flash image ends at `0x56700`, 354,560 bytes below the existing bootloader application limit.
- UF2 range, 800 CPI, ATT3, 8ms, and diagnostic-disabled checks passed.
- Rotation is clockwise 25° in screen coordinates. The previous T5-13 daily UF2 at clockwise 15° is preserved for direct comparison.

Neither candidate has been flashed or physically accepted yet.
