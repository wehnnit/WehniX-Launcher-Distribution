# WehniX Launcher distribution materials

This repository hosts internal automatic-updater assets and third-party source materials for WehniX Launcher releases. Proprietary launcher source remains private.

Download the installer from the [official WehniX Launcher releases](https://github.com/wehnnit/WehniX-Launcher/releases).

Release assets include the signed update feed, updater archive, third-party source archives, source indexes and checksums. The third-party source indexes describe the included materials and applicable licenses.

The renewal workflow verifies the existing feed against the pinned publisher key and preserves its release declarations. It requires the `WEHNIX_UPDATE_PRIVATE_KEY_B64` secret. Scheduled renewal remains inactive until the repository variable `WEHNIX_UPDATE_RENEWAL_ENABLED` is set to `true` after feed routing is ready.

## 1.1.43 update

Build `2027010203` changes launcher code only and reuses the authenticated 358-file resource catalogue (SHA-256 `d6a5bcad143448bdb14da3a701bf74a6afe7ec61668f8eba514122c70800d948`). It restores Wine and Linux diagnostic delivery with explicit attachment confirmation, adds diagnostic status and synthetic test reports, fixes Linux Stop/cleanup reporting and redaction, covers Linux diagnostic logging in Console Mode, fixes Steam Stop and uninstall state after ownership refresh, and removes duplicate offline setup sign-in buttons. The upgrade check starts with the 1.1.42 installer (SHA-256 `4d963aa5ca8c7fa49c5a8a18fd4f958a19cc9173c1ff9422004ede4fd1c45585`) and reuses the existing resource cache because the catalogue digest did not change. The helper source archives are unchanged.

## 1.1.42 update

Build `2027010202` changes launcher code and updates `Assets.car` with bundled Epic Games and GOG vector provider marks in the authenticated 358-file resource catalogue (SHA-256 `d6a5bcad143448bdb14da3a701bf74a6afe7ec61668f8eba514122c70800d948`). Google and GitHub sign-in opens without public preflight requests, Wine and Linux diagnostics require disclosure revision 3 and support Linux reports, and direct-store sign-in cancellation restores prior accounts. The upgrade check starts with the 1.1.41 installer (SHA-256 `2cd402bc66348677e6279b7b22282b0beb6f1b7b910f33a741dc2d223383ae3e`) and verifies a freshly materialized resource cache because the catalogue digest changed. The helper source archives `SteamContentHelper.Source.tar.gz` and `DirectStoreHelper.Source.zip` are unchanged.

## 1.1.41 update

Build `2027010201` changes launcher code and re-signs the two SteamSessionHost binaries in the authenticated 358-file resource catalogue. Steam, Epic and GOG account rows now use provider marks. Refresh and partial or metadata-incomplete messages identify the provider, and duplicate game-ID records retain the latest returned provider record. The catalogue digest is `58358aafd4efcbae6bbee0a68254b290cd3501f8816cb5ed63794ab140c7ba4d`.

## 1.1.40 update

Build `2027010101` includes Zstandard 1.5.7 for engine downloads. WehniX now unpacks Zstandard archives itself. This fixes Vulkan (FEX) installation and repair when the launcher is opened from Finder and cannot find an external `zstd` command. No Homebrew installation is required. The upgrade check starts with the 1.1.39 installer (SHA-256 `cd349307fa70220fd2bcc6ceceeed62c18b6c4695f9f3c215d0968d808bfdcf7`) and verifies reuse of the authenticated 358-file 1.1.38 resource catalogue (SHA-256 `f45587555c38ecf7e3161ef67ffcf86736bdc96cf548d2213386cbe02002d4b8`). The Steam and direct-store helper sources are unchanged.

## 1.1.39 update

Build `2026123102` changes launcher code only. Diagnostic logging now requires current Discord sharing consent and shares the sanitized 256 KB launch log (up to 320 KB upload) with the structured report; local-only logging is removed and older disclosure-revision consent fails closed. It reuses the authenticated 1.1.38 358-file resource catalogue (SHA-256 `f45587555c38ecf7e3161ef67ffcf86736bdc96cf548d2213386cbe02002d4b8`). The upgrade check starts with the 1.1.38 installer (SHA-256 `4aa43a90d610fc5794ed14b12f3b72fe109a9e45316530c280b521b19f47af20`) and reuses the existing resource cache.

The helper source companions are `SteamContentHelper.Source.tar.gz` and `DirectStoreHelper.Source.zip`.

## 1.1.38 update

Build `2026123101` adds opt-in Discord Wine diagnostics with explicit per-account consent and local-only logging. It also adds removal after license loss for Steam, Epic and GOG, recovery of interrupted removals and Steam depot 228986 support. Only `SteamContentHelper/SteamContentHelper.dll` changes in the 358-file catalogue (SHA-256 `f45587555c38ecf7e3161ef67ffcf86736bdc96cf548d2213386cbe02002d4b8`). The upgrade check starts with the 1.1.37 installer (SHA-256 `ff05dc973039a660b0749f9aae7b54b106a929468e2e892a18c9234eef2fa8bb`) and verifies the replacement and all 357 unchanged entries after removing the full donor.

The helper source companions are `SteamContentHelper.Source.tar.gz` and `DirectStoreHelper.Source.zip`.

## 1.1.37 update

Build `2026123001` uses a new 358-file catalogue (`b5d48742f21265bff5c76a0bc6ebe5a3d22ee472edc70d66218016e053ff3cc4`). The app supplies a new Steam content helper, direct-store helper and direct-store runtime manifest. The other 355 entries match 1.1.36. The update check starts with the 1.1.36 installer (SHA-256 `a677b1429494490f053cdff4cf0f8d32c73c2401b1945791cb0667a966bdfd2e`) and verifies the new cache after the full installer is removed.

The matching helper sources are `SteamContentHelper.Source.tar.gz` and `DirectStoreHelper.Source.zip`. Vulkan (FEX) is an opt-in beta assembled on the Mac from Mach9 v0.4.0, the Voile v26.3.0-28 bridge and MetalVulkan v14.0. The updater contains the notices; it does not contain those runtime archives.

## 1.1.36 update

The 1.1.36 app update changes launcher code only. It reuses the authenticated 1.1.35 358-file resource catalogue (`e573efcc60c98aa21106e7cfcbedaa290878154266b1469c9ed59364cfe062a6`), including the 11.21.17 `wow64cpu.dll` overlay module. No engine payload, helper archive, license notice or third-party corresponding-source material changed; the wow64cpu source archive from 1.1.35 and the controller, Mullion and MTLD3D materials below remain applicable. The published 1.1.35 installer SHA-256 is `6d57ec5b5b533108b307d5dcafbd2d382bc8b8edd3c092711d2b13a6ee760652`.

## 1.1.35 update

The 1.1.35 app update changes launcher code and the 11.21.17 engine overlay. The authenticated resource catalogue now contains 358 files (`e573efcc60c98aa21106e7cfcbedaa290878154266b1469c9ed59364cfe062a6`). The same 11.21.17 engine version and build identity gain a third overlay module, `lib/wine/x86_64-windows/wow64cpu.dll`, with the Rosetta 2 32-to-64-bit transition workaround; the base 11.21.16 archive and the controller libraries are unchanged. Corresponding source for the patched module is published alongside the public 1.1.35 installer as `wx-wine-11.21.17-wow64cpu-sources.tar.gz` (SHA-256 `feabeb208c9c7974d72c3a6b6d41e695efe161ad02d80a2430b5ee8ef9374a8a`). The controller source archive from 1.1.4, the Mullion materials and the MTLD3D module sources below remain applicable.

## 1.1.34 update

The 1.1.34 app update changes launcher code only. It reuses the authenticated 1.1.33 357-file resource catalogue (`434ae4278ec1f2e8123fe31998aec65c36022b1e215e028640b3eec72de9ef1c`). No engine payload, helper archive, license notice or third-party corresponding-source material changed; the Mullion and Wine module source materials below remain applicable.

## Mullion in 1.1.33

Mullion is optional. Its independent ARM64 Wine and FEX runtime is assembled locally from [Mach9 v0.4.0](https://github.com/athei/mach9/releases/tag/v0.4.0), [Mullion v0.6-alpha](https://github.com/dttdrv/mullion/releases/tag/v0.6-alpha), the Steam bridge from [Voile v26.3.0-28](https://github.com/Zagrios/Voile/releases/tag/v26.3.0-28) and the same three Wine modules linked below. The app update contains no Mullion binaries. [Mullion source, license and build instructions](https://github.com/dttdrv/mullion/tree/f72fbd72085a84f73190893e5775865c5c7a45b6)

| Item | SHA-256 |
| --- | --- |
| Upstream `mullion-v0.6-alpha.tar.gz` | `36b134c6db0fc0257cceb44ae3f972650a1009686e11413a3501ded4a560ced1` |
| Installed `share/wehnix/mullion.json` inventory | `bf6b74bb289c207259fb2704258561e67ac4be39d317e867e738fee5c72ae40a` |

## Wine modules and MTLD3D in 1.1.25

The [module archive](https://github.com/wehnnit/WehniX-Launcher-Distribution/releases/download/v1.1.25/WehniX-MTLD3D-0.4.0-wx1.tar.gz) contains three modified Wine ntdll modules, an inventory and license notices. The [corresponding Wine source](https://github.com/wehnnit/WehniX-Launcher-Distribution/releases/download/v1.1.25/WehniX-MTLD3D-0.4.0-wx1-Wine-sources.tar.gz) includes the patch, build recipe and rebuild instructions in NOTICE.txt. The launcher downloads Mach9, MTLD3D and the Voile bridge from the upstream projects on demand.

| Archive | SHA-256 |
| --- | --- |
| Modules | `3474935bb79103d8226a57b826d129356af9cd1e5880c38108c7233c9db4d9e6` |
| Wine source | `11a573094e661877a96a716a4eb7917d3847ffee2cc1fac1dd701a7558710950` |
