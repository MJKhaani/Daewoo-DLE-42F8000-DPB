# Source code, firmware and historical leads

Checked during the 2026-12-31 investigation. A discovered repository or firmware listing is not evidence that the binaries are interchangeable. Links are leads; preserve original releases and verify provenance and licenses before incorporating code or data.

## Source code

| Resource | Relevance | Limitations |
| --- | --- | --- |
| [Benjamin-Dobell/kogan-tv-gpl](https://github.com/Benjamin-Dobell/kogan-tv-gpl) | MStar/Kogan GPL kernel, MBOOT/U-Boot 2011.06, tools, Edison SMP Android eMMC config and build instructions | Different television; exact kernel version/config and panel/board compatibility not yet compared |
| [Kogan firmware packaging notes](https://github.com/Benjamin-Dobell/kogan-tv-gpl/blob/master/MstarUpgrade.md) | MStar upgrade package reference | Not a confirmed procedure for Daewoo |
| [neuschaefer/mstar-mboot](https://github.com/neuschaefer/mstar-mboot) | MStar bootloader sources | Related platform; exact Daewoo bootloader version unknown |
| [GracieZhou/test](https://github.com/GracieZhou/test/blob/master/CODE/android/vendor/mstar/mboot/sboot/Config.in) | MStar vendor tree with Edison platform configuration | Completeness, provenance and licensing need review |
| [Linux Chenxing Edison](https://linux-chenxing.org/edison/) | Community association of Edison with MSD6A901 | Candidate SoC identification; physical silicon unverified |
| [Linux Chenxing discussion #97](https://github.com/linux-chenxing/linux-chenxing.org/discussions/97) | MStar SoC names, old kernel and SDK research | Community findings, not a ready-made ROM |
| [Android AOSP source](https://android.googlesource.com/) | Framework build source and old toolchains | Generic AOSP does not supply Skyworth hardware integration |
| [AOSP 4.2.2 init.usb.rc](https://android.googlesource.com/platform/system/core/+/android-4.2.2_r1.2/rootdir/init.usb.rc) | Contemporary USB init property rules | Not the exact vendor init script |
| [Android adb documentation](https://developer.android.com/tools/adb) | USB-first TCP/IP setup | Requires accessible ADB transport |

## Stock and recovery firmware

- [UpdateTV.ir Part 25](https://updatetv.ir/product/دانلود-فریمور-تلویزیون-daewoo-دوو-بخش-25): third-party listing for DLE-42F8000-DPB / 5800-A5M96T-0P10; BIN file, installation described using channel-down button. Password/payment mentioned. Image and installation procedure not verified.
- [UpdateTV.ir catalogue announcement](https://t.me/s/UpdateTV_ir?after=2152): identifies exact 42-inch model and board (also lists 49-inch variant).
- [UpdateTV.ir Part 26](https://updatetv.ir/product/دانلود-فریمور-تلویزیون-daewoo-دوو-بخش-26): 49-inch model on reported same motherboard. DO NOT cross-flash: different panel parameters possible.
- [Kazmi Elecom eMMC pinout catalogue](https://www.kazmielecom.tech/led-tv-emmc-pinout/): lists 5800-A5M96T-OP10; board-specific pinout not acquired or verified.
- [Iranian repair forum](https://www.irantk.ir/forums/daewoo.414/?prefix_id=2): exact-model boot-logo repair discussion; thread contents not retrieved.
- No original firmware image, checksum, signature or recovery test has been acquired.

## Related models and debugging

- [AIWA 47LE71213 4PDA discussion](https://4pda.to/forum/index.php?showtopic=695790): same Skyworth 6369 build fingerprint, Edison, BD_MST036B_D0ABIV, Android 4.2.1 JOP40D V01.07.14 userdebug/test-keys. Also quotes a Skyworth 47E800A engineering-menu ADB setting. Other users' build dates and board/panel configurations may differ.
- [Skyworth E69 6369 Stack Exchange discussion](https://android.stackexchange.com/questions/87186/rooting-smart-tv-skyworth-e69-6369): same kernel version and OS/CPU family. Do not use obsolete third-party rooting apps based solely on this thread.
- [Supra STV-LC40ST900FL 4PDA discussion](https://4pda.to/forum/index.php?showtopic=601418&st=60): reports same reference board and suggests Skyworth E69, KONKA 6369 and DNS 712 series relationship. Unverified equivalence.
- [QuickTVUI Skyworth debugging](https://quicktvui.com/zh-CN/guide/device/skyworth.html): documented candidate service-menu sequence on Skyworth models; not verified for Daewoo.
- [Jack Palevich Terminal Emulator downloads](https://jackpal.github.io/Android-Terminal-Emulator/): v1.0.70 supports Android 1.6+, useful for old Android; TermOne Plus also tested on-device.
- [Skyworth chassis naming reference](https://www.znds.com/tv-1243483-1-1.html): chassis number convention; exact 5M96T since confirmed by device build.prop.

## Original deleted source repository

No verified URL or name found. Search history has been based on the commercial model, PCB, chassis, Skyworth 6369, MS6369, Edison and board ID.

Search identifiers: `DLE-42F8000-DPB`, `5800-A5M96T-0P10`, `5M96T`, `5M96T_SNOWA`, `E710`, `sky_6369`, `full_sky_6369`, `MS6369`, `edison`, `BD_MST036B_D0ABIV`, `MSD6A901`, `JB:3552_App:3557`, `5M96T002S001110`.

Check [Software Heritage](https://archive.softwareheritage.org/browse/search/), [Wayback Machine](https://web.archive.org/), GitHub forks and mirrors once the old URL/name is known. The Kogan tree is an alternative lead, not established as the original repository.
