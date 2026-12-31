# Android 4.4.4 bring-up

The first upgrade target is AOSP Android 4.4.4 (API 19), using the [sky6369 product](../device/daewoo/sky6369/). Android 5.1.1 is the next candidate after TV functionality and stability have been demonstrated. No Google services or Android TV certification are assumed.

## First build experiment

The first output is an engineering system.img for offline inspection. This product inherits full_base, requests low-RAM mode and uses the stock density of 160. It excludes kernel, recovery and bootloader builds. The product name differs from stock sky_6369 so output stays distinct. The 4096-byte image alignment is provisional.

Use the workflow or the [incremental Linux recipe](#incremental-builds) below. Both apply the same device configuration, application exclusions and Java compatibility adjustment.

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

## Incremental builds

### Hosted runners

Run the workflow manually on main once to seed shared caches. A cold run is expected to take longer. [GitHub cache scope](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching#restrictions-for-accessing-a-cache) allows a release tag to read default-branch caches. One tag cannot seed another. Caches are evictable, and a successful tag run alone does not refresh the default branch.

- KitKat's bundled ccache stores up to 3 GiB of compressed compiler outputs. The build log reports statistics. Only successful main builds save the large cache. A previous compiler cache for the same Android tag can supply unchanged translation units across product edits.
- The workflow saves the native ARM WebView shared library after image checks. Reuse requires the exact resolved manifest, package versions, device tree and CI file fingerprint, plus a matching SHA-256 digest and ARM ELF header. On a miss the normal source rule runs. Java, platform support and resource modules retain their source rules. Use only trusted caches. The digest detects accidental corruption, not a malicious producer.
- Hosted machines start with a fresh output tree. Incremental compilation there uses compiler objects and the selected prebuilt. Linking, packaging and ext4 checks still run. The manual clean option skips both compiler and native library restores.
- [trim.mk](../device/daewoo/sky6369/trim.mk) filters the resolved product list before dependency expansion. The build checks staged APK names for unexpected reinstalls. It retains the launcher, settings, input methods, calendar provider and media stack.

### Persistent Linux workspace

Use a dedicated absolute directory outside this repository on a case-sensitive filesystem. Install Docker, Git, repo, rsync, flock, e2fsck and Python 3.11+. Run from the repository root.

```bash
export MJK_STATE="$HOME/mjk-kitkat-work"
bash ci/incremental.sh
```

Repeat the command to retain the checkout, Make dependency graph, intermediates and compiler cache across invocations. The script takes a workspace lock and leaves the system image at `$MJK_STATE/aosp/out/target/product/sky6369/system.img`. Use a dedicated clean checkout without local source edits. Inputs that change the fingerprint require a fresh state directory or moving the previous out directory aside. No device access or release publishing occurs.
