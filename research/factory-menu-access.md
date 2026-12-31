# Accessing the Skyworth factory menu and enabling network ADB

Verified on Daewoo DLE-42F8000-DPB, Skyworth 5M96T / sky_6369, Android 4.2.1, firmware V1.0.10 (2026-12-31).

## 1. Open the factory menu

Use the stock launcher's Install Apk function to install a compatible terminal emulator if one is not already available. TermOne Plus worked on the owner's television. With a USB keyboard, run this command in the local terminal (no root or existing ADB connection required):

```sh
am start --user 0 -a skyworth.factory.intent.action.MainmenuActivity --es StartScene Factory
```

The factory menu appears as an overlay. The package is `com.tv.factorymenu`, activity `com.skyworth.factorymenu.SkyFactoryActivity`, APK `/system/app/SkyFactory.apk`. Launching via QuickShortcutMaker crashed; static analysis indicates the missing StartScene extra is a likely cause. The vendor action above is confirmed; an explicit-component alternative was attempted but its success was not independently established.

## 2. Enable network ADB

1. Navigate with the remote or keyboard to **Other Setting**.
2. Select **Adbd Enable** at the bottom of the submenu.
3. Change the value from 0 to 1 using the right arrow.
4. Exit the factory menu and return to the terminal.

No other changes are needed based on the observed result. Do not change ADC, white balance, panel timing, burning mode, reset, watchdog or UART settings.

## 3. Verify on the television

```sh
getprop init.svc.adbd
getprop service.adb.tcp.port
getprop persist.adb.tcp.port
ps | grep adbd
netstat -lnt
```

Observed after enabling:

| Check | Result |
| --- | --- |
| init.svc.adbd | running |
| service.adb.tcp.port | empty |
| persist.adb.tcp.port | empty |
| Process | /sbin/adbd, user shell |
| Socket | 0.0.0.0:5555 LISTEN |

The empty port properties do not prevent the observed TCP listener. The factory setting resolves the earlier missing daemon/listener despite Android USB debugging already being enabled. Actual host connection and root access remain untested in the supplied evidence. Reboot persistence is not established.

## 4. Connect from a computer

On a trusted isolated local network, with Android platform-tools installed, substitute the television's current IP address:

```sh
adb connect TV_IP:5555
adb devices
adb shell id
```

If the connection succeeds, identify the shell privileges before testing root or attempting a read-only firmware backup. Never write partitions until backups and recovery have been verified.

Legacy ADB may be unauthenticated and the listener binds all IPv4 interfaces. Do not port-forward it or expose it to untrusted networks. Disable Adbd Enable after research and verify the listener has stopped.

See [APK analysis](skyfactory-analysis.md) and [debugging log](debugging.md) for the evidence trail. Raw photographs, private IP addresses, MAC addresses and proprietary APKs are not published.
