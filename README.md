# WehniX Launcher distribution materials

This repository hosts internal automatic-updater assets and third-party source materials for WehniX Launcher releases. Proprietary launcher source remains private.

Download the installer from the [official WehniX Launcher releases](https://github.com/wehnnit/WehniX-Launcher/releases).

Release assets include the signed update feed, updater archive, third-party source archives, source indexes and checksums. The third-party source indexes describe the included materials and applicable licenses.

The renewal workflow verifies the existing feed against the pinned publisher key and preserves its release declarations. It requires the `WEHNIX_UPDATE_PRIVATE_KEY_B64` secret. Scheduled renewal remains inactive until the repository variable `WEHNIX_UPDATE_RENEWAL_ENABLED` is set to `true` after feed routing is ready.

## Optional MTLD3D runtime in 1.1.25

The [module archive](https://github.com/wehnnit/WehniX-Launcher-Distribution/releases/download/v1.1.25/WehniX-MTLD3D-0.4.0-wx1.tar.gz) contains three modified Wine ntdll modules, an inventory and license notices. The [corresponding Wine source](https://github.com/wehnnit/WehniX-Launcher-Distribution/releases/download/v1.1.25/WehniX-MTLD3D-0.4.0-wx1-Wine-sources.tar.gz) includes the patch, build recipe and rebuild instructions in NOTICE.txt. The launcher downloads Mach9, MTLD3D and the Voile bridge from the upstream projects on demand.

| Archive | SHA-256 |
| --- | --- |
| Modules | `3474935bb79103d8226a57b826d129356af9cd1e5880c38108c7233c9db4d9e6` |
| Wine source | `11a573094e661877a96a716a4eb7917d3847ffee2cc1fac1dd701a7558710950` |
