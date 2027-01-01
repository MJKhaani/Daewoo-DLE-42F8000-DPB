<div align="center">

# 📺 MJK-OS

**Custom Android firmware research for the Daewoo DLE-42F8000-DPB**

![Stage](https://img.shields.io/badge/target-Android_4.4.4-0969da)
![Platform](https://img.shields.io/badge/platform-MStar_Edison-7957d5)
![Stock Android](https://img.shields.io/badge/stock_Android-4.2.1-238636)
![Kernel](https://img.shields.io/badge/Linux-3.1.10-475569)

[Open-source apps](research/open-source-apps.md) · [TV app checklist](research/tv-apps.md) · [Research index](research/README.md) · [Firmware comparison](research/offline-comparison.md) · [Roadmap](research/roadmap.md) · [Source leads](research/sources.md)

</div>

## 🎯 What we're building

MJK-OS explores how to run a newer Android system on the TV's original mainboard while keeping broadcast channels, HDMI input switching, the infrared remote, display controls, audio and standby working.

Our first upgrade target is **[Android 4.4.4 KitKat](research/kitkat.md)**. We reproduced the stock boot and recovery images byte for byte. The [alpha.4 build](https://github.com/MJKhaani/Daewoo-DLE-42F8000-DPB/actions/runs/53035946969) passed filesystem validation and published an engineering image. It includes the generic Launcher2. The [alpha.5 app profile](research/open-source-apps.md#alpha5-test-images) includes Simple TV Launcher, Amaze File Manager, VLC and LeanKeyboardF. An optional private overlay adds four original TV apps for compatibility testing. Inputs and Live TV still require board-specific integration. Vendor library compatibility and boot testing remain open. Android 5.1.1 is the next candidate if KitKat proves stable.

> [!WARNING]
> **No flashable ROM is available.** We haven't tested a restore. The upgrade package we examined recreates the partition table and erases user data and TV settings. Even a matching model name and build label don't establish that a package is safe to install.

[GitHub Actions](https://github.com/MJKhaani/Daewoo-DLE-42F8000-DPB/actions/workflows/kitkat.yml) builds an experimental system image on version tags or manual dispatch. [Build details](research/kitkat.md#github-actions)

## 🛠️ Flashing MJK-OS and restoring stock

> [!CAUTION]
> **Stop before writing to the TV.** The current build target produces an engineering `system.img` for offline inspection. It lacks the TV integration and a tested installer. We have not demonstrated recovery with Android unavailable. Keep a working TV on stock firmware.

### Before either procedure

1. Record the exact model, chassis, physical board revision, customer ID, panel ID and installed software number. Compare them with the [hardware notes](research/hardware-and-firmware.md) and the release's supported variants. The product name alone is insufficient.
2. Keep two private copies of **this TV's** original backup, including its partition layout, factory settings and calibration data. From the directory containing the **stock** `SHA256SUMS`, run `tr -d '\r' < SHA256SUMS | sha256sum -c -` in Linux or Git Bash to handle Windows line endings. Require all 16 entries to pass. A checksum verifies stored bytes. The TV was running during capture, so filesystem consistency remains unproven.
3. Establish that the exact board can enter a documented recovery environment independently of the installed Android system. Confirm the recovery environment can read your backup media and identify the correct partitions **without writing**. If this cannot be verified, stop.

### Installing a new ROM

1. Keep the downloaded release separate from the backup. Check the release notes for an explicit flash-ready designation, supported panel and board, installation method and tested rollback instructions.
2. From the extracted release directory, verify `sha256sum -c SHA256SUMS`. To inspect the engineering image on Linux, use `e2fsck -fn system.img` while it is unmounted. Both checks must pass. Neither demonstrates bootability.
3. **Current stopping point.** No release meets step 1. Do not rename a raw image to `MstarUpgrade.bin` or `update.zip`, sideload it, or overwrite a mounted partition. When a flash-ready release exists, use only its version-specific installer and partition list.
4. After a supported installation, check the panel and backlight, remote, audio, HDMI, tuner, standby and cold boot before restoring personal data.

### Restoring the original firmware

- **If the TV still runs stock**, leave it in place. A factory reset clears settings and user data. It cannot reinstall a replaced system partition.
- **If only the system partition was changed**, the recovery candidate is the original 600 MiB `system.img` from that same TV. The [stock recovery map](research/live-device.md) identifies system as p4. Confirm the live layout and use a tested recovery tool with the target unmounted. Verify the restored bytes against the original digest before booting. A system-only restore cannot reverse changes to boot, recovery or the partition table.
- **If Android cannot boot or the layout changed**, preserve the backups and obtain the board- and panel-specific service recovery procedure. Supply the exact identifiers and the list of changed partitions to the service technician. The [local MStar upgrade package](research/firmware-acquisition.md) has a different software revision, recreates partitions and erases settings. It is not a verified rollback image. Never substitute another unit's boot or calibration data.

The stock recovery binary contains an ADB update menu string. We have not verified its entry sequence, accepted update format or signature requirements. No generic fastboot or USB button sequence has been validated.

## ⚡ Faster KitKat builds

After changing the Android source revision or build configuration, run **KitKat build → Run workflow → main** once to populate the shared compiler and native WebView caches. Select **clean** for an independent rebuild from source. This manual run does not publish a release. Subsequent tags can read the default branch's caches. See [cache behavior and persistent Linux builds](research/kitkat.md#incremental-builds).

## 🔬 What we found

### One build label, two software revisions

Both images identify themselves as Android 4.2.1 build `V01.07.14`. The backup and the upgrade package tell different stories once we inspect the components.

| Evidence | TV backup | Local upgrade package |
|---|---|---|
| Build date | 25 Feb 2015 | 11 Nov 2016 |
| Skyworth version | 1.0.10 | 1.0.0 |
| Software number | `5M96T002S001110` | `5M96T002S001100` |

The boot and recovery images all contain the **same kernel**, and each embedded configuration matches the one saved from the running TV. The Android framework bytecode and the native TV executable differ. We'll keep the backup's framework and TV software together for the first prototype. [See the component comparison](research/offline-comparison.md).

### How Android and the TV software fit together

The stock startup script mounts a separate TV partition and sets up the library paths that the native TV service needs. A replacement system must preserve these paths and the interfaces between Android and the TV software.

| Layer | What we verified |
|---|---|
| Android | `tvosAddition` and the TV manager JNI bridge depend on Binder and `libtvmanager.so`. |
| Native TV service | `/applications/bin/tvos` uses a separate Linux runtime, DirectFB and MStar libraries for functions including panel control, audio and video decoding. |
| TV configuration | The panel defaults match across the two images. The active physical panel and any runtime overrides still need verification. |

### Hardware and backup coverage

| Component | Observed on the TV |
|---|---|
| Platform | Skyworth 5M96T chassis, MStar Edison, dual-core ARM Cortex-A9 |
| Display and graphics | 1920 × 1080, Mali-400 MP |
| Memory | 473.3 MiB visible to Linux. Total physical RAM remains unconfirmed. |
| Storage | 3,776 MiB eMMC user area, including a 600 MiB system partition |
| Boot format | U-Boot multi-images with a kernel and compressed ramdisk |

We captured all ten named partitions, the surrounding storage and both exposed hardware boot areas. The local checksums passed. The TV was running during capture, so writable filesystems may have changed. Both hardware boot dumps also match the first 2 MiB of the user area. **Independent bootloader recovery remains unverified.** [Review the partition map and backup checks](research/live-device.md).

## 🧭 Explore the research

| Start here | What you'll find |
|---|---|
| [Hardware identification](research/hardware-and-firmware.md) | Model, build properties and open questions about the board |
| [Debugging log](research/debugging.md) · [Factory menu](research/factory-menu-access.md) · [SkyFactory analysis](research/skyfactory-analysis.md) | How we obtained shell access and verified the factory settings |
| [Firmware acquisition](research/firmware-acquisition.md) | Package provenance, checksum and upgrade behavior |
| [Source references](research/sources.md) | Candidate kernel and bootloader trees and their limitations |
| [Porting roadmap](research/roadmap.md) | Build prerequisites, recovery checks and hardware tests |

## 🧰 Reproduce the offline comparison

The [comparison script](tools/compare_stock.py) runs with the TV **powered off**. It needs Python 3.11+, `7z` on your PATH, about 660 MiB of temporary space and the specific private images used in this investigation.

<details>
<summary>Local file layout and command</summary>

From the repository root, place the matching files under the ignored `backups/` directory.

```text
backups/
├── MstarUpgrade.bin
└── V01.07.14/
    ├── SHA256SUMS
    ├── kernel.config
    ├── boot.img
    ├── recovery.img
    ├── system.img
    ├── tvservice.img
    ├── boot0.img
    ├── boot1.img
    └── prefix.img
```

The package can also be in a subdirectory. Keep exactly one copy named `MstarUpgrade.bin` under `backups/`.

```sh
python -B tools/compare_stock.py
```

The script checks the package hash, reads the boot and recovery archives, and compares selected system and TV files. It prints results locally without executing firmware binaries or upgrade commands.

</details>

Raw images, proprietary firmware, credentials and personal data stay out of Git. Please share only sanitized findings when contributing.

## 🚧 Next milestones

- [ ] Compare candidate Edison kernel sources with the verified kernel configuration.
- [x] [Repack stock boot and recovery offline](research/offline-comparison.md#stock-image-reconstruction) and verify exact equality.
- [ ] Locate calibration data and verify a recovery path independent of Android before any flash test.
- [ ] Test the TV interfaces against a candidate Android framework and document compatibility.
