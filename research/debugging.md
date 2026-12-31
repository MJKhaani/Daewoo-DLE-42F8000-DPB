# Debugging and evidence acquisition log

## Local access

The OEM launcher contains Install Apk, MyApps, Source, Local Media, a browser and custom settings. TermOne Plus and an older Terminal Emulator can launch a local shell. A USB keyboard is usable.

A normal application runs as UID 10040 (u0_a40), not ADB shell or root. Stock su returned "uid 10040 not allowed to su"; id confirmed unprivileged execution. This establishes that the su binary exists, not that root is available.

The initial command am start -a android.settings.SETTINGS failed with a cross-user permission denial (default user -2). Explicit user selection worked:

```sh
am start --user 0 -a android.settings.SETTINGS
am start --user 0 -a android.settings.APPLICATION_DEVELOPMENT_SETTINGS
am start --user 0 -a android.settings.DEVICE_INFO_SETTINGS
```

Native Android Settings and About phone were demonstrated; activity availability for the last two commands individually was not independently verified. USB debugging was already checked in native Settings. No network-debugging toggle was shown.

## ADB and USB observations before factory switch

| Check | Observed result |
| --- | --- |
| getprop init.svc.adbd | Empty |
| getprop service.adb.tcp.port | Empty |
| getprop persist.adb.tcp.port | Empty |
| getprop ro.debuggable | 1 |
| getprop ro.secure | 1 |
| getprop ro.adb.secure | Empty; do not assume authentication |
| getprop persist.sys.usb.config | mtp,adb,adb |
| getprop sys.usb.config | mtp,adb,adb |
| getprop sys.usb.state | Empty |
| ps \| grep adb | No match |
| netstat -lnt | No TCP 5555 listener shown |
| ls /sys/class/android_usb | No such file or directory |
| ls -l /sbin/adbd | Permission denied initially; later confirmed by process listing |
| ls -l /system/bin/adbd and /system/xbin/adbd | No such file or directory |
| setprop service.adb.tcp.port 5555 | No visible error, but property unchanged |
| stop adbd / start adbd | No effect observed as unprivileged app |
| Disable/re-enable USB debugging | adbd still not observed |
| ls -l /init*.rc | Files listed, root-owned and inaccessible to app |
| grep -n adbd /init*.rc | Permission denied |

Visible init files: init.rc, init.edison.rc, init.edison.usb.rc, init.recovery.edison.rc, init.goldfish.rc, init.trace.rc, init.usb.rc. This confirms Edison hardware-specific init configuration. Existence of init.goldfish.rc does not imply the TV is an emulator.

Runtime USB gadget state is not established. Android's standard USB configuration triggers are exact matches (see [AOSP 4.2.2 init.usb.rc](https://android.googlesource.com/platform/system/core/+/android-4.2.2_r1.2/rootdir/init.usb.rc)); duplicate adb could be relevant but vendor init rules are unreadable. Do not change default.prop or boot images based only on this hypothesis.

If a documented USB peripheral/debug interface exists, the standard initial USB workflow is adb devices; adb tcpip 5555; adb connect TV_IP:5555. Do not use an A-to-A host cable. On a verified ADB connection, userdebug may permit adb root, or stock su for shell UID 2000; neither tested successfully. Use only a trusted isolated LAN and disable ADB after use. Android 4.2-era ADB may lack authentication.

## Engineering menu

A related Skyworth 47E800A reportedly has a separate ADB Enable factory setting (4PDA AIWA discussion). Candidate sequences documented for related devices, not verified on this exact remote: ATV then MENU then 2580; ATV then SOURCE then 3195 or 2580; OEM System Info then up/up/down/down/left/right/left/right. The owner notes ATV channel numbers max out at 999; 2580 is a menu sequence, not a channel. These remote sequences remain unverified; the terminal method is now confirmed (see below). Do not alter panel or calibration values.

Observed application:
- APK: /system/app/SkyFactory.apk
- Package: com.tv.factorymenu
- Skyworth app store: com.skyworth.appstore

Launch attempts:
- am start --user 0 -a android.intent.action.MAIN -p com.tv.factorymenu: older am rejects option -p.
- am start --user 0 com.tv.factorymenu: unable to resolve MAIN/LAUNCHER.
- dumpsys package com.tv.factorymenu: permission denied (android.permission.DUMP).

The APK was subsequently acquired and analyzed; see [SkyFactory analysis](skyfactory-analysis.md). The confirmed launch and ADB activation are in the [factory menu guide](factory-menu-access.md).

## New evidence: storage permission barrier (2026-12-31)

Terminal app could not cd /sdcard, create /sdcard/SkyFactory.apk or /sdcard/properties.txt, nor create /mnt/usb/sda1/properties.txt or cpuinfo.txt. The errors are from the output redirection: they do not establish whether the source APK is readable. lsblk is also absent. A file viewer was able to display default.prop and build.prop.

Recommended next:
1. Test read access separately with ls -l /system/app/SkyFactory* and cat /system/app/SkyFactory.apk > /dev/null. Do not print binary APK to terminal.
2. Use an existing file manager's copy function if possible, copying from /system/app to the USB stick. If the USB is read-only/full or mounted inaccessible, inspect mount and directory permissions. Do not change global permissions.
3. Try app-private directory ($HOME) for text collection; or check /storage/emulated/0 and /mnt/sdcard for writable aliases. A terminal app's export/share function may make private files transferable if supported.
4. If nc is installed, an isolated LAN transfer to a computer listener is an optional non-root alternative. Test text first; validate APK size/hash and close listener promptly. Never expose a shell or untrusted network service.
5. If APK export still fails, request the firmware package from the legitimate supplier and inspect it offline; keep originals intact.
6. Collect getprop, /system/build.prop, /default.prop, /proc/cpuinfo, /proc/meminfo, /proc/cmdline, /proc/partitions, /proc/version, mount, df, /system/lib/hw listing, /system/lib/egl listing, pm list packages -f, and /proc/config.gz if readable. If files cannot be exported, photograph the CPU, memory, partition and boot-argument outputs individually. Sanitize serial/MAC/IP or account information before publication.

No rooting tool, factory reset, flashing, remount or bootloader edit has been performed in this research.

## Network ADB activation — confirmed 2026-12-31

The owner opened the factory menu with `am start --user 0 -a skyworth.factory.intent.action.MainmenuActivity --es StartScene Factory` and enabled Other Setting > Adbd Enable. Subsequent screenshot confirms `init.svc.adbd=running`, `/sbin/adbd` running as shell, and `0.0.0.0:5555 LISTEN`. Both ADB TCP port properties remain empty. This supersedes the earlier negative ADB observations. Host connection, authentication, root access and reboot persistence have not yet been verified. Next: `adb connect TV_IP:5555`, `adb devices`, `adb shell id` from a trusted isolated LAN. See [step-by-step guide](factory-menu-access.md).
