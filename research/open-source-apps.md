# Open-source TV app selection

Use plain feature names in navigation. Keep upstream app labels and attribution intact. The project name applies to the firmware only. Prefer maintained upstream projects with a compatible release, a ten-foot interface and remote navigation. The selections are test candidates for API 19 and ARMv7. Alpha.4 contains none of the four replacements.

| Screen | Selected upstream | Why this version |
|---|---|---|
| Home and Apps | [Simple TV Launcher 2.0.2](https://github.com/alescdb/LauncherTV/tree/v2.0.2) · Apache-2.0 | Remote-first configurable grid, folders, shortcuts, PIN protection and hidden apps. [API 14 minimum](https://github.com/alescdb/LauncherTV/blob/v2.0.2/launcher/build.gradle) and [HOME intent](https://github.com/alescdb/LauncherTV/blob/v2.0.2/launcher/src/main/AndroidManifest.xml). Keep Launcher2 until boot and Home routing pass. |
| Files | [Amaze File Manager 3.10](https://github.com/TeamAmaze/AmazeFileManager/tree/v3.10) · GPL-3.0-or-later | [API 19](https://github.com/TeamAmaze/AmazeFileManager/blob/v3.10/app/build.gradle) and a [TV launcher entry](https://github.com/TeamAmaze/AmazeFileManager/blob/v3.10/app/src/main/AndroidManifest.xml). Tabs, search, archives, app management, SMB, SFTP and FTP. Keep DocumentsUI for Android file picker intents. |
| Media, Music, Network streams | [VLC for Android 3.7.0](https://github.com/videolan/vlc-android/tree/3.7.0) · GPL, see upstream license notes | Choose the ARMv7 **TV** flavor. The [3.x build](https://github.com/videolan/vlc-android/blob/3.7.0/settings.gradle) targets API 17 or later. Includes a [TV module](https://github.com/videolan/vlc-android/blob/3.7.0/application/app/build.gradle). Test subtitles, audio tracks, local USB, network playback and decoder load. Keep Gallery2 for photos. |
| Keyboard | [LeanKeyboardF 1.0.0](https://github.com/LeanKeyboardF/LeanKeyboardF/tree/v1.0.0) · MIT | D-pad input, [Persian layout](https://github.com/LeanKeyboardF/LeanKeyboardF/blob/v1.0.0/leankeykeyboard/src/main/res/xml/qwerty_fa.xml) and English. Test Legacy Android mode. Keep LatinIME until text entry and focus are verified. |

## File manager decision

Amaze offers the broadest feature set among the candidates reviewed that declare both TV launcher support and KitKat compatibility. This does not establish complete D-pad support. Compare landscape readability, selection, context menus, network setup and navigation without touch. Do not enable root or start a file server by default.

- [Amaze 3.11](https://github.com/TeamAmaze/AmazeFileManager/blob/v3.11/gradle/libs.versions.toml) requires API 21. [3.11.5](https://github.com/TeamAmaze/AmazeFileManager/blob/v3.11.5/gradle/libs.versions.toml) and [Material Files](https://github.com/zhanghai/MaterialFiles/blob/master/app/build.gradle) require API 23 at review time. Revisit them after the OS upgrade.
- [Ghost Commander](https://sites.google.com/site/ghostcommander1/) offers two panels and keyboard shortcuts. Consider it if Amaze needs touch for essential operations. TV remote coverage still needs testing.
- **KitKat storage warning.** The [Amaze 3.10 README](https://github.com/TeamAmaze/AmazeFileManager/tree/v3.10#readme) warns of potential data loss when moving files on external storage. Start with read-only browsing. Test copies with disposable files only. Do not cut or move personal files.

## Where to reuse Android and where to integrate hardware

| Feature names | Plan |
|---|---|
| Settings, Network, Bluetooth, Setup, Accessibility | Retain AOSP Settings, Bluetooth, Provision and system services. Add remote-friendly shortcuts and a TV setup flow. |
| Apps, Downloads, Install | Use the launcher's app drawer, PackageInstaller, DownloadProvider and Settings. |
| Photos, Clock, Screensaver | Retain Gallery2, the launcher's clock and BasicDreams pending remote tests. |
| Inputs, Live TV, Channels, Guide | Add thin TV screens around verified MStar interfaces. Broadcast tuning and physical HDMI switching require board support. VLC can play compatible IPTV streams only as a separate function. |
| Quick Settings, Picture, Sound, HDMI-CEC, Remote, Sleep Timer | Use SystemUI and Android services for generic controls. Connect vendor functions through a narrow hardware adapter. |
| Updates, Recovery, Diagnostics | Keep installation disabled until the rollback path is verified. Avoid importing old vendor updater APKs. |

## Alpha.5 test images

The [assembly tool](../tools/assemble_tv_image.py) adds the four pinned upstream releases above to a copy of the public KitKat system image. It verifies the downloads, installs the original signed APKs and ARMv7 libraries, reads back the files and runs a read-only filesystem check. Sources and license texts are in TV-APPS.txt alongside the release image and under /system/etc. Launcher2 and LatinIME remain available for fallback. Select the new Home and keyboard manually during testing.

### Private stock controls

Only the owner of the matching V01.07.14 backup can reproduce this profile from the repository alone plus their local files. Keep all output under ignored backups/. Use Python 3.11+, 7-Zip, debugfs and e2fsck. Run from the repository root with a local copy of the public app-enabled image.

```sh
python -B tools/assemble_tv_image.py --stock-only backups/alpha5/apps.img backups/alpha5/system-tv-test.img
```

| Original app | Test role |
|---|---|
| Skyworth | Live TV, channels, guide, HDMI-CEC and input information |
| SkySetting | Picture, sound, tuning and source selection |
| StandardServices | Background TV key and source handling |
| TvProvider | TV settings and database access |

The private overlay includes the MStar Java bridge, native TV clients, tvosAddition and the original IR modules. SkyLauncher, MSystemUI, SkyFactory, SkyRecovery, SkyUpgradeLocal and SkyUpgradeOnline are excluded. Some original screens may still link to missing components. The AOSP power manager remains in place.

A local rehearsal used the untrimmed alpha.4 system as its base. To reproduce the public app layer on that base first, run `python -B tools/assemble_tv_image.py backups/alpha4/system.img backups/alpha5/apps.img`. Use new output paths on repeat runs. The alpha.5 CI build also applies the [app exclusions](../device/daewoo/sky6369/trim.mk).

**No flashing.** The stock apps request the Android system UID. All four verified against the same public test certificate as the KitKat platform. These keys are unsuitable for production. No device boot was attempted. The stock boot classpath references com.mstar.android.jar, but KitKat init, Binder and JNI compatibility still require testing. The separate tvservice, customer and database partitions are not contained in this system image.

## Local test profile

Use the [profile builder](../tools/prepare_tv_apps.py) from the repo root with Python 3.11+ and Android SDK Build Tools on PATH. Obtain standalone signed APKs from trusted upstream releases or build reviewed source tags. Put them in ignored `backups/tv-apps/` as `Home.apk`, `Files.apk`, `Media.apk` and `Keyboard.apk`. Filenames are local aliases and do not rename the apps.

```sh
python -B tools/prepare_tv_apps.py Home Files
```

Omit the roles to process all four. The tool checks API 19 signature compatibility, package and version labels, manifest markers and native ABI where present. Compare printed signer fingerprints against a trusted publisher or your own signing records. A valid signature alone cannot establish provenance. The output is a separate test bundle in `backups/tv-apps/checked/`. The public workflow fetches its own pinned copies independently of this bundle.

Test as ordinary user apps on an ARMv7 KitKat emulator first. Verify Home and Back behavior, D-pad focus, Persian text entry, low-memory restarts and storage impact. Test real USB and video decoding later on verified hardware. Review compatible versions, notices, source distribution and changes before bundling any third-party app. Avoid installing four privileged system apps just to evaluate them.
