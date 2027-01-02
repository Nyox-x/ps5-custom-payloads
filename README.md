# Nyox Custom PS5 Payloads

Auto-synced custom repository for **PS5 Payload Manager (`pldmgr`)**, updated automatically via GitHub Actions.

## Add to PS5 Payload Manager

1. Open `pldmgr` dashboard (`http://<PS5-IP>:8084`).
2. Go to **Settings -> Manage Sources -> Add Source**.
3. Paste: `https://github.com/Nyox-x/ps5-custom-payloads/releases/download/catalog/payloads.json`

## Tracked Payloads (16)

_Last synced: 2027-01-02 06:39 UTC_

| ID | Name | Version | Updated | Upstream |
| :--- | :--- | :--- | :--- | :--- |
| `ps5-cooling-system-center` | PS5 Cooling System Center Pro | `v2.17.9` | 2027-01-02 | [strongt1me/ps5-cooling-system-center-pro](https://github.com/strongt1me/ps5-cooling-system-center-pro/releases) |
| `ps5-fgng-lsfg4` | FGNG LSFG4 Variant | `v1.0.1` | 2026-12-31 | [Swordpdf/ps5-fgng](https://github.com/Swordpdf/ps5-fgng/releases) |
| `ps5-fgng` | FGNG (PS5 Frame Generation) | `v1.0.1` | 2026-12-31 | [Swordpdf/ps5-fgng](https://github.com/Swordpdf/ps5-fgng/releases) |
| `ps5-cleanup` | PS5 Cleanup | `v2.0` | 2026-12-31 | [xXBneutzerNameXx/PS5-Cleanup](https://github.com/xXBneutzerNameXx/PS5-Cleanup/releases) |
| `prosperomgr` | ProsperoMgr | `v1.2.2` | 2026-12-27 | [notmaj0r/ProsperoMgr](https://github.com/notmaj0r/ProsperoMgr/releases) |
| `vicetuner` | ViceTuner | `v2.4.4` | 2026-12-26 | [HSgod/ViceTuner](https://github.com/HSgod/ViceTuner/releases) |
| `hearbridge-ps5` | HearBridge PS5 (Bluetooth Audio) | `v1.5.3` | 2026-12-25 | [X-F1REBALL-X/HearBridge-PS5](https://github.com/X-F1REBALL-X/HearBridge-PS5/releases) |
| `breeze` | Breeze (Fan Control) | `v1.9.2` | 2026-12-25 | [MiladRTX/Breeze](https://github.com/MiladRTX/Breeze/releases) |
| `ps5-vicefx` | ViceFX (FSR4 + FrameGen) | `v1.1.2` | 2026-12-24 | [windystrife/ps5-vicefx](https://github.com/windystrife/ps5-vicefx/releases) |
| `syslang-zh-hant` | SysLang (繁體中文) | `v0.4b` | 2026-12-22 | [owendswang/ps5-syslang](https://github.com/owendswang/ps5-syslang/releases) |
| `syslang-zh-hans` | SysLang (简体中文) | `v0.4b` | 2026-12-22 | [owendswang/ps5-syslang](https://github.com/owendswang/ps5-syslang/releases) |
| `lpz-framegen` | LPZ Framegen | `v2.0` | 2026-12-16 | [Lilpez/LPZ-Framegen](https://github.com/Lilpez/LPZ-Framegen/releases) |
| `ps5-litejb` | PS5-LiteJB | `v1.0.3` | 2026-12-10 | [Edigax/PS5-LiteJB](https://github.com/Edigax/PS5-LiteJB/releases) |
| `vi-patch` | VI-Patch | `v1.9.5` | 2026-12-06 | [ZiZc3/VI-Patch](https://github.com/ZiZc3/VI-Patch/releases) |
| `ntfs-browser` | PS5 NTFS Browser | `v1.4.0` | 2026-11-22 | [abcde6543/PS5-NTFS-BROWSER](https://github.com/abcde6543/PS5-NTFS-BROWSER/releases) |
| `hearbridge-browser` | HearBridge Browser | `v1.0.1-beta` | 2026-10-13 | [X-F1REBALL-X/HearBridge-Browser](https://github.com/X-F1REBALL-X/HearBridge-Browser/releases) |

## Adding or Removing a Plugin

Edit `sources.json` (even directly in the GitHub web editor) and commit. GitHub Actions will automatically re-sync `payloads.json`.
