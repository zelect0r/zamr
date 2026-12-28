# zamr - zelect0r's Android Modules Repository
![](https://raw.githubusercontent.com/zelect0r/zamr/main/assets/zelect0r-banner.png)

A curated collection of root modules for **Magisk**, **KernelSU**, **APatch**, and **MMRL**.

[![Update modules](https://github.com/zelect0r/zamr/actions/workflows/update-modules.yml/badge.svg)](https://github.com/zelect0r/zamr/actions/workflows/update-modules.yml)
[![VirusTotal scan](https://github.com/zelect0r/zamr/actions/workflows/vt-scan.yml/badge.svg)](https://github.com/zelect0r/zamr/actions/workflows/vt-scan.yml)
[![Check upstream releases](https://github.com/zelect0r/zamr/actions/workflows/check-updates.yml/badge.svg)](https://github.com/zelect0r/zamr/actions/workflows/check-updates.yml)

---

### Module index: [zelect0r's android modules repository overview](https://zelect0r.github.io/zamr/)

Browse the full, current module list on the live page:
- **Search & filter** by module name, category, keyword, author, or compatibility
- **Sortable columns** for module, category, keywords, compatibility, WebUI, license, and VirusTotal
- **VirusTotal results** per release (`detections/total`) with a direct VirusTotal report link
- **Download & project links** for every module

**Update schedule**
- **Modules/index:** upstream GitHub/GitLab releases are checked automatically several times per hour; new versions usually appear within a few minutes after the index updates
- **VirusTotal:** latest release URLs are scanned automatically once daily (`03:45 UTC`) and can also be triggered manually; results appear on the live page after `json/vt.json` is updated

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

- [Module index (JSON)](json/modules.json)
- [VirusTotal results (JSON)](json/vt.json)
- [Source code](https://github.com/zelect0r/zamr)
- [GitHub Issues](https://github.com/zelect0r/zamr/issues)
- [Support on Ko-fi](https://ko-fi.com/zelect0r)
