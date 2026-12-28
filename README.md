# zamr - zelect0r's Android Modules Repository
![](https://raw.githubusercontent.com/zelect0r/zamr/main/assets/zelect0r-banner.png)

A curated collection of root modules for **Magisk**, **KernelSU**, **APatch**, and **MMRL**.

| |
|---|
| [![Check upstream releases](https://img.shields.io/github/actions/workflow/status/zelect0r/zamr/check-updates.yml?style=for-the-badge&success_color=4db80f&labelColor=444D56&label=Check%20upstream%20releases&logo=github&cacheSeconds=600)](https://github.com/zelect0r/zamr/actions/workflows/check-updates.yml) |
| [![Download stats](https://img.shields.io/github/actions/workflow/status/zelect0r/zamr/download-stats.yml?style=for-the-badge&success_color=4db80f&labelColor=444D56&label=Download%20stats&logo=github&cacheSeconds=600)](https://github.com/zelect0r/zamr/actions/workflows/download-stats.yml) |
| [![Update modules](https://img.shields.io/github/actions/workflow/status/zelect0r/zamr/update-modules.yml?style=for-the-badge&success_color=4db80f&labelColor=444D56&label=Update%20modules&logo=github&cacheSeconds=600)](https://github.com/zelect0r/zamr/actions/workflows/update-modules.yml) |
| [![VirusTotal viruschecker](https://img.shields.io/github/actions/workflow/status/zelect0r/zamr/vt-scan.yml?style=for-the-badge&success_color=4db80f&labelColor=444D56&label=VirusTotal%20viruschecker&logo=github&cacheSeconds=600)](https://github.com/zelect0r/zamr/actions/workflows/vt-scan.yml) |
| [![Watchdog](https://img.shields.io/github/issues/zelect0r/zamr/watchdog?style=for-the-badge&color=4db80f&logo=github&labelColor=444D56&cacheSeconds=600&v=2)](https://github.com/zelect0r/zamr/issues?q=is%3Aissue+label%3Awatchdog) |
| [![Total Views](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fzelect0r.github.io%2Fzamr%2Fjson%2Frepo_views.json&query=%24.total_views&label=Total%20Views&color=4db80f&style=for-the-badge&logo=github&labelColor=444D56&cacheSeconds=600&v=2)](https://github.com/zelect0r/zamr/) |
| [![Total module downloads](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fzelect0r.github.io%2Fzamr%2Fjson%2Fdownloads.json&query=%24.total_downloads&label=Total%20module%20downloads&color=4db80f&style=for-the-badge&logo=github&labelColor=444D56&cacheSeconds=600&v=3)](https://github.com/zelect0r/zamr/) |
| [![Top downloads](https://img.shields.io/badge/Top%20downloads-Open%20live%20index-4db80f?style=for-the-badge&logo=github&labelColor=444D56)](https://zelect0r.github.io/zamr/#top-section) |

<sub>Views are counted cumulatively from 28 Dec 2026 onward (GitHub only provides the last 14 days).</sub>
<sub>Download counts aggregate the latest release of each published module (GitHub release assets).</sub>

---

[![Module overview](https://img.shields.io/badge/Module%20overview-Click%20or%20tap%20to%20open%20live%20index-4db80f?style=for-the-badge&logo=github&labelColor=444D56)](https://zelect0r.github.io/zamr/)

Browse the full, current module list on the live page:
- **Search & filter** by module name, category, compatibility, keyword, author, or text
- **Sortable columns** for module, updated, category, keywords, compatibility, WebUI, license, API, arch, and VirusTotal
- **Top 10 downloads** leaderboard from GitHub release download counts
- **VirusTotal results** per release (`detections/total`) with a direct VirusTotal report link
- **CSV / JSON export** of the filtered index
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

## Adding a new module

Each module lives in `modules/<id>/track.json` plus an auto-generated `update.json`. A minimal track looks like this:

```json
{
  "id": "my-module",
  "name": "My Module",
  "author": "Author",
  "description": "What it does",
  "homepage": "https://github.com/author/my-module",
  "update_to": "https://github.com/author/my-module",
  "license": "MIT",
  "category": ["Utility"],
  "version": "v1.0.0"
}
```

GitHub releases of the `update_to` repository are checked automatically several times per hour. The index, the published `modules/<id>/update.json`, and the repository signature are rebuilt on every change, so new versions appear in MMRL and on the live page without manual work.

Please keep the metadata accurate: only add categories that reflect the module (including `Magisk`/`KernelSU`/`APatch` compatibility tags), set `maxApi` only when you can verify it upstream, and prefer real `module.prop` version codes over synthetic ones.

## Outdated or removed modules

If a module in this repository has been archived, paused, moved to a new upstream, deleted, or is no longer maintained, please report it via [GitHub Issues](https://github.com/zelect0r/zamr/issues) so the index can be updated or the module removed. Pull requests that update the affected `modules/<id>/track.json` are welcome too.

## Troubleshooting

- **MMRL shows a signature warning.** The signed index is regenerated by CI on every push. If the warning persists, make sure you use the latest repository URL (`https://zelect0r.github.io/zamr/`) and that your MMRL build supports repository signatures.
- **A module does not show its newest version.** Upstream releases are polled several times per hour; after a fresh release, wait a few minutes and refresh in MMRL. If it still lags, check whether the upstream release actually contains a flashable ZIP with `module.prop`.
- **VirusTotal shows "Scan pending" for a long time.** Scans run once daily (`03:45 UTC`) and on request. Public API results can take a while to become available; the live page refreshes automatically.
- **Something looks wrong in the live index.** Open an issue with the module name, the expected and actual values, and the version you looked at.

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
