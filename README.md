# zamr - zelect0r's Android Modules Repository
![](https://raw.githubusercontent.com/zelect0r/zamrm/main/assets/zelect0r-banner.png)

## zamrm - zelect0r's Android Modules Repository Manager

**zamrm - zelect0r's Android Modules Repository Manager** is the companion Android app for this repository.
Manage every module directly from your phone - no PC required.

Works with **Magisk**, **KernelSU** and **APatch** (Android 8+).

**Highlights:**

- Browse and search the repo with category filters and sorting (installed first, name, recent, size)
- Install, update, re-install or uninstall modules with per-module download progress and a compatibility check (API level, ABI, conflicts) before flashing
- Every module download is verified against its published SHA-256 hash; the app also verifies its own app updates (release digest + signing certificate)
- Multi-select batch operations: install/update, enable/disable, uninstall
- Open module **WebUIs** in-app (KernelSU/APatch-style `ksu` bridge) and run module actions
- Back up module data as `tar.gz`, export the installed list as JSON, view Magisk/KernelSU/APatch and module logs
- **Safe mode** with bootloop protection - if the device fails to boot 3 times, all modules are re-enabled automatically
- In-app updater: checks GitHub releases automatically (every 6 h) and on demand, shows the changelog, downloads and installs updates
- Offline cache, Material You colors, AMOLED/dark/light themes

The module index used by the app is **signed** (`json/modules.sig`); the app rejects tampered or unsigned index data.

📲 **Download:** [zamrm - zelect0r's Android Modules Repository Manager](https://github.com/zelect0r/zamrm/releases/latest) · [Screenshots](https://github.com/zelect0r/zamrm/tree/main/screenshots)

**Screenshots:**

| Home |
| --- |
| ![Home](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/00-home_tab_zamrm.png) |

| First start | Root method | Appearance |
| --- | --- | --- |
| ![First start](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/01-first_start.png) | ![Root method](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/02-root_method.png) | ![Appearance](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/03-appearance.png) |

| Settings: colors | Settings: language & safe mode | Settings: backup & root |
| --- | --- | --- |
| ![Colors](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/04-settings_colors.png) | ![Language & safe mode](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/05-settings_language-safe_mode.png) | ![Backup & root](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/06-settings_backup_root.png) |

| Settings: app updates | Settings: update interval | Settings: about |
| --- | --- | --- |
| ![App updates](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/07-settings_app_updater.png) | ![Update interval](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/08-settings_updater_interval.png) | ![About](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/09-settings_about.png) |

| Updates | Installed modules | Detail: installed module |
| --- | --- | --- |
| ![Updates](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/10-updates.png) | ![Installed modules](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/11-installes_modules.png) | ![Detail installed](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/12-detail_card_installed_module.png) |

| Detail: links & readme | WebUI | Disable module |
| --- | --- | --- |
| ![Links & readme](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/13-detail_card_links-readme.png) | ![WebUI](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/14-webui.png) | ![Disable](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/15-disable_module.png) |

| Multi-uninstall | Installed: third-party | Repo |
| --- | --- | --- |
| ![Multi-uninstall](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/16-multi_uninstall.png) | ![Third-party](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/17-installed_third_party.png) | ![Repo](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/18-repo.png) |

| Repo: not installed | Repo multi-select | Install third-party |
| --- | --- | --- |
| ![Not installed](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/19-repo_non_installed.png) | ![Multi install](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/20-repo_multi_install.png) | ![Install third-party](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/21-install_third_party.png) |

| Repo filter | Widgets |
| --- | --- |
| ![Filter](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/22-repo_filter.png) | ![Widgets](https://raw.githubusercontent.com/zelect0r/zamrm/main/screenshots/23-widgets-standard_and_accent_color.png) |

A curated collection of root modules for **Magisk**, **KernelSU**, **APatch**, and **MMRL**.

## Add to MMRL

> **MMRL:** Please use [MMRL v34016](https://github.com/MMRLApp/MMRL/releases/tag/v34016). Other MMRL versions are currently broken.

The repository selection feature has finally been added to MMRL.
Open MMRL, tap "repos", tap "Explore more repos",
scroll down to "zamr", tap on it and add it.

Or manually:

In MMRL, open **Repositories → Add** and enter this base URL:

```text
https://zelect0r.github.io/zamr/
```

Do not enter `repo.json` or `json/modules.json`. MMRL loads the module index from the base URL automatically.

## Categories

| Category | Modules |
| --- | --- |
| Apps | YouTube Morphe, Music Morphe |
| Battery | Frosty, CPU Screen Off, HyperCool, Smart Bypass Charging |
| Customization | iOS Emoji, LiveBoot, OPCamera |
| Integrity | AlwaysStrong (Fork, Inject, Lite), Integrity Box, Oh My Keymint, Play Integrity Fix, Play Integrity Fork, Specter, TEESimulator, TEESimulator-RS, Tricky Addon Enhanced, Tricky Addon Target List, Tricky Store, Tricky Store OSS, RKP Manufacturer Auto-Match |
| KernelSU | SUSFS for KernelSU, Hybrid Mount, lkm4ctr, ReSuSFS |
| Privacy | ADBlocker, Big Brother |
| Root Hide | Zygisk Assistant, HMA-OSS Zygisk, Mount Mask For Userspace |
| Utility | AshReXcue, zygisk-detach, bindhosts, StevenBlock, MSD, DT2W Fix, OSPL-Fix, Root Disable Enable Switch, Android LUKS Mounter, TermuxSu, imgdrive, AutoSystemBoost, Auriya, Shellscaled, KernelSU-Tailscaled, SSMCP, SideWire, Tailscale Bindhosts |
| Xposed | Vector |
| Zygisk | Zygisk Next, NeoZygisk, ReZygisk, Meow Zygisk, NyaZygisk, Mount Mask For Userspace, YukiZygisk, FuseHide, Sui |
| WebUI | AshReXcue, Tricky Addon Enhanced, Tricky Addon Target List, Integrity Box, StevenBlock, OSPL-Fix, Mount Mask For Userspace, Root Disable Enable Switch, NyaZygisk, Specter, AutoSystemBoost, HyperCool, ReSuSFS, KernelSU-Tailscaled, Smart Bypass Charging |

## Included modules

The MMRL index currently publishes 60 modules:

- [Zygisk Next](https://github.com/LSPosed/ZygiskNext), [NeoZygisk](https://github.com/JingMatrix/NeoZygisk), [ReZygisk](https://github.com/PerformanC/ReZygisk), [Meow Zygisk](https://github.com/MeowDump/MeowZygisk), [NyaZygisk](https://github.com/HSSkyBoy/NyaZygisk), [YukiZygisk](https://github.com/Rouyashiki/YukiZygisk), [FuseHide](https://github.com/XiaoTong6666/FuseHide), and [Sui](https://github.com/XiaoTong6666/Sui)
- [Zygisk Assistant](https://github.com/snake-4/Zygisk-Assistant) and [zygisk-detach](https://github.com/j-hc/zygisk-detach)
- [ADBlocker](https://github.com/lihenggui/ADBlocker) and [Big Brother](https://github.com/lihenggui/bigbrother)
- [Mount Mask For Userspace](https://github.com/zelect0r/mmfu)
- [Play Integrity Fix](https://github.com/KOWX712/PlayIntegrityFix), [Play Integrity Fork](https://github.com/osm0sis/PlayIntegrityFork), and [Specter](https://github.com/dpejoh/specter)
- [AlwaysStrong Fork](https://gitlab.com/Evokerr/AlwaysStrong), [AlwaysStrong Inject](https://gitlab.com/Evokerr/AlwaysStrong), and [AlwaysStrong Lite](https://gitlab.com/Evokerr/AlwaysStrong)
- [Integrity Box](https://github.com/MeowDump/Integrity-Box)
- [Oh My Keymint](https://github.com/qwq233/OhMyKeymint)
- [TEESimulator](https://github.com/JingMatrix/TEESimulator) and [TEESimulator-RS](https://github.com/Enginex0/TEESimulator-RS)
- [Tricky Addon Enhanced](https://github.com/Enginex0/tricky-addon-enhanced) and [Tricky Addon Target List](https://github.com/KOWX712/Tricky-Addon-Update-Target-List)
- [Tricky Store](https://github.com/5ec1cff/TrickyStore) and [Tricky Store OSS](https://github.com/beakthoven/TrickyStoreOSS)
- [RKP Manufacturer Auto-Match](https://github.com/Najip/RKP-Mfr-Auto-Match)
- [SUSFS for KernelSU](https://github.com/sidex15/susfs4ksu-module), [lkm4ctr](https://github.com/cyanmint/lkm4ctr), and [ReSuSFS](https://github.com/ahmed-alnassif/ReSuSFS)
- [Vector](https://github.com/JingMatrix/Vector)
- [iOS Emoji](https://github.com/Keinta15/Magisk-iOS-Emoji)
- [LiveBoot](https://github.com/symbuzzer/livebootmodule)
- [OPCamera](https://github.com/juliazero/OPCamera-8t-9r) for OnePlus 8T / 9R (kebab, lemonades), tracked from [juliazero/OPCamera-8t-9r](https://github.com/juliazero/OPCamera-8t-9r)
- [YouTube Morphe](https://github.com/j-hc/revanced-magisk-module) and [Music Morphe](https://github.com/j-hc/revanced-magisk-module)
- [HMA-OSS Zygisk](https://github.com/frknkrc44/HMA-OSS)
- [Hybrid Mount](https://github.com/Hybrid-Mount/meta-hybrid_mount)
- [bindhosts](https://github.com/bindhosts/bindhosts)
- [StevenBlock](https://github.com/mikropsoft/StevenBlock)
- [AshReXcue Bootloop Protector](https://github.com/RipperHybrid/AshLooper)
- [DT2W Fix](https://github.com/zelect0r/dt2w-fix)
- [OSPL-Fix](https://github.com/zelect0r/ospl-fix)
- [Root Disable Enable Switch](https://github.com/zelect0r/rdes)
- [MSD](https://github.com/chenxiaolong/MSD)
- [Frosty](https://github.com/Drsexo/Frosty)
- [CPU Screen Off](https://github.com/rexackermann/magisk-cpu-disable-screenoff), [HyperCool](https://github.com/yudharn/HyperCool), and [Smart Bypass Charging](https://github.com/mhmithu/Smart-Bypass-Charging)
- [Android LUKS Mounter](https://github.com/rexackermann/android-luks-mounter)
- [TermuxSu](https://github.com/mariayuno/TermuxSu-Magisk)
- [imgdrive](https://github.com/rexackermann/imgdrive)
- [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost), [Auriya](https://github.com/pavelc4/auriya), [Shellscaled](https://github.com/KyuubiRan/Shellscaled), [KernelSU-Tailscaled](https://github.com/WayneShao/KernelSU-Tailscaled), [SSMCP](https://github.com/LIghtJUNction/ssmcp), [SideWire](https://github.com/mzggr0914/sidewire), and [Tailscale Bindhosts](https://github.com/PEMessage/tailscale-bindhosts)

The complete index is available at [`json/modules.json`](json/modules.json).

## Automatic updates

GitHub Actions checks for new upstream GitHub releases several times per hour. The MMRL index and each module's update metadata are rebuilt automatically. After an upstream release, it can take a few minutes before the new version appears in MMRL and on the repository page. An external scheduler can trigger the check immediately with a `repository_dispatch` event of type `upstream-release`.

AlwaysStrong is tracked from its GitLab releases. Its three variants are published as separate entries in MMRL - **AlwaysStrong** (PlayIntegrityFork), **AlwaysStrong [Inject]** and **AlwaysStrong [Lite]** (PIF-less) - so you can pick the one that matches your setup. Every published release of each variant is listed in the index, so older builds remain installable instead of being replaced by the newest one.

OPCamera is tracked from [juliazero/OPCamera-8t-9r](https://github.com/juliazero/OPCamera-8t-9r) like the other GitHub projects: every new upstream release is synchronized automatically, so MMRL installs the ZIP directly from the upstream release.

## Outdated or removed modules

If a module in this repository has been archived, paused, moved to a new upstream, deleted, or is no longer maintained, please report it via [GitHub Issues](https://github.com/zelect0r/zamr/issues) so the index can be updated or the module removed. Pull requests that update the affected `modules/<id>/track.json` are welcome too.

## Support

If you find zamrm useful and would like to support its development and maintenance, you can support me on Ko-fi.

[☕️ Support zelect0r/zamr on Ko-fi](https://ko-fi.com/zelect0r)

Your support helps me continue developing and maintaining zamrm. Thank you! ❤️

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
