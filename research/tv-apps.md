# TV application checklist

[KitKat alpha.4 build](https://github.com/MJKhaani/Daewoo-DLE-42F8000-DPB/actions/runs/53035946969) · [Release files](https://github.com/MJKhaani/Daewoo-DLE-42F8000-DPB/releases/tag/v0.1.0-alpha.4) · [Stock dependencies](offline-comparison.md)

**The first build is a generic Android system image.** It contains Launcher2 and standard Android Settings. No TV launcher, working source selector or broadcast TV stack has been demonstrated. The application list below is a proposed feature set. Several screens can share one application.

## Design direction

Start with [existing open-source TV apps](open-source-apps.md) and reserve custom API 19 views for missing hardware controls. The owner reports slow interaction and dated visuals on the original software. Use the old apps only as evidence about TV behavior. Keep the hardware integration separate from the new screens so they can be tested independently.

- **Home** opens on the last-used tile. Show Live TV, Inputs, Media, Apps and Settings with large labels, high contrast and a clear focus outline. Avoid autoplay previews, animated backgrounds and network requests on the first frame.
- **Inputs** opens directly over the current picture. One press shows the active input, arrows move focus, OK switches and Back cancels. Show port labels and signal status as the hardware reports them. Never block navigation while waiting for a tuner or HDMI response.
- **Quick settings** opens a narrow side panel for picture, audio, captions and sleep timer. Keep the current video visible where the display hardware permits it.
- **Performance** matters on a device with 473 MiB visible to Linux. Use bounded icon caches, recycled list rows and asynchronous hardware calls. Measure cold start, key-to-focus latency, memory use and dropped frames before choosing animations. Separate UI response time from physical input lock time.

## What to build first

| Priority | Application or feature | Evidence in alpha.4 | Acceptance test on the TV |
|---|---|---|---|
| P0 | TV Home and app drawer | Launcher2 is generic | Home opens a readable screen with Live TV, Inputs, Media, Apps and Settings. Every item is reachable using the D-pad and OK. Back restores focus. |
| P0 | Inputs / Source | No Skyworth source UI | Source opens an overlay from any app. Enumerate the actual tuner, HDMI and analog ports. Switch, show signal or no-signal status, and remember the last source. |
| P0 | Live TV and channel setup | No Skyworth TV app or TvProvider | Scan the supported analog and digital broadcast standards, save channels, tune by number and channel keys, and retain channels after restart. |
| P0 | Remote and on-screen controls | InputDevices and SystemUI are generic | Verify Home, Source, Back, Menu, arrows, numbers, channel, volume, mute and power. Show channel, source and volume overlays. |
| P0 | Picture and sound settings | Settings and MusicFX cover Android functions | Validate aspect ratio, overscan, brightness, backlight, picture presets, speakers, mute, audio output and lip sync per source. |
| P0 | Power and startup | Requires board services | Resume from standby with the remote, preserve the last input and restore video, backlight and audio. Test sleep timer and no-signal behavior. |
| P1 | Channel list and TV guide | No vendor guide | Favorites, channel ordering, EPG, program information, captions, audio language, parental controls and teletext where supported. |
| P1 | HDMI device controls | No Skyworth HDMI-CEC activities | List connected devices and verify source selection, remote forwarding and power synchronization where supported. |
| P1 | USB media browser and player | DocumentsUI, MediaProvider, Gallery2 and Music | Detect and eject a drive, browse using the remote, play pictures, music and video, test subtitle selection and hardware decoding. |
| P1 | First-run setup and TV settings | Provision, Settings, LatinIME and Bluetooth | Complete language, region, time, network, pairing, accessibility, storage and input setup without a touchscreen. |
| P1 | App management | PackageInstaller, Settings and DownloadProvider | Install trusted compatible APKs from local media, open apps, clear data and uninstall using the remote. |
| P1 | System maintenance | Generic Android tools only | Show firmware and board information, collect sanitized diagnostics and verify the independent recovery path before enabling updates or reset. |
| Optional | Network media, casting, recording and time shift | Unverified | Evaluate DLNA, casting, PVR and recording storage separately against hardware, broadcast rights and available memory. |

P0 covers the core viewing experience. P1 covers everyday usability. Recovery and rollback are mandatory before any device write regardless of UI priority. Streaming subscriptions, a store and Google services are separate product decisions.

## What the build actually installed

The alpha.4 CI log lists 62 distinct APKs in system/app and system/priv-app, excluding framework-res.apk. It also shows the default audio and gralloc modules and the generic Android GLES library. No Edison hardware composer, Mali EGL, tvosAddition or libtvmanager installation appears in that log. The native tvos executable belongs to the separate stock TV partition. Its presence there does not connect it to the new Android system.

This inventory comes from CI install records. No runtime behavior was tested. The later local app exclusions are absent from this release.

<details>
<summary>All 62 APK names from the alpha.4 build log</summary>

- BackupRestoreConfirmation, BasicDreams, Bluetooth, Browser, Calculator, Calendar
- CalendarProvider, Camera2, CertInstaller, Contacts, ContactsProvider, DefaultContainerService
- DeskClock, DocumentsUI, DownloadProvider, DownloadProviderUi, Email, Exchange2
- ExternalStorageProvider, FusedLocation, Galaxy4, Gallery2, HTMLViewer, HoloSpiralWallpaper
- InputDevices, KeyChain, Keyguard, LatinIME, Launcher2, LiveWallpapers
- LiveWallpapersPicker, MagicSmokeWallpapers, MediaProvider, Music, MusicFX, NoiseField
- OneTimeInitializer, OpenWnn, PacProcessor, PackageInstaller, PhaseBeam, PhotoTable
- PicoTts, PinyinIME, PrintSpooler, Provision, ProxyHandler, QuickSearchBox
- Settings, SettingsProvider, SharedStorageBackup, Shell, SoundRecorder, SystemUI
- TeleService, TelephonyProvider, UserDictionaryProvider, VideoEditor, VisualizationWallpapers, VpnDialogs
- WAPPushManager, WallpaperCropper

</details>

## Why an APK alone cannot switch sources

The [stock startup sequence](offline-comparison.md#tv-startup-and-panel-configuration) launches the native tvos service from p7. The Android client uses Binder, the TV manager and a JNI bridge. The new system must interoperate with this stack to change the physical input and route video and audio. A launcher can display source buttons before that integration is ready, but it must report unavailable hardware honestly.

Static inspection of stock classes.dex found these references. An APK can bundle shared code, so a reference alone does not prove which component handles a key at runtime.

| Stock APKs | References or role to investigate |
|---|---|
| SkyLauncher, SkySetting, StandardServices | SkySourceSwitchBar and setInputSource |
| Skyworth | SourceInFoActivity, ChannelControlActivity, EPGActivity, HdmiCecActivity and setInputSource |
| SkyLocalMedia, SkyMediaPlayer, SkyVideoPlayer | Reference for playback controls |
| SkySettingNet, SkyMyApps | Reference for network setup and app navigation |
| SkyRecovery, SkyUpgradeLocal, SkyUpgradeOnline | Original maintenance entry points. Compatibility with a replacement OS is unknown. |

For alpha.5 the [private overlay](open-source-apps.md#private-stock-controls) reuses four original APKs temporarily. Keep the stock APKs private. Their presence on the backup does not establish that they will run on KitKat. Preserve system support packages such as InputDevices, SettingsProvider, MediaProvider and the input method while testing.

## Implementation order

1. Evaluate Simple TV Launcher with a shortcut to a simulated Inputs screen. Test focus navigation and large text independently of the TV.
2. Compare the vendor client symbols, framework classes and Binder interfaces against the KitKat image. Verify remote key maps and routing. Establish independent recovery before device testing.
3. Demonstrate switching between a real HDMI input and the tuner with correct sound, no-signal handling and standby resume. Then add channel scanning, guide and TV settings.
4. Test each remaining feature with the physical remote and measure memory use. Record failures separately from APK presence.
