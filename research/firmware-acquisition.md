# Firmware acquisition and SkyFactory activity discovery

Updated 2026-12-31.

## Local upgrade package comparison, 2026-12-31

A locally supplied MstarUpgrade.bin is available under the ignored backups directory. Its origin relative to the supplier archive below is unverified. Size 825507864 bytes, SHA-256 `809ab8683caed8bbdedaae76045ab18b9f4a7e79cd833f6e911c8f7aee3c0e4d`.

Offline inspection found ten partition declarations matching the [live partition sizes](live-device.md). The embedded system image contains the same V01.07.14 build display string. Boot and recovery at offsets 0x804000 and 0x4000 have valid payload CRC32 values. Their 3608024-byte kernel components match the live copies exactly. Both decompressed ramdisks differ, as do the raw system and tvservice images. The significance of these differences remains unknown.

**Do not run this package as a backup or test.** Its script removes the partition table, recreates partitions and erases userdata and TV settings. Panel and customer compatibility, authenticity, recovery entry and rollback remain unverified.

## Original supplier archive lead

The supplier's original [Telegram post #2166](https://t.me/UpdateTV_ir/2166) links the following Google Drive archive:

- [25 DAEWOO DLE-42F8000-DPB Mainboard 5800-A5M96T-0P10.rar](https://drive.google.com/file/d/1aX6qRYFuJVIJYhIAv1khEvs3KpbNz3uY/view?usp=sharing)
- [Seller listing / payment](https://updatetv.ir/product/دانلود-فریمور-تلویزیون-daewoo-دوو-بخش-25)

The filename was independently resolved from the supplier's post; file contents and checksum are not confirmed. Supplier describes a BIN file and password supplied after payment. Drive presented a sign-in page to the web retrieval tool. Request a legitimate password from supplier; no download or payment was performed. Do not flash it yet. Match chassis 5M96T, customer 5M96T_SNOWA, panel 7626-T4200L-Y420 and build identifiers against contents. Archive may be a partial upgrade package, not a complete flash dump.

Official support through Snowa/Daewoo is another route; request original USB recovery firmware and applicable release notes using these identifiers.

## Discover factory activity without root or ROM

The installed package is com.tv.factorymenu and file /system/app/SkyFactory.apk. MAIN/LAUNCHER launch does not resolve; old am does not support -p; dumpsys package lacks DUMP permission.

Try a compatible activity-inspection app such as [QuickShortcutMaker 2.0.1](https://www.apkmirror.com/apk/sika524/quickshortcutmaker/quickshortcutmaker-2-0-1-release/quickshortcutmaker-2-0-1-android-apk-download/) (Android 1.6+). Use Activities, search Factory or com.tv.factorymenu, expand and record fully-qualified class names; try normal exported activities only. The app may not expose every hidden component. If an exported activity is found use:

```sh
am start --user 0 -n com.tv.factorymenu/FULLY_QUALIFIED_ACTIVITY
```

An unexported or permission-protected component may legitimately reject launch; identify supported intent or remote entry point instead. The exact class is currently unknown.

## Extract installed APK without storage write permission

Use file manager to copy it to removable storage if permitted. Test readability independently with ls -l and cat to /dev/null. If TV has nc (or busybox nc) and APK is readable, send bytes directly to a computer listening on a trusted isolated LAN; no sdcard write is required. For example on a computer:

```sh
nc -l 9000 > SkyFactory.apk
```

On TV, substitute computer IP, not TV IP:

```sh
nc COMPUTER_IP 9000 < /system/app/SkyFactory.apk
```

Check file size and hash when possible; stop listener after transfer. If netcat is absent, use file manager/transfer utility or obtain stock firmware. Copy matching SkyFactory.odex separately if present.

## Offline ROM and APK inspection

- [MStar package format](https://github.com/Benjamin-Dobell/kogan-tv-gpl/blob/master/MstarUpgrade.md)
- [MStar BIN unpacker](https://github.com/dipcore/mstar-bin-tool)
- Android SDK aapt dump xmltree SkyFactory.apk AndroidManifest.xml lists components even when APK is odexed.
- apktool decoding and JADX can help inspect manifest/resources and available classes; ODEX may require matching stock framework for code analysis.
- Inspect archive and package without executing any embedded installation scripts. Use copy of original, record SHA-256, identify image formats (sparse/raw/etc), mount read-only or extract into sandbox. Package format compatibility unknown. Do not publish proprietary APK or recovery image.

No verified SkyFactory activity identified yet; any candidate must be checked against the actual manifest or installed PackageManager data.
