# zamr - zelect0r's Android Modules Repository
![](https://raw.githubusercontent.com/zelect0r/zamr/main/assets/zelect0r-banner.png)

A curated collection of root modules for **Magisk**, **KernelSU**, **APatch**, and **MMRL**.

## Add to MMRL

> **MMRL:** Please use [MMRL](https://github.com/MMRLApp/MMRL) to manage your module with this repository.

The repository selection feature has finally been added to MMRL.
Open MMRL, tap "repos", tap "Explore more repos",
scroll down to "zamr", tap on it and add it.

Or manually:

In MMRL, open **Repositories → Add** and enter this base URL:

```text
https://zelect0r.github.io/zamr/
```

Do not enter `repo.json` or `json/modules.json`. MMRL loads the module index from the base URL automatically.

## Module overview

> Note: GitHub README tables are static and cannot be sorted by clicking. Compatibility is shown only where the root manager is explicitly tagged in metadata (`Not tagged` = not confirmed in repo metadata). For the category-grouped view, see below.

| Module | Category | Keywords | Compatibility | WebUI | License |
| --- | --- | --- | --- | :---: | --- |
| [bindhosts](https://github.com/bindhosts/bindhosts) | Adblocking and Hosts Files | systemless hosts, adblock, DNS/hosts | Magisk, KernelSU, APatch | ✅ | WTFPL |
| [IHateAds](https://github.com/ash-iir/ihateads) | Adblocking and Hosts Files | DNS/HTTPS block, firewall, WireGuard, adblock | Magisk, KernelSU, APatch | ✅ | MIT |
| [StevenBlock](https://github.com/mikropsoft/StevenBlock) | Adblocking and Hosts Files | adblock, host lists, WebUI | Magisk, KernelSU, APatch | ✅ | GPL-2.0 |
| [Music Morphe](https://github.com/j-hc/revanced-magisk-module) | Apps | YouTube Music, Revanced, Morphe | Not tagged | — | GPL-3.0 |
| [OPCamera for OnePlus 6 / 6T](https://github.com/juliazero/OPCamera-6-6t) | Apps | OnePlus 6/6T, OxygenOS camera | Magisk, KernelSU, APatch | — | Proprietary |
| [OPCamera for OnePlus 8T / 9R](https://github.com/juliazero/OPCamera-source) | Apps | OnePlus 8T/9R, OxygenOS camera | Magisk, KernelSU, APatch | — | Proprietary |
| [YouTube Morphe](https://github.com/j-hc/revanced-magisk-module) | Apps | YouTube, Revanced, Morphe | Not tagged | — | GPL-3.0 |
| [Advanced Charging Controller (ACC) with WebUI](https://github.com/Infiniti151/acc-with-webui) | Battery | battery charging, limits, temperature, WebUI | Not tagged | ✅ | GPL-3.0 |
| [CPU Screen Off](https://github.com/rexackermann/magisk-cpu-disable-screenoff) | Battery | CPU cores, screen-off, battery | Not tagged | ✅ | MIT |
| [Frosty - Battery Saver](https://github.com/Drsexo/Frosty) | Battery | GMS freeze, Doze, battery, WebUI | Not tagged | ✅ | GPL-3.0 |
| [HyperCool - Heat & Battery Fix](https://github.com/yudharn/HyperCool) | Battery | heat, battery, kernel tweaks, WebUI | Not tagged | ✅ | GPL-3.0 |
| [Smart Bypass Charging](https://github.com/mhmithu/Smart-Bypass-Charging) | Battery | bypass charging, battery, WebUI | Not tagged | ✅ | GPL-3.0 |
| [COPG](https://copg.my) | Customization | spoofing, device/CPU/GPU/GPS, FPS, WebUI | Magisk, KernelSU, APatch | ✅ | Apache-2.0 |
| [HyperUnlocked](https://github.com/ukriu/HyperUnlocked) | Customization | Xiaomi/HyperOS, features, spoofing, WebUI | Magisk, KernelSU, APatch | ✅ | GPL-3.0 |
| [iOS 26.4 Emoji font](https://github.com/Keinta15/Magisk-iOS-Emoji) | Customization | iOS emoji, font | Not tagged | — | Apache-2.0 |
| [LiveBoot](https://github.com/symbuzzer/livebootmodule) | Customization | boot animation, verbose | Not tagged | — | GPL-3.0 |
| [.𝙄𝙣𝙩𝙚𝙜𝙧𝙞𝙩𝙮 𝘽𝙤𝙭 📦](https://github.com/MeowDump/Integrity-Box) | Integrity | Play Integrity, compatibility, WebUI | Not tagged | ✅ | GPL-3.0 |
| [AlwaysStrong](https://gitlab.com/Evokerr/AlwaysStrong) | Integrity | Play Integrity, keybox, TEESimulator+PIF | Not tagged | ✅ | GPL-3.0 |
| [AlwaysStrong [Inject]](https://gitlab.com/Evokerr/AlwaysStrong) | Integrity | Play Integrity, hardware attestation, inject | Not tagged | ✅ | GPL-3.0 |
| [AlwaysStrong [Lite]](https://gitlab.com/Evokerr/AlwaysStrong) | Integrity | Play Integrity, hardware attestation, lite | Not tagged | ✅ | GPL-3.0 |
| [Oh My Keymint](https://github.com/qwq233/OhMyKeymint) | Integrity | KeyMint/keystore spoof | Not tagged | — | custom |
| [Play Integrity Fix [INJECT]](https://github.com/KOWX712/PlayIntegrityFix) | Integrity | Play Integrity, inject fix | Not tagged | ✅ | GPL-3.0 |
| [Play Integrity Fork](https://github.com/osm0sis/PlayIntegrityFork) | Integrity | Play Integrity, device verdict, fork | Not tagged | — | GPL-3.0 |
| [RKP Manufacturer Auto-Match](https://github.com/Najip/RKP-Mfr-Auto-Match) | Integrity | RKP, keybox manufacturer, props | Not tagged | ✅ | GPL-3.0 |
| [Specter](https://github.com/dpejoh/specter) | Integrity | Play Integrity, root hiding, WebUI | Not tagged | ✅ | GPL-3.0 |
| [TEESimulator](https://github.com/JingMatrix/TEESimulator) | Integrity | TEE/key attestation, simulation | Not tagged | ✅ | GPL-3.0 |
| [TEESimulator-RS](https://github.com/Enginex0/TEESimulator-RS) | Integrity | TEE/key attestation, Rust | Not tagged | — | GPL-3.0 |
| [Tricky Addon - Update Target List](https://github.com/KOWX712/Tricky-Addon-Update-Target-List) | Integrity | TrickyStore, target.txt, WebUI | Not tagged | ✅ | Apache-2.0 |
| [Tricky Addon Enhanced](https://github.com/Enginex0/tricky-addon-enhanced) | Integrity | TrickyStore, keybox, security patch, WebUI | Not tagged | ✅ | GPL-3.0 |
| [Tricky Store](https://github.com/5ec1cff/TrickyStore) | Integrity | keystore, TrickyStore | Not tagged | — | — |
| [Tricky Store OSS](https://github.com/beakthoven/TrickyStoreOSS) | Integrity | keystore, TrickyStore, OSS | Not tagged | — | GPL-3.0 |
| [lkm4ctr Kernel Module](https://github.com/cyanmint/lkm4ctr) | KernelSU | kernel module, Docker, arm64 GKI | KernelSU | ✅ | UNKNOWN |
| [Magic Mount-rs](https://github.com/Tools-cx-app/meta-magic_mount-rs) | KernelSU | Magic Mount, metamodule | KernelSU | ✅ | GPL-3.0 |
| [ReSuSFS](https://github.com/ahmed-alnassif/ReSuSFS) | KernelSU | SuSFS, hiding, WebUI | KernelSU | ✅ | GPL-3.0 |
| [SUSFS-FOR-KERNELSU](https://github.com/sidex15/susfs4ksu-module) | KernelSU | SuSFS, root hiding, KernelSU | KernelSU | ✅ | GPL-3.0 |
| [ADBlocker](https://github.com/lihenggui/ADBlocker) | Privacy | adblock, trackers, privacy | Not tagged | — | GPL-3.0 |
| [Big Brother](https://github.com/lihenggui/bigbrother) | Privacy | privacy, anti-tracking | Not tagged | — | GPL-3.0 |
| [HMA-OSS Zygisk](https://github.com/frknkrc44/HMA-OSS) | Root Hide | Hide My Applist, app hiding, Zygisk | Not tagged | — | GPL-3.0 |
| [Mount Mask For Userspace](https://github.com/zelect0r/mmfu) | Root Hide | mount mask, userspace, Zygisk, WebUI | Not tagged | ✅ | GPL-3.0 |
| [Zygisk Assistant](https://github.com/snake-4/Zygisk-Assistant) | Root Hide | root hiding, Zygisk assistant | Not tagged | — | GPL-3.0 |
| [-𝗔𝗦𝗕 🛸](https://github.com/krilikd-factory/AutoSystemBoost) | Utility | system boost, performance, WebUI | Not tagged | ✅ | GPL-3.0 |
| [altdb](https://github.com/Dr-TSNG/altdb) | Utility | alt DB, utility | KernelSU | — | Apache-2.0 |
| [Android LUKS Mounter](https://github.com/rexackermann/android-luks-mounter) | Utility | LUKS, encrypted images, mount | Not tagged | ✅ | MIT |
| [AshReXcue BootLoop Protector](https://github.com/RipperHybrid/AshLooper) | Utility | bootloop protection, recovery, WebUI | Magisk, KernelSU, APatch | ✅ | GPL-3.0 |
| [Auriya](https://github.com/pavelc4/auriya) | Utility | utility, tweaks | Not tagged | — | GPL-3.0 |
| [DT2W Fix for OnePlus 8T](https://github.com/zelect0r/dt2w-fix) | Utility | double-tap-to-wake, OnePlus 8T | Not tagged | — | GPL-3.0 |
| [GMS Optimizer Reborn](https://github.com/ferrdishx/gms-optimizer-reborn) | Utility | GMS Doze, battery, optimization | Magisk, KernelSU, APatch | — | GPL-2.0 |
| [Hybrid Mount](https://github.com/Hybrid-Mount/meta-hybrid_mount) | Utility | mount, metamodule, WebUI | KernelSU | ✅ | GPL-3.0 |
| [HyperOS Torch Hold](https://github.com/mchipta/HyperOS-Torch-Hold) | Utility | HyperOS, flashlight, power button | Magisk | — | — |
| [imgdrive](https://github.com/rexackermann/imgdrive) | Utility | image mount, drives | Not tagged | ✅ | GPL-3.0 |
| [KernelSU-Tailscaled](https://github.com/WayneShao/KernelSU-Tailscaled) | Utility | Tailscale, VPN, WebUI | Not tagged | ✅ | UNKNOWN |
| [LMK Controller](https://github.com/ferrdishx/LMK-Controller) | Utility | LMK tuning, RAM, WebUI | Magisk, KernelSU | ✅ | MIT |
| [MSD](https://github.com/chenxiaolong/MSD) | Utility | mass storage device, USB | Not tagged | — | GPL-3.0 |
| [OTA Security Patch Level Fix](https://github.com/zelect0r/ospl-fix) | Utility | OTA, security patch level, WebUI | Not tagged | ✅ | GPL-3.0 |
| [Shellscaled](https://github.com/KyuubiRan/Shellscaled) | Utility | shell, scaling, utility | Not tagged | ✅ | UNKNOWN |
| [SideWire](https://github.com/mzggr0914/sidewire) | Utility | ADB/wireless, Sidewire | Not tagged | ✅ | GPL-3.0 |
| [SSMCP](https://github.com/LIghtJUNction/ssmcp) | Utility | SSMCP, MCP server | Not tagged | — | MIT |
| [tailscale-bindhosts](https://github.com/PEMessage/tailscale-bindhosts) | Utility | Tailscale, bindhosts | Not tagged | — | GPL-3.0 |
| [TermuxSu](https://github.com/mariayuno/TermuxSu-Magisk) | Utility | Termux, su, root shell | Not tagged | — | MIT |
| [Yet Another Bootloop Protector](https://github.com/Magisk-Modules-Alt-Repo/YetAnotherBootloopProtector) | Utility | bootloop protection, SystemUI, recovery, WebUI | Magisk, KernelSU, APatch | ✅ | — |
| [zygisk-detach](https://github.com/j-hc/zygisk-detach) | Utility | Play Store, app detach, Zygisk | Not tagged | ✅ | GPL-3.0 |
| [Vector](https://github.com/JingMatrix/Vector) | Xposed | LSPosed/Xposed, mod framework | Not tagged | — | GPL-3.0 |
| [Meow Zygisk](https://github.com/MeowDump/MeowZygisk) | Zygisk | Zygisk, ReZygisk-based | Not tagged | ✅ | GPL-3.0 |
| [NeoZygisk](https://github.com/JingMatrix/NeoZygisk) | Zygisk | Zygisk implementation | Not tagged | — | GPL-3.0 |
| [NyaZygisk](https://github.com/HSSkyBoy/NyaZygisk) | Zygisk | Zygisk implementation, WebUI | Not tagged | ✅ | GPL-3.0 |
| [ReZygisk](https://github.com/PerformanC/ReZygisk) | Zygisk | Zygisk implementation | Not tagged | ✅ | GPL-3.0 |
| [YukiZygisk](https://github.com/Rouyashiki/YukiZygisk) | Zygisk | Zygisk implementation, WebUI | Not tagged | ✅ | Apache-2.0 |
| [Zygisk - FuseHide](https://github.com/XiaoTong6666/FuseHide) | Zygisk | Zygisk, hide/mount | Not tagged | — | Apache-2.0 |
| [Zygisk - Sui](https://github.com/XiaoTong6666/Sui) | Zygisk | Zygisk, root API (Shizuku-like) | Not tagged | — | GPL-3.0 |
| [Zygisk Next](https://github.com/LSPosed/ZygiskNext) | Zygisk | Zygisk implementation | Not tagged | ✅ | Proprietary |

## Categories

| Category | Count | Modules |
| --- | ---: | --- |
| Apps | 4 | [Music Morphe](https://github.com/j-hc/revanced-magisk-module), [OPCamera for OnePlus 6 / 6T](https://github.com/juliazero/OPCamera-6-6t), [OPCamera for OnePlus 8T / 9R](https://github.com/juliazero/OPCamera-source), [YouTube Morphe](https://github.com/j-hc/revanced-magisk-module) |
| Adblocking and Hosts Files | 3 | [bindhosts](https://github.com/bindhosts/bindhosts), [IHateAds](https://github.com/ash-iir/ihateads), [StevenBlock](https://github.com/mikropsoft/StevenBlock) |
| Battery | 5 | [Advanced Charging Controller (ACC) with WebUI](https://github.com/Infiniti151/acc-with-webui), [CPU Screen Off](https://github.com/rexackermann/magisk-cpu-disable-screenoff), [Frosty - Battery Saver](https://github.com/Drsexo/Frosty), [HyperCool - Heat & Battery Fix](https://github.com/yudharn/HyperCool), [Smart Bypass Charging](https://github.com/mhmithu/Smart-Bypass-Charging) |
| Customization | 4 | [COPG](https://copg.my), [HyperUnlocked](https://github.com/ukriu/HyperUnlocked), [iOS 26.4 Emoji font](https://github.com/Keinta15/Magisk-iOS-Emoji), [LiveBoot](https://github.com/symbuzzer/livebootmodule) |
| Integrity | 15 | [.𝙄𝙣𝙩𝙚𝙜𝙧𝙞𝙩𝙮 𝘽𝙤𝙭 📦](https://github.com/MeowDump/Integrity-Box), [AlwaysStrong](https://gitlab.com/Evokerr/AlwaysStrong), [AlwaysStrong [Inject]](https://gitlab.com/Evokerr/AlwaysStrong), [AlwaysStrong [Lite]](https://gitlab.com/Evokerr/AlwaysStrong), [Oh My Keymint](https://github.com/qwq233/OhMyKeymint), [Play Integrity Fix [INJECT]](https://github.com/KOWX712/PlayIntegrityFix), [Play Integrity Fork](https://github.com/osm0sis/PlayIntegrityFork), [RKP Manufacturer Auto-Match](https://github.com/Najip/RKP-Mfr-Auto-Match), [Specter](https://github.com/dpejoh/specter), [TEESimulator](https://github.com/JingMatrix/TEESimulator), [TEESimulator-RS](https://github.com/Enginex0/TEESimulator-RS), [Tricky Addon - Update Target List](https://github.com/KOWX712/Tricky-Addon-Update-Target-List), [Tricky Addon Enhanced](https://github.com/Enginex0/tricky-addon-enhanced), [Tricky Store](https://github.com/5ec1cff/TrickyStore), [Tricky Store OSS](https://github.com/beakthoven/TrickyStoreOSS) |
| KernelSU | 4 | [lkm4ctr Kernel Module](https://github.com/cyanmint/lkm4ctr), [Magic Mount-rs](https://github.com/Tools-cx-app/meta-magic_mount-rs), [ReSuSFS](https://github.com/ahmed-alnassif/ReSuSFS), [SUSFS-FOR-KERNELSU](https://github.com/sidex15/susfs4ksu-module) |
| Privacy | 2 | [ADBlocker](https://github.com/lihenggui/ADBlocker), [Big Brother](https://github.com/lihenggui/bigbrother) |
| Root Hide | 3 | [HMA-OSS Zygisk](https://github.com/frknkrc44/HMA-OSS), [Mount Mask For Userspace](https://github.com/zelect0r/mmfu), [Zygisk Assistant](https://github.com/snake-4/Zygisk-Assistant) |
| Utility | 21 | [-𝗔𝗦𝗕 🛸](https://github.com/krilikd-factory/AutoSystemBoost), [altdb](https://github.com/Dr-TSNG/altdb), [Android LUKS Mounter](https://github.com/rexackermann/android-luks-mounter), [AshReXcue BootLoop Protector](https://github.com/RipperHybrid/AshLooper), [Auriya](https://github.com/pavelc4/auriya), [DT2W Fix for OnePlus 8T](https://github.com/zelect0r/dt2w-fix), [GMS Optimizer Reborn](https://github.com/ferrdishx/gms-optimizer-reborn), [Hybrid Mount](https://github.com/Hybrid-Mount/meta-hybrid_mount), [HyperOS Torch Hold](https://github.com/mchipta/HyperOS-Torch-Hold), [imgdrive](https://github.com/rexackermann/imgdrive), [KernelSU-Tailscaled](https://github.com/WayneShao/KernelSU-Tailscaled), [LMK Controller](https://github.com/ferrdishx/LMK-Controller), [MSD](https://github.com/chenxiaolong/MSD), [OTA Security Patch Level Fix](https://github.com/zelect0r/ospl-fix), [Shellscaled](https://github.com/KyuubiRan/Shellscaled), [SideWire](https://github.com/mzggr0914/sidewire), [SSMCP](https://github.com/LIghtJUNction/ssmcp), [tailscale-bindhosts](https://github.com/PEMessage/tailscale-bindhosts), [TermuxSu](https://github.com/mariayuno/TermuxSu-Magisk), [Yet Another Bootloop Protector](https://github.com/Magisk-Modules-Alt-Repo/YetAnotherBootloopProtector), [zygisk-detach](https://github.com/j-hc/zygisk-detach) |
| Xposed | 1 | [Vector](https://github.com/JingMatrix/Vector) |
| Zygisk | 8 | [Meow Zygisk](https://github.com/MeowDump/MeowZygisk), [NeoZygisk](https://github.com/JingMatrix/NeoZygisk), [NyaZygisk](https://github.com/HSSkyBoy/NyaZygisk), [ReZygisk](https://github.com/PerformanC/ReZygisk), [YukiZygisk](https://github.com/Rouyashiki/YukiZygisk), [Zygisk - FuseHide](https://github.com/XiaoTong6666/FuseHide), [Zygisk - Sui](https://github.com/XiaoTong6666/Sui), [Zygisk Next](https://github.com/LSPosed/ZygiskNext) |
| WebUI (feature) | 42 | [-𝗔𝗦𝗕 🛸](https://github.com/krilikd-factory/AutoSystemBoost), [.𝙄𝙣𝙩𝙚𝙜𝙧𝙞𝙩𝙮 𝘽𝙤𝙭 📦](https://github.com/MeowDump/Integrity-Box), [Advanced Charging Controller (ACC) with WebUI](https://github.com/Infiniti151/acc-with-webui), [AlwaysStrong](https://gitlab.com/Evokerr/AlwaysStrong), [AlwaysStrong [Inject]](https://gitlab.com/Evokerr/AlwaysStrong), [AlwaysStrong [Lite]](https://gitlab.com/Evokerr/AlwaysStrong), [Android LUKS Mounter](https://github.com/rexackermann/android-luks-mounter), [AshReXcue BootLoop Protector](https://github.com/RipperHybrid/AshLooper), [bindhosts](https://github.com/bindhosts/bindhosts), [COPG](https://copg.my), [CPU Screen Off](https://github.com/rexackermann/magisk-cpu-disable-screenoff), [Frosty - Battery Saver](https://github.com/Drsexo/Frosty), [Hybrid Mount](https://github.com/Hybrid-Mount/meta-hybrid_mount), [HyperCool - Heat & Battery Fix](https://github.com/yudharn/HyperCool), [HyperUnlocked](https://github.com/ukriu/HyperUnlocked), [IHateAds](https://github.com/ash-iir/ihateads), [imgdrive](https://github.com/rexackermann/imgdrive), [KernelSU-Tailscaled](https://github.com/WayneShao/KernelSU-Tailscaled), [lkm4ctr Kernel Module](https://github.com/cyanmint/lkm4ctr), [LMK Controller](https://github.com/ferrdishx/LMK-Controller), [Magic Mount-rs](https://github.com/Tools-cx-app/meta-magic_mount-rs), [Meow Zygisk](https://github.com/MeowDump/MeowZygisk), [Mount Mask For Userspace](https://github.com/zelect0r/mmfu), [NyaZygisk](https://github.com/HSSkyBoy/NyaZygisk), [OTA Security Patch Level Fix](https://github.com/zelect0r/ospl-fix), [Play Integrity Fix [INJECT]](https://github.com/KOWX712/PlayIntegrityFix), [ReSuSFS](https://github.com/ahmed-alnassif/ReSuSFS), [ReZygisk](https://github.com/PerformanC/ReZygisk), [RKP Manufacturer Auto-Match](https://github.com/Najip/RKP-Mfr-Auto-Match), [Shellscaled](https://github.com/KyuubiRan/Shellscaled), [SideWire](https://github.com/mzggr0914/sidewire), [Smart Bypass Charging](https://github.com/mhmithu/Smart-Bypass-Charging), [Specter](https://github.com/dpejoh/specter), [StevenBlock](https://github.com/mikropsoft/StevenBlock), [SUSFS-FOR-KERNELSU](https://github.com/sidex15/susfs4ksu-module), [TEESimulator](https://github.com/JingMatrix/TEESimulator), [Tricky Addon - Update Target List](https://github.com/KOWX712/Tricky-Addon-Update-Target-List), [Tricky Addon Enhanced](https://github.com/Enginex0/tricky-addon-enhanced), [Yet Another Bootloop Protector](https://github.com/Magisk-Modules-Alt-Repo/YetAnotherBootloopProtector), [YukiZygisk](https://github.com/Rouyashiki/YukiZygisk), [Zygisk Next](https://github.com/LSPosed/ZygiskNext), [zygisk-detach](https://github.com/j-hc/zygisk-detach) |

## Included modules (70)

The full index (all versions/metadata) is in [`json/modules.json`](json/modules.json).

### Apps
- [Music Morphe](https://github.com/j-hc/revanced-magisk-module) - Music Morphe module
- [OPCamera for OnePlus 6 / 6T](https://github.com/juliazero/OPCamera-6-6t) - OxygenOS Camera 3.14.40 for Android 15/17 on OnePlus 6 / 6T. Magisk / KernelSU / APatch. `APatch`, `KernelSU`, `Magisk`
- [OPCamera for OnePlus 8T / 9R](https://github.com/juliazero/OPCamera-source) - OxygenOS Camera 5.9.84 for Android 17 on OnePlus 8T / 9R. Magisk / KernelSU / APatch. `APatch`, `KernelSU`, `Magisk`
- [YouTube Morphe](https://github.com/j-hc/revanced-magisk-module) - YouTube Morphe module

### Adblocking and Hosts Files
- [bindhosts](https://github.com/bindhosts/bindhosts) - Systemless hosts for APatch, KernelSU and Magisk `APatch`, `KernelSU`, `Magisk`, `Utility`
- [IHateAds](https://github.com/ash-iir/ihateads) - Zero-reboot Rust ad blocker (DNS/HTTPS filtering, per-app firewall, DPI bypass, WireGuard) for rooted Android; keeps VPN slot f... `Privacy`, `Utility`, `KernelSU`, `APatch`, `Magisk`, `WebUI`
- [StevenBlock](https://github.com/mikropsoft/StevenBlock) - Systemless ad blocker with 7 curated lists, add-ons, live apply, WebUI, health check and automatic rollback `APatch`, `KernelSU`, `Magisk`, `WebUI`, `Utility`

### Battery
- [Advanced Charging Controller (ACC) with WebUI](https://github.com/Infiniti151/acc-with-webui) - Extend your battery's service life by controlling charging current, temperature, and voltage (WebUI). `WebUI`
- [CPU Screen Off](https://github.com/rexackermann/magisk-cpu-disable-screenoff) - Parks CPU cores on screen off to save battery (default: cores 2-7, configurable). WebUI for live status, config, and log. Batte...
- [Frosty - Battery Saver](https://github.com/Drsexo/Frosty) - Maximum battery saving and GMS optimization. Freeze GMS services, enable doze, nuke logs, apply kernel tweaks. Use WebUI button...
- [HyperCool - Heat & Battery Fix](https://github.com/yudharn/HyperCool) - Heat and battery fix: keeps the device cool and improves battery life, with an interactive WebUI `WebUI`
- [Smart Bypass Charging](https://github.com/mhmithu/Smart-Bypass-Charging) - Smart charging with bypass option, controlled via a Material 3 WebUI `WebUI`

### Customization
- [COPG](https://copg.my) - Advanced Android customization & spoofing: per-app device/CPU/GPU/IMEI/GPS spoofing, 120 FPS unlocker (Zygisk, WebUI). `APatch`, `KernelSU`, `Magisk`, `Utility`, `WebUI`, `Zygisk`
- [HyperUnlocked](https://github.com/ukriu/HyperUnlocked) - Unlock high-end features on Xiaomi MIUI/HyperOS devices (advanced blurs, lockstyles, wallpapers, control center; WebUI). `APatch`, `KernelSU`, `Magisk`, `WebUI`
- [iOS 26.4 Emoji font](https://github.com/Keinta15/Magisk-iOS-Emoji) - Systemlessly replaces emoji font with iOS 26.4 Emoji
- [LiveBoot](https://github.com/symbuzzer/livebootmodule) - A Magisk, KernelSU and APatch module that enables unix-style (verbose) boot animation for Android devices

### Integrity
- [.𝙄𝙣𝙩𝙚𝙜𝙧𝙞𝙩𝙮 𝘽𝙤𝙭 📦](https://github.com/MeowDump/Integrity-Box) - A comprehensive suite designed to help apps remain compatible with compromised environments `WebUI`
- [AlwaysStrong](https://gitlab.com/Evokerr/AlwaysStrong) - Strong Play Integrity in one drop-in module. TEESimulator-RS + PlayIntegrityFork, auto-refreshed. Tap Action.
- [AlwaysStrong [Inject]](https://gitlab.com/Evokerr/AlwaysStrong) - [Inject build] Strong Play Integrity in one drop-in module. Hardware attestation + an auto-refreshed Pixel fingerprint. Tap Act...
- [AlwaysStrong [Lite]](https://gitlab.com/Evokerr/AlwaysStrong) - [PIF-less / Lite] Hardware attestation + auto keybox updates, no PlayIntegrityFork. For setups where the bundled PIF conflicts...
- [Oh My Keymint](https://github.com/qwq233/OhMyKeymint) - Custom keystore implementation for Android Keystore Spoofer
- [Play Integrity Fix [INJECT]](https://github.com/KOWX712/PlayIntegrityFix) - Universal modular fix for Play Integrity on devices running Android 8-17
- [Play Integrity Fork](https://github.com/osm0sis/PlayIntegrityFork) - Fix <A13 Play Integrity DEVICE verdict
- [RKP Manufacturer Auto-Match](https://github.com/Najip/RKP-Mfr-Auto-Match) - Auto-detect the RKP keybox manufacturer (map[3]) and match properties accordingly
- [Specter](https://github.com/dpejoh/specter) - Unified Play Integrity and root hiding stack for Android `WebUI`
- [TEESimulator](https://github.com/JingMatrix/TEESimulator) - Redirects key attestation for selected apps to an in-process reference KeyMint trusted application.
- [TEESimulator-RS](https://github.com/Enginex0/TEESimulator-RS) - Software simulation for Android hardware-backed key pairs with key attestation
- [Tricky Addon - Update Target List](https://github.com/KOWX712/Tricky-Addon-Update-Target-List) - A WebUI to conifgure tricky store target.txt `WebUI`
- [Tricky Addon Enhanced](https://github.com/Enginex0/tricky-addon-enhanced) - Enhanced TrickyStore addon with dual-source keybox, auto security patch, conflict detection & sleek WebUI `WebUI`
- [Tricky Store](https://github.com/5ec1cff/TrickyStore) - A trick of keystore
- [Tricky Store OSS](https://github.com/beakthoven/TrickyStoreOSS) - A trick of keystore but open source.

### KernelSU
- [lkm4ctr Kernel Module](https://github.com/cyanmint/lkm4ctr) - Kernel module that runs Docker on arm64 GKI KMIs via KernelSU
- [Magic Mount-rs](https://github.com/Tools-cx-app/meta-magic_mount-rs) - An implementation of a metamodule using Magic Mount, Based on MKSU, Template is from meta-overlay. `Utility`
- [ReSuSFS](https://github.com/ahmed-alnassif/ReSuSFS) - SuSFS for KernelSU (built-in & LKM) with strong hiding by default and WebUI `WebUI`
- [SUSFS-FOR-KERNELSU](https://github.com/sidex15/susfs4ksu-module) - An addon root hiding service for KernelSU compiled with patched kernel source.

### Privacy
- [ADBlocker](https://github.com/lihenggui/ADBlocker) - Filters Android app traffic with browser ad-blocking lists (EasyList, uBlock Origin, AdGuard), including HTTPS `Adblocking and Hosts Files`, `Utility`
- [Big Brother](https://github.com/lihenggui/bigbrother) - Records app access to private data and shows you what apps look at behind your back `Utility`

### Root Hide
- [HMA-OSS Zygisk](https://github.com/frknkrc44/HMA-OSS) - A Zygisk backend for HMA-OSS `Zygisk`
- [Mount Mask For Userspace](https://github.com/zelect0r/mmfu) - Mount Mask For Userspace (formerly Mount Unveil). No-hook Zygisk module, default all=1: cleans module-owned mounts in the priva... `Zygisk`, `WebUI`
- [Zygisk Assistant](https://github.com/snake-4/Zygisk-Assistant) - A Zygisk module to hide root.

### Utility
- [-𝗔𝗦𝗕 🛸](https://github.com/krilikd-factory/AutoSystemBoost) - All-in-one system tweaker for OnePlus: CPU governor, thermal & battery management, Wi-Fi/DSP/display optimizations, with a 13-l... `WebUI`
- [altdb](https://github.com/Dr-TSNG/altdb) - Alternative ADB server over TCP or guest-to-host vsock for KernelSU. `KernelSU`
- [Android LUKS Mounter](https://github.com/rexackermann/android-luks-mounter) - Professional storage management for LUKS and plain drives on Android. Supports auto-mounting, Termux integration, and more.
- [AshReXcue BootLoop Protector](https://github.com/RipperHybrid/AshLooper) - 🔰 Your safety net for bad modules. Catches boot loops, disables the culprits. `APatch`, `KernelSU`, `Magisk`, `WebUI`
- [Auriya](https://github.com/pavelc4/auriya) - Rust/Kotlin performance module for rooted devices: per-game profiles for target FPS and refresh rate, automated Do Not Disturb,...
- [DT2W Fix for OnePlus 8T](https://github.com/zelect0r/dt2w-fix) - Restores Double Tap to Wake by enabling the touchpanel DT2W proc interface during boot.
- [GMS Optimizer Reborn](https://github.com/ferrdishx/gms-optimizer-reborn) - Forces Google Play Services into battery optimization, enabling real Doze mode savings. `APatch`, `KernelSU`, `Magisk`
- [Hybrid Mount](https://github.com/Hybrid-Mount/meta-hybrid_mount) - Mount orchestration metamodule for KernelSU and APatch `KernelSU`
- [HyperOS Torch Hold](https://github.com/mchipta/HyperOS-Torch-Hold) - Hold the physical power button to toggle Xiaomi's stock flashlight on HyperOS (600 ms threshold; Magisk module action also togg... `Magisk`
- [imgdrive](https://github.com/rexackermann/imgdrive) - Two-stage encrypted image drive: LUKS2+F2FS local mount or raw USB export via isodrive
- [KernelSU-Tailscaled](https://github.com/WayneShao/KernelSU-Tailscaled) - Tailscale with KernelSU integration and WebUI control `WebUI`
- [LMK Controller](https://github.com/ferrdishx/LMK-Controller) - Control Android's Low Memory Killer with profiles and a WebUI (KernelSU/Magisk). `KernelSU`, `Magisk`, `WebUI`
- [MSD](https://github.com/chenxiaolong/MSD) - Emulate mass storage devices over USB `System`
- [OTA Security Patch Level Fix](https://github.com/zelect0r/ospl-fix) - Resets the system SPL to the real ROM SPL at boot so the built-in OTA updater no longer treats spoofed dates as a downgrade. In... `WebUI`
- [Shellscaled](https://github.com/KyuubiRan/Shellscaled) - Tailscale for Android running as a Magisk/KernelSU daemon for root users
- [SideWire](https://github.com/mzggr0914/sidewire) - Native Android Bridge (ADB alternative) for KernelSU: manage your device over a network protocol
- [SSMCP](https://github.com/LIghtJUNction/ssmcp) - MCP gateway module for Magisk: exposes Model Context Protocol endpoints on-device
- [tailscale-bindhosts](https://github.com/PEMessage/tailscale-bindhosts) - Provides MagicDNS hosts entries via bindhosts
- [TermuxSu](https://github.com/mariayuno/TermuxSu-Magisk) - Full native Termux shell from any root session. Correct UID/GID/groups, SELinux domain, MCS, mount namespace. Donorless archite...
- [Yet Another Bootloop Protector](https://github.com/Magisk-Modules-Alt-Repo/YetAnotherBootloopProtector) - Monitors boot/system and disables Magisk/KernelSU/APatch modules on bootloop or SystemUI failure to recover the device. `APatch`, `KernelSU`, `Magisk`, `WebUI`
- [zygisk-detach](https://github.com/j-hc/zygisk-detach) - Detaches installed apps from Play Store `Zygisk`

### Xposed
- [Vector](https://github.com/JingMatrix/Vector) - A modern, Xposed-compatible framework for Android application hooking. (Android 8.1 ~ 17)

### Zygisk
- [Meow Zygisk](https://github.com/MeowDump/MeowZygisk) - Transparent Zygisk implementation (ReZygisk-based) for Magisk/KernelSU.
- [NeoZygisk](https://github.com/JingMatrix/NeoZygisk) - Zygote injection with ptrace.
- [NyaZygisk](https://github.com/HSSkyBoy/NyaZygisk) - Zygote injection with ptrace.
- [ReZygisk](https://github.com/PerformanC/ReZygisk) - Standalone implementation of Zygisk.
- [YukiZygisk](https://github.com/Rouyashiki/YukiZygisk) - Standalone kernel-level Zygisk implementation (no Magisk Zygisk required)
- [Zygisk - FuseHide](https://github.com/XiaoTong6666/FuseHide) - Hides /sdcard paths per-UID in MediaProvider's FUSE filesystem
- [Zygisk - Sui](https://github.com/XiaoTong6666/Sui) - Modern superuser solution (fork of Sui), requires Magisk 24+ with Zygisk
- [Zygisk Next](https://github.com/LSPosed/ZygiskNext) - Standalone implementation of Zygisk.

## Automatic updates

GitHub Actions checks for new upstream GitHub releases several times per hour. The MMRL index and each module's update metadata are rebuilt automatically. After an upstream release, it can take a few minutes before the new version appears in MMRL and on the repository page. An external scheduler can trigger the check immediately with a `repository_dispatch` event of type `upstream-release`.

AlwaysStrong is tracked from its GitLab releases. Its three variants are published as separate entries in MMRL - **AlwaysStrong** (PlayIntegrityFork), **AlwaysStrong [Inject]** and **AlwaysStrong [Lite]** (PIF-less) - so you can pick the one that matches your setup. Every published release of each variant is listed in the index, so older builds remain installable instead of being replaced by the newest one.

Both OPCamera variants are tracked from [juliazero/OPCamera-8t-9r](https://github.com/juliazero/OPCamera-8t-9r) and [juliazero/OPCamera-6-6t](https://github.com/juliazero/OPCamera-6-6t) like the other GitHub projects: every new upstream release is synchronized automatically, so MMRL installs the ZIP directly from the upstream release.

## Outdated or removed modules

If a module in this repository has been archived, paused, moved to a new upstream, deleted, or is no longer maintained, please report it via [GitHub Issues](https://github.com/zelect0r/zamr/issues) so the index can be updated or the module removed. Pull requests that update the affected `modules/<id>/track.json` are welcome too.

## Support

If you find this repository useful and would like to support its development and maintenance, you can support me on Ko-fi.

[☕️ Support zelect0r/zamr on Ko-fi](https://ko-fi.com/zelect0r)

Your support helps me continue developing and maintaining zamr. Thank you! ❤️

## Requirements

- Android 8 or newer (depending on the module)
- A compatible root manager: Magisk, KernelSU, or APatch
- Check each module's supported architecture and Android API level before installing

## Safety

Root modules modify system behavior. Create a full backup before installation and read the upstream project's notes. Use at your own risk.

## License

Licenses may differ between modules and are listed in their `track.json` and module metadata. Repository metadata is Apache-2.0 unless stated otherwise.

## Links

- [MMRL repository](https://zelect0r.github.io/zamr/)
- [Module index](json/modules.json)
- [GitHub Issues](https://github.com/zelect0r/zamr/issues)
