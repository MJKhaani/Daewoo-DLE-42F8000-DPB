# Hardware and stock firmware

## Physical label and factory information

| Field | Observation | Confidence |
| --- | --- | --- |
| Brand/model | Daewoo DLE-42F8000-DPB | Rear label |
| Screen | 42-inch, 1920x1080 | Model / TV System Info |
| Power | AC 100â€“240 V, 50/60 Hz, 80 W | Rear label |
| OEM | Skyworth Group Co., Ltd. | build.prop |
| Customer variant | SNOWA | build.prop |
| Chassis | 5M96T | build.prop |
| OEM type | E710 | build.prop |
| PCB number | 5800-A5M96T-0P10 | Third-party recovery-firmware listing; not inspected |
| CPU | ARM Cortex-A9 dual core | TV System Info |
| GPU | Mali-400 MP4 | TV System Info |
| SoC | MStar Edison; MSD6A901 candidate | build.prop + community documentation; exact chip not yet verified |
| ABI | armeabi-v7a / armeabi | build.prop |
| OpenGL ES | 2.0 (131072) | build.prop |
| Storage | Factory screen says 4G Bytes (likely flash, not RAM) | Needs partition and meminfo confirmation |
| eMMC | Likely; board appears in eMMC pinout collection | Unverified physical device |
| Audio | 2.1CH reported in factory UI; build flags indicate no subwoofer | Conflicting marketing/configuration; test outputs |
| Panel | 7626-T4200L-Y420 | build.prop |
| Factory OS label | Smart / Smart Engine | OEM UI |

Do not infer installed RAM from the factory "Memory" field. Determine it from /proc/meminfo; confirm storage with /proc/partitions. Do not infer physical panel wiring or serial chip marking from the software identifier.

## Android build

- OS: Android 4.2.1 (API 17), AOSP Jelly Bean, build JOP40D.
- Incremental: V01.07.14; OEM UI version: 1.0.10.
- Kernel: 3.1.10, screenshot shows build #41 dated Mon Aug 4 16:18:52 CST 2014.
- Android image build: Wed Feb 25 18:21:07 CST 2015.
- Build type: userdebug; test-keys. This does not prove arbitrary root access or an unlocked bootloader.
- Model: full AOSP on Skyworth 6369.
- Build product: full_sky_6369; device: sky_6369.
- Board: BD_MST036B_D0ABIV; platform: edison.
- Fingerprint: skyworth/full_sky_6369/sky_6369:4.2.1/JOP40D/V01.07.14:userdebug/test-keys.

## Selected build.prop transcription

Transcribed from screenshots, not a byte-identical dump. Unrelated locale preferences, personal identifiers and uncertain details are omitted.

```properties
ro.build.id=JOP40D
ro.build.display.id=full_sky_6369-userdebug 4.2.1 JOP40D V01.07.14 test-keys
ro.build.version.incremental=V01.07.14
ro.build.version.sdk=17
ro.build.version.release=4.2.1
ro.build.version.codename=REL
ro.build.date=Wed Feb 25 18:21:07 CST 2015
ro.build.date.utc=1424859667
ro.build.type=userdebug
ro.build.tags=test-keys
ro.product.model=full AOSP on Skyworth 6369
ro.product.brand=skyworth
ro.product.name=full_sky_6369
ro.product.device=sky_6369
ro.product.board=BD_MST036B_D0ABIV
ro.product.cpu.abi=armeabi-v7a
ro.product.cpu.abi2=armeabi
ro.product.manufacturer=Skyworth Group Co., Ltd
ro.board.platform=edison
ro.build.product=sky_6369
ro.build.fingerprint=skyworth/full_sky_6369/sky_6369:4.2.1/JOP40D/V01.07.14:userdebug/test-keys
ro.build.characteristics=tv
wifi.interface=wlan0
ro.opengles.version=131072
ro.sf.lcd_density=160
media.aac_51_output_enabled=true
mstar.framebuffer.format=3
mstar.gop=0
mstar.gwin=0
mstar.forcelandscape=1
mstar.product.characteristics=tv
mstar.lvds-off=0
mstar.str.enable=0
bluetooth.sco_over_btmic=1
mstar.mstplayer.bd=0
ro.build.skypanel=7626-T4200L-Y420
ro.build.skymodel=5M96T
ro.build.skytype=E710
ro.build.skymid=MS6369
ro.build.version.skysvn=JB:3552_App:3557
ro.build.skyversion=1.0.10
ro.build.Softnumber=5M96T002S001110
ro.build.is3D=0
ro.build.is4K2K=0
ro.build.isSoundbar=0
ro.build.ismEMC=0
ro.build.is1AV=0
ro.build.is5M96=1
ro.build.isLOCKDIMMING=0
ro.build.pidNumber=S42E7105M96T000C7C
ro.build.skycustomerID=5M96T_SNOWA
ro.build.programMove=1
ro.build.normalRC=0
ro.build.isSubWoofer=0
mstar.tvserver.info=false
dalvik.vm.heapstartsize=8m
dalvik.vm.heapgrowthlimit=96m
dalvik.vm.heapsize=256m
```

The property spelling/case and PID/soft-number should be revalidated against an actual text dump before using them in a build.

## default.prop (observed)

```properties
ro.secure=1
ro.allow.mock.location=0
ro.debuggable=1
persist.sys.usb.config=mtp,adb,adb
```

The duplicate adb value was also observed at runtime. This is unusual and could affect exact-match init triggers. However, the absence of the android_usb class and adbd process may indicate an independent limitation. See [debugging](debugging.md).

## Open questions before host access

See [live diagnostics](live-device.md) for subsequent findings.

- Actual CPU stepping, frequency, RAM, flash model and capacity, partition table and offsets.
- Bootloader version, format, signature/encryption requirements and recovery entry points.
- Exact kernel config, USB device-mode support, boot arguments, TV HAL and media libraries.
- Factory application behavior, full vendor BSP, original deleted repository and source revision mapping.
