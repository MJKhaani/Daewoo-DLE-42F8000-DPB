# Daewoo DLE-42F8000-DPB: firmware research

**Project:** MJK-OS  
**Last updated:** 2026-12-31  
**Goal:** Investigate a native AOSP/Android TV port for the existing mainboard while preserving broadcast TV, HDMI, remote, panel, audio and recovery functionality.

## Research index

- [Open-source app choices](open-source-apps.md) covers KitKat versions, licensing and the optional local test profile.
- [TV apps and remote navigation](tv-apps.md) compares the alpha.4 inventory with the features needed for daily TV use.
- [KitKat bring-up](kitkat.md) covers the initial build target and vendor integration checks.
- [Offline firmware comparison](offline-comparison.md) covers software revisions, kernel configuration, TV startup and panel defaults.
- [Hardware and stock firmware](hardware-and-firmware.md): device identifiers, observed properties and confidence levels.
- [Debugging and acquisition log](debugging.md): local shell, ADB, USB, engineering menu and file-export results.
- [Source and firmware references](sources.md): related GPL trees, MStar Edison references, stock firmware and other devices.
- [Firmware acquisition and SkyFactory](firmware-acquisition.md): exact archive link, activity discovery and offline extraction.
- [Factory menu access and network ADB](factory-menu-access.md): verified command, factory switch and running TCP listener.
- [SkyFactory APK analysis](skyfactory-analysis.md): verified activity, required StartScene extra, probable crash cause and vendor menu dependencies.
- [Porting roadmap](roadmap.md): safety gates and next steps.

## Current state

| Area | Status |
| --- | --- |
| Device identification | Confirmed from rear label |
| OEM and platform | Skyworth / MStar Edison confirmed by build properties |
| Chassis | 5M96T confirmed |
| Mainboard PCB | 5800-A5M96T-0P10 reported by a third-party firmware catalogue; not physically verified |
| Exact silicon | MSD6A901 candidate, not independently confirmed |
| Existing OS | AOSP Android 4.2.1, API 17, userdebug |
| Kernel | Linux 3.1.10 |
| Native settings | Accessible through a local terminal with explicit user 0 |
| Local shell | Working as unprivileged app UID |
| Root from application | Denied by stock su |
| Network ADB | TCP 5555 listening after factory switch; host verified, shell UID 2000 and stock su UID 0 |
| USB gadget | Android USB class absent in running sysfs |
| Factory application | APK inspected; factory menu and Adbd Enable switch confirmed on device |
| Stock recovery package | [Local upgrade package compared](firmware-acquisition.md), panel compatibility and rollback unverified |
| Related kernel / bootloader source | Edison source leads identified; exact board compatibility unverified |
| Original deleted GitHub repo | Not recovered |
| [Backup and live diagnostics](live-device.md) | All exposed eMMC regions captured privately, live consistency and restoration unverified |
| Custom ROM | KitKat alpha.4 system image built and published. No device flash or runtime verification. |

## Evidence policy

Direct observations from the user's screenshots are distinguished from external reports and hypotheses. The related Kogan source tree is not a verified replacement firmware. No claim of ROM compatibility or of installing persistent root is made.

The repository is public: raw photographs, serial numbers, personal network addresses, credentials, DRM keys, user data and proprietary firmware binaries are intentionally excluded. The public tree contains research notes, sanitized observations, links and offline analysis tools.
