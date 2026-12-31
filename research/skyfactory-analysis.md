# SkyFactory APK static analysis (2026-12-31)

The owner successfully copied SkyFactory.apk from their television. They reported that launching it through QuickShortcutMaker crashes. Offline inspection of the supplied ZIP, binary AndroidManifest.xml and selected DEX instructions establishes the following. The original proprietary APK and bytecode are **not** committed here.

## Sample metadata

- Filename: SkyFactory.apk
- Size: 855311 bytes
- SHA-256: e755d9a7570779724d76c37722fb1d250b0e9d24949de73840f06da1eb4ba3ac
- classes.dex: 2534604 bytes (present; no ODEX needed for this sample)
- Manifest package: com.tv.factorymenu
- Version name: 1.0.3
- Minimum SDK: 14
- Shared user ID: android.uid.system
- Manifest process: :remote
- Application debuggable: false
- Activity: com.skyworth.factorymenu.SkyFactoryActivity
- Activity launch mode: singleTask (2)
- Filters: android.intent.action.MAIN + android.intent.category.LAUNCHER; skyworth.factory.intent.action.MainmenuActivity + android.intent.category.DEFAULT.
- The manifest does not explicitly declare exported or activity permission for this activity; Android 4.2 normally treats intent-filter activities as exported. Runtime policy still applies.

Earlier bare package launch did not resolve despite a launcher filter in the copied manifest. This discrepancy is unresolved; use explicit component or vendor action.

## Probable crash cause and corrected launch

In SkyFactoryActivity.initScenes(), DEX instruction offsets 0x000câ€“0x001c show getIntent(), getStringExtra("StartScene"), then String.equals on the returned extra, not on the constant string. If StartScene is absent and execution reaches that code, it dereferences null. No device crash stack has been supplied; missing extra is a strongly supported candidate, not a proven runtime diagnosis. The same routine recognizes "Factory" (scene 0), "Auto ADC" (1) and "White Balance" (2); only open the normal factory screen, not calibration routines.

Candidate commands (the second is now confirmed on the television):

```sh
am start --user 0 -n com.tv.factorymenu/com.skyworth.factorymenu.SkyFactoryActivity --es StartScene Factory
am start --user 0 -a skyworth.factory.intent.action.MainmenuActivity --es StartScene Factory
```

**Confirmed by owner on 2026-12-31:** the action-based command successfully opened the transparent factory-menu overlay. The explicit-component command was also attempted but is not independently confirmed working. This validates the vendor action and StartScene combination; the original crash's exact exception remains unverified.

The initial menu shows ADC, White Balance, Not Standard, No Linear, Over Scan, SSC, Other Setting, Version Information, PEQ, Dream Panel Parameter, and Burning mode. The version footer reports:

- Software Ver: 5M96T-V1.0.10-SVN:JB:3552_App:3557
- Build time: 2015/02/25 06:21:07 (as displayed, timezone not specified)
- Software release number: 5M96T002S001110
- Panel: H1L01 LED (factory menu label; distinct from the build.prop panel identifier)

Next: inspect Version Information. The Other Setting submenu has now been inspected and contains a manufacturer ADB switch (see below). No ADB connection or ROM dump is confirmed.

The manifest's singleTask mode means exit an existing screen before subsequent launch attempts. If it crashes with the correct extra, inspect AndroidRuntime logcat if readable; Android 4.2 may restrict other processes' logs. A crash may also occur if a vendor service or its menu configuration is unavailable/returns an empty list.

## Factory menu architecture and next files

- SkyFactoryActivity.initUI obtains vendor service interfaces through SkyServiceCenter.
- SkyFactoryActivity.initScenes requests SkyMenuService.getFactoryMenuList("FACTORY").
- SkyMenuService.getFactoryMenuList invokes the remote SIMenuService.getFactoryMenuItems(String) and parses the returned menu text. It can return null when an exception occurs.
- SkyActivity.onCreateInner binds vendor services. SkyServiceCenter.bindServices uses intent actions matching interface class names, including com.skyworth.services.interfaces.SIMenuService.
- SkyGeneralConfig.loadGeneralConfig uses /skydir/general_config.xml if present; compiled default MENU_DIR=/skydir/menu, SKY_DIR=/skydir, RES_DIR=/skydir/res, PLUGIN_DIR=/skydir/plugins. SkyMenuService.getMenuService constructs MENU_DIR + /menu.xml. Actual path may be overridden by general_config.xml.
- No clear literal ADB-enable entry was identified in this APK; the factory menu is data/service driven. Actual TV inspection has confirmed an Adbd Enable switch, despite its absence as a clear literal in the APK.
- Read-only acquisition requests: ls -l /skydir, ls -l /skydir/menu, cat /skydir/general_config.xml, ls /system/app | grep -i standard, pm list packages -f | grep -i standard. Export matching StandardServices APK and vendor menu XML if readable. Avoid copying personal data.
- No firmware modification was performed; the factory ADB switch has now been enabled. Do not alter panel, calibration, ADC, white balance, factory reset or unrelated settings. Network listener is now confirmed; host connection and root remain unverified.

## Other Setting submenu â€” confirmed 2026-12-31

Owner photograph confirms the following relevant factory settings:

| Setting | Observed value |
|---|---|
| Adbd Enable | 0 |
| Uart ON/OFF | On |
| Uart Mode | FAC232 |
| Watch Dog | On |
| Print into USB | Off |
| Software Update | Menu entry |
| Recode All | Off |
| PowerOn Mode | Standby |

The menu also contains Reset, Restoring factory state, PQ_UPDATE and LOGO. Do not change these. The device MAC address is deliberately omitted.

The next test is to select Adbd Enable and change 0 to 1, then inspect `getprop init.svc.adbd`, `getprop service.adb.tcp.port`, `getprop persist.adb.tcp.port`, `ps | grep adbd`, and `netstat -lnt`. If TCP port 5555 is available, test `adb connect TV_IP:5555` from a trusted local network. A reboot may be required if the switch does not take immediate effect. Subsequent testing confirms the daemon and listener started (see below); a host connection remains unverified. Legacy ADB may be unauthenticated; avoid exposure to untrusted networks.

FAC232 and Print into USB behavior are not yet verified. Do not change UART or watchdog settings at this stage. Software Update is not evidence of a backup function.

## ADB activation result

Owner screenshot confirms `getprop init.svc.adbd` returns `running`, `ps | grep adbd` lists `/sbin/adbd` under user `shell`, and `netstat -lnt` shows `0.0.0.0:5555 LISTEN`. The two TCP port properties remain empty. The manufacturer switch is effective on this firmware; [host connection and stock su](live-device.md) were subsequently confirmed. See [factory-menu-access.md](factory-menu-access.md) for the reproducible procedure.
