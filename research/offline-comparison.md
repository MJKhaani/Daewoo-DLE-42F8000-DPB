# Offline firmware comparison

## Which baseline to use

Keep the TV backup's framework, native TV software, configuration and boot scripts together for the first stock-based prototype. The supplied upgrade package is useful for comparing the kernel and packaging. Its shared V01.07.14 label hides two different software revisions.

| Property | TV backup | Local MstarUpgrade.bin |
|---|---|---|
| Build date | 2015-02-25 | 2016-11-11 |
| Skyworth version | 1.0.10 | 1.0.0 |
| Software number | 5M96T002S001110 | 5M96T002S001100 |
| Revision | JB:3552_App:3557 | JB:3442_App:3440 |

Both system build.prop and recovery default.prop give these values. The package has a later date but lower revision numbers. The date alone cannot establish an upgrade path.

## Component comparison

- The four kernel payloads in backup and package boot and recovery match byte for byte. All four embedded Linux configurations decompress to the exact saved kernel.config. This gives a reproducible configuration target. Source revision and toolchain compatibility still need verification.
- Compared newc paths, contents, modes and owner IDs for 21 boot entries and 99 recovery entries. Boot differs in init and sbin/adbd. Recovery also differs in default.prop and sbin/recovery. The binary differences in those ramdisks are confined to the .gnu_debuglink section. The startup scripts match.
- The sampled Edison hardware composer, gralloc and primary audio HALs, tvosAddition and libtvmanager_jni.so also differ only in .gnu_debuglink. The Mali kernel module and libtvmanager.so match exactly.
- framework.jar contains different classes.dex bytecode. The applications/bin/tvos executable differs in .text and multiple data sections. These findings justify keeping the original pair together. They do not establish which behavior changed.

## TV startup and panel configuration

The backup boot ramdisk's init.edison.rc mounts p7 read-only at /tvservice. It links /lib to std_lib/lib under that mount, /vendor/lib to mslib, /applications to applications and /config to config. The tvservice launch uses /system/bin/logwrapper and preloads /vendor/lib/preloadable_libiconv.so. Its library search path is /applications/bin, /vendor/lib, /vendor/lib/utopia and /config, in that order.

- tvos depends on ld-linux.so.3, libc.so.6, DirectFB and MStar libraries for panel, audio, CEC, video and tuner support. Preserve this separate Linux runtime alongside Android.
- Android's tvosAddition and libtvmanager_jni.so depend on libbinder.so and libtvmanager.so. The JNI bridge also needs libandroid_runtime.so. The display HAL depends on libutopia.so and vendor picture and video services. These are direct ELF dependencies. Loading and IPC behavior remain untested.
- In the p7 image, config/sys.ini disables project-ID selection and names config/model/Customer_1.ini. That file references config/board.ini and config/panel/FullHD_CMO216_H1L01.ini. All four files match the package. This static default does not identify the physical panel or exclude runtime overrides. Preserve the original settings.
- p8 supplies /Customer and p9 supplies /Database. p10 mounts at /skydir and includes factorysetup.db. Directory names and configuration references alone do not establish where every calibration value is stored.

## Recovery caveat

The two 2 MiB hardware boot dumps are identical to each other and to the first 2 MiB of prefix.img. The equality is reproducible from local files. It could reflect duplicated data or how the device exposes storage. Independent bootloader recovery remains unproven. The prefix does not contain the standard EFI PART signature. Do not infer a safe partition rewrite from the package script.

## Reproduction and limits

Run `python -B tools/compare_stock.py` from the repository root with Python 3.11+ and 7-Zip on PATH. Keep the original backup directory and one [matching upgrade package](firmware-acquisition.md) under ignored backups/. Allow 660 MiB for temporary filesystem images. The script checks the package hash, compares boot and recovery, and reads selected files from system and tvservice. It never executes package commands or extracted binaries. The local report is backups/offline-comparison.txt.

The startup and panel notes also use manual inspection of init.edison.rc and the INI paths above. Use `7z x -so backups/V01.07.14/tvservice.img config/sys.ini` and repeat with the referenced paths. This is a sampled comparison. No userdata analysis, flash, boot test or restore test was performed.

## Stock image reconstruction

The [offline reconstruction tool](../tools/rebuild_stock.py) reproduced both complete V01.07.14 partitions byte for byte. The saved outputs also passed an independent SHA-256 check against the private backup manifest.

| Partition | Compressed ramdisk | Header plus payload | Full partition |
|---|---:|---:|---:|
| boot | 185,265 bytes | 3,793,365 bytes | 4 MiB |
| recovery | 2,868,565 bytes | 6,476,665 bytes | 8 MiB |

The tool reserializes newc records with the original metadata, ordering and file contents. Both archives match with four-byte record alignment and final padding to 256 bytes. Classic zlib level 6 with a zero-time Unix gzip header reproduces both streams. Python 3.14 with zlib-ng and local GNU gzip produced different compressed bytes in testing.

Run from the repository root with the original backup directory and SHA256SUMS present. The default command verifies in memory.

```sh
python -B tools/rebuild_stock.py
```

If the compressor differs, supply a trusted local classic zlib shared library. This PowerShell example uses the tested Scoop installation of Git for Windows.

```powershell
python -B tools/rebuild_stock.py --zlib "$HOME/scoop/apps/git/current/mingw64/bin/zlib1.dll"
```

Append `--save` to create a new ignored `backups/stock-roundtrip/` directory. Existing output directories are refused.

The tool rebuilds the multi-image length table and both U-Boot CRCs. It reuses the original kernel binary, header metadata and all bytes beyond the declared payload. This checks stock packaging only. Kernel compilation, modified payload acceptance, the outer upgrade package and actual recovery remain untested.
