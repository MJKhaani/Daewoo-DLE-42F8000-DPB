# Native Android TV port roadmap

Goal: a native television-oriented Android system on the stock Daewoo hardware, not merely a launcher installed on Jelly Bean and not a generic TV box ROM. Start with [Android 4.4.4](kitkat.md) and preserve the existing bootloader.

## Research and prerequisites

- [x] Compare embedded kernel configurations and identify [stock component differences](offline-comparison.md).
- [x] Identify retail model, OEM, chassis and software platform.
- [x] Establish unprivileged shell and access native Android settings.
- [x] Locate relevant Edison kernel and bootloader source leads.
- [x] Identify factory engineering application and stock firmware listing.
- [x] Acquire and inspect SkyFactory APK (DEX included).
- [ ] Collect full hardware diagnostics and obtain original vendor firmware offline.
- [ ] Verify SoC, RAM, eMMC, partition map, device drivers and display settings.
- [x] Confirm factory-menu entry and enable network ADB listener.
- [x] Verify host ADB and stock su privileges. See [live diagnostics](live-device.md).
- [x] [Reconstruct stock boot and recovery](offline-comparison.md#stock-image-reconstruction) and verify byte equality.
- [x] Capture kernel configuration and verify duplicate boot and recovery reads.
- [ ] Verify recovery entry and restore procedure independently of Android.
- [ ] Locate exact source/BSP and original removed repository if possible.
- [ ] Acquire and hash known-good firmware with exact customer and panel identifiers; validate packaging and recovery method.
- [x] Capture all exposed eMMC regions privately and verify local checksums.
- [ ] Validate writable filesystem consistency and locate bootloader and calibration data. Keep device-specific keys and private images outside Git.
- [ ] Plan and verify recovery before flashing anything.

## Porting gates

1. **Reproducible vendor baseline:** compare kernel version, board support and config with the original boot/kernel, identify required toolchain (related Kogan source uses arm-eabi-4.6), and build a baseline without flashing it. Inventory license obligations and proprietary components.
2. **Firmware format:** determine boot image versus vendor uImage/MStar package, partition sizes and required signatures, verified recovery entry points and rollback. Preserve existing bootloader unless replacement is genuinely necessary and validated.
3. **AOSP integration:** evaluate framework compatibility with Linux 3.1.10, GPU/OpenGL ES 2.0, media codecs, available RAM/storage and vendor HAL ABI. Evaluate Android 5.1.1 after KitKat passes the hardware tests. Android 6/7 or later require additional investigation; modern Android may be impractical on this hardware. No GSI or generic ROM should be assumed compatible.
4. **Hardware functionality:** preserve panel timing and backlight, hardware graphics and video decode, analog/digital tuner and channel management, HDMI/CEC, input switching, IR remote and keyboard/gamepad, audio, SPDIF where fitted, Wi-Fi/Ethernet, USB and standby. Distinguish panel-specific config and factory calibration from generic board support.
5. **Validation:** test boot, recovery and rollback, then display, remote, connectivity, tuner/HDMI, audio/video, suspend and long-running stability. Prefer non-destructive boot/test mechanisms when proven available.
6. **Distribution:** only distributable source and instructions; obtain appropriate permissions for vendor binaries. AOSP TV interface is distinct from Google-certified Android TV/Google TV, Play services and Widevine/Netflix certification; no certification or current streaming support guaranteed.

## Safety and evidence

No destructive operation has been attempted. The public repository does not contain raw backup dumps, proprietary TV apps or recovery images, device keys, user data, serial numbers or local IP addresses. Do not flash other brands or different screen variants just because the SoC or PCB is similar. Cabinet opening and powered-board work must be left to qualified service personnel. Keep a record of commands and results and separately label hypotheses. Do not use a USB-A-to-USB-A host cable. Maintain recovery and verified backups before any write to device partitions.
