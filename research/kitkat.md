# Android 4.4.4 bring-up

The first upgrade target is AOSP Android 4.4.4 (API 19), using the [sky6369 product](../device/daewoo/sky6369/). Android 5.1.1 is the next candidate after TV functionality and stability have been demonstrated. No Google services or Android TV certification are assumed.

## First build experiment

The first output is an engineering system.img for offline inspection. This product inherits full_base, requests low-RAM mode and uses the stock density of 160. It excludes kernel, recovery and bootloader builds. The product name differs from stock sky_6369 so output stays distinct. The 4096-byte image alignment is provisional.

The following build recipe is untested. Use an isolated Linux build environment with a matching legacy toolchain and a clean Android 4.4.4 source checkout. Record the exact manifest revision and toolchain before compiling. Run from the AOSP root with MJK pointing to this repository. Use a fresh destination.

```bash
mkdir -p device/daewoo
cp -R "$MJK/device/daewoo/sky6369" device/daewoo/
source build/envsetup.sh
lunch mjk_sky6369-userdebug
make -j4 systemimage
```

Keep output outside Git. A generic system image is missing the Daewoo init integration, vendor libraries, TV framework changes and verified security policy. Do not flash it.

## Checks on the backup host

Run from the MJK-OS root with Python 3.11+, 7-Zip and the local V01.07.14 backup. The checker compares the CPU ABI, platform, density, kernel features and partition sizes. It reads only file sizes for userdata and cache.

```sh
python -B tools/check_kitkat.py
python -B tools/check_kitkat.py --system-image /path/to/system.img
```

The optional check uses raw size or the expanded size declared in an Android sparse header. A size pass establishes only that the image fits the 600 MiB partition.

The first run recorded 406 module/symbol pairs in ignored backups/V01.07.14/kitkat-imports.tsv. These are strong undefined dynamic symbols across tvosAddition, libtvmanager, libtvmanager_jni and the Edison graphics composer, gralloc and primary audio HALs. The TV manager imports Android Binder Parcel methods. Check the exact C++ symbols against KitKat exports before mixing Android libraries. Symbol presence alone cannot prove ABI compatibility.

## Integration gates

1. **Kernel and policy.** The saved kernel enables Binder, ashmem, NEON and sync. CONFIG_SECURITY, CONFIG_AUDIT and CONFIG_EXT4_FS_SECURITY are disabled. SELinux support is absent. Identify matching kernel sources and implement and test the required policy and filesystem labeling. Preserve the original backups.
2. **Graphics.** ION is disabled. The stock allocator imports Mali and UMP libraries. Establish buffer sharing and display composition with the retained drivers before assuming a different allocator will work.
3. **TV services.** Preserve the separate Linux runtime, mounts and library paths described in the [stock comparison](offline-comparison.md). Audit Binder interfaces, JNI registration and framework changes.
4. **Recovery and validation.** Verify an independent rollback path before any device test. Validate panel, audio, HDMI, tuner, remote, standby and memory use on KitKat before moving to the next Android release.

## GitHub Actions

The [branch checks](../.github/workflows/checks.yml) run separately on branch pushes. Pushing a new v-prefixed tag or choosing Run workflow in [KitKat build](../.github/workflows/kitkat.yml) runs the same checks followed by a full system build. Only a successful tag build creates a public GitHub prerelease. Manual builds upload artifacts without publishing a release.

The first attempt targets android-4.4.4_r1 on a standard Ubuntu runner. It frees space on the temporary VM, caches selected source objects and builds in an isolated Ubuntu 14.04 container. The container uses OpenJDK 6 with a local adjustment to AOSP's Java vendor check. This toolchain is experimental. Disk space, source availability and legacy compiler compatibility may limit the build.

The job checks raw ext4 format, filesystem consistency, expanded partition fit and checksums. The image bundle includes the resolved source manifest, build information and a scope report. Build logs are a separate Actions artifact. No private backup, device connection or firmware upload is required. A green build does not establish bootability or TV compatibility.
