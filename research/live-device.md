# Live device diagnostics, 2026-12-31

Stock V01.07.14. The connected ADB shell returned UID 2000 and stock `su 0 id` returned UID 0. This is distinct from the earlier application UID test. No remount, reboot or partition write was performed. Keep network ADB on a trusted isolated network.

## Hardware and vendor dependencies

- /proc/cpuinfo reports two ARMv7 processors, implementer 0x41, part 0xc09, variant 3, revision 0, NEON, Edison revision 0020. Exact commercial SoC remains unknown.
- /proc/meminfo reports 484640 KiB (473.3 MiB) visible to Linux. Physical RAM and reserved memory remain unconfirmed.
- Linux 3.1.10 #41 SMP PREEMPT, GCC 4.5.1 Sourcery G++ Lite 2010.09-50. Pulled and decompressed /proc/config.gz, confirmed CONFIG_MSTAR_EDISON=y.
- SurfaceFlinger reports 1920x1080 and ARM Mali-400 MP, ES-CM 1.1. Mali GLESv2 library present, runtime ES 2.0 compatibility untested. Loaded modules include mali, ump, mdrv_ir and rc_skyworth_tv.
- Edison HALs include gralloc, hwcomposer, primary audio, camera and sensors. System libraries include libMS_OMX_Core.so, libOMX.MS.* codecs, libmstarvdec.so, libtvmanager.so and libtvmanager_jni.so.
- init.edison.rc launches the running tvservice via logwrapper with /vendor/lib/preloadable_libiconv.so and /applications/bin/tvos. /applications links to /tvservice/applications. Trace these dependencies before changing the framework.

## eMMC 004G90

Live sysfs starts in 512-byte sectors, sizes from /proc/partitions. Stock recovery ramdisk etc/recovery.fstab agrees with the numbered devices. Live ext4 mount modes shown below.

| mmcblk0 partition | Start | MiB | Use |
|---|---:|---:|---|
| p1 | 14336 | 0.5 | misc |
| p2 | 15360 | 8 | recovery |
| p3 | 31744 | 4 | boot |
| p4 | 39936 | 600 | /system ro |
| p5 | 1268736 | 2200 | /data rw |
| p6 | 5774336 | 300 | /cache rw |
| p7 | 6388736 | 60 | /tvservice ro |
| p8 | 6511616 | 80 | /tvcustomer rw |
| p9 | 6675456 | 10 | /tvdatabase rw |
| p10 | 6695936 | 340 | /skydir rw, also /skyworth in recovery |

User area totals 3866624 KiB. Separate mmcblk0boot0 and boot1 are 2 MiB each. The Android boot partition is p3.

## Private image verification

Validated legacy shell newline conversion against the independently pulled config.gz. Two reads per partition matched byte for byte at full expected sizes. Saved SHA-256 manifest outside Git.

Both images are legacy U-Boot ARM Linux multi-images with valid header and payload CRC32, load and entry 0x40208000. Identical 3608024-byte first components precede ramdisks of 185265 bytes (boot) and 2868565 bytes (recovery). Both partitions contain additional non-padding bytes beyond the declared payload. Preserve full images. CRC success does not establish signature requirements or bootability.

## Live eMMC backup, 2026-12-31

The ignored backups/V01.07.14 directory contains 14 raw images plus two kernel configuration files. The split user area covers all 7733248 sectors (3776 MiB), including the first 7 MiB, p1 through p10 in numeric order and the final 166.5 MiB. The two additional 2 MiB hardware boot areas are separate. layout.txt records ordering and the concatenated SHA-256. All 16 files were reread and checked against SHA256SUMS. Seven ext4 signatures were confirmed.

The read-only capture used gzip streams checked for integrity and expected decoded lengths. For large offsets the reader checked the kernel file position before reading. Userdata resumed after network interruptions. The running TV could change writable filesystems throughout capture. Treat these images as sensitive, non-atomic evidence. Local checksums do not prove filesystem consistency or successful recovery. At capture time no restore or custom build had been tested. See the later [KitKat build inventory](tv-apps.md).

Next, verify independent recovery, identify calibration storage and compare vendor kernel sources against the captured configuration. See the [upgrade package comparison](firmware-acquisition.md).
