# zamr - zelect0r's Android Modules Repository
![](https://raw.githubusercontent.com/zelect0r/zamr/main/assets/zelect0r-banner.png)

A curated collection of root modules for **Magisk**, **KernelSU**, **APatch**, and **MMRL**.

<a href="https://github.com/zelect0r/zamr/actions/workflows/check-updates.yml"><img src="assets/badges/check-updates.svg" width="375" height="20" alt="Check upstream releases" align="left"></a>
<a href="https://github.com/zelect0r/zamr/actions/workflows/download-stats.yml"><img src="assets/badges/download-stats.svg" width="375" height="20" alt="Download stats" align="right"></a>
<br clear="all">


<a href="https://github.com/zelect0r/zamr/actions/workflows/update-modules.yml"><img src="assets/badges/update-modules.svg" width="375" height="20" alt="Update modules" align="left"></a>
<a href="https://github.com/zelect0r/zamr/actions/workflows/vt-scan.yml"><img src="assets/badges/vt-scan.svg" width="375" height="20" alt="VirusTotal viruschecker" align="right"></a>
<br clear="all">


<a href="https://github.com/zelect0r/zamr/issues?q=is%3Aissue+label%3Awatchdog"><img src="assets/badges/watchdog.svg" width="375" height="20" alt="Watchdog" align="left"></a>
<a href="https://github.com/zelect0r/zamr/"><img src="assets/badges/total-views.svg" width="375" height="20" alt="Total Views" align="right"></a>
<br clear="all">


<a href="https://github.com/zelect0r/zamr/"><img src="assets/badges/total-downloads.svg" width="375" height="20" alt="Total module downloads" align="left"></a>
<a href="https://zelect0r.github.io/zamr/#top-section"><img src="assets/badges/top-downloads.svg" width="375" height="20" alt="Top downloads" align="right"></a>
<br clear="all">


<a href="https://github.com/zelect0r/zamr/"><img src="assets/badges/modules.svg" width="375" height="20" alt="Modules" align="left"></a>
<a href="https://github.com/zelect0r/zamr/"><img src="assets/badges/modules-with-downloads.svg" width="375" height="20" alt="Modules with downloads" align="right"></a>
<br clear="all">


<a href="https://github.com/zelect0r/zamr/"><img src="assets/badges/vt-clean.svg" width="375" height="20" alt="VirusTotal clean" align="left"></a>
<a href="https://zelect0r.github.io/zamr/?sort=vt"><img src="assets/badges/vt-flagged.svg" width="375" height="20" alt="VirusTotal flagged" align="right"></a>
<br clear="all">


<sub>Views are counted cumulatively from 28 Dec 2026 onward (GitHub only provides the last 14 days).</sub>
<sub>Download counts aggregate the latest release of each published module (GitHub release assets).</sub>



<a href="https://zelect0r.github.io/zamr/"><img src="assets/badges/module-overview.svg?v=6" width="100%" alt="Module overview - open live index"></a>

Browse the full, current module list on the live page:
- **Search & filter** by module name, category, compatibility, keyword, author, or text — filters are reflected in the URL and shareable
- **Sortable columns** for module, updated, category, keywords, compatibility, WebUI, license, API, arch, downloads, and VirusTotal
- **Statistics tiles**: modules, modules with downloads, total downloads, VirusTotal clean/total, and views
- **Downloads leaderboard** of all modules ranked by GitHub release downloads, behind the “Top Downloads” button
- **VirusTotal results** for the latest release (`detections/total`) with scan date and a direct report link; `?sort=vt` shows flagged modules first
- **Changelog toggle** per module to expand the latest release notes
- **Stale indicator** for modules without an update in more than 180 days, linked to open watchdog issues
- **CSV / JSON export** of the filtered index
- **Light / dark theme** toggle with saved preference
- **Installable PWA** with offline caching
- **About section** and **RSS feed** available on the landing page
- **Download & project links** for every module
- **Mobile card layout** below 700 px viewport width

**Update schedule**
- **Modules/index:** upstream GitHub/GitLab releases are checked automatically several times per hour; new versions usually appear within a few minutes after the index updates
- **VirusTotal:** latest release URLs are scanned automatically once daily (`03:45 UTC`) and can also be triggered manually; results appear on the live page after `json/vt.json` is updated

## Statistics

| Metric | Value |
| --- | --- |
| Modules published | 70 |
| Modules with tracked downloads | 67 |
| Total downloads (latest releases) | ~3.15M |
| Total views (cumulative since 28 Dec 2026) | 88 |
| VirusTotal clean / flagged | 69 / 1 |

Download counts reflect GitHub-hosted modules only; GitLab-hosted modules (AlwaysStrong variants) do not expose public download counters. Live values are always in the badges above; this table is refreshed manually along with releases.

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

Additionally, a **weekly digest** is generated under `docs/weekly/<YYYY-WW>.md` (Mondays 08:00 UTC) and an **RSS feed** at `feed.xml` (Mondays 08:10 UTC). The landing page now also verifies the index signature ("signature verified") and offers a Downloads column plus statistics tiles.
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
[![Top contributors](https://img.shields.io/badge/Top%20contributors-View-4db80f?style=for-the-badge&logo=github&labelColor=444D56)](https://github.com/zelect0r/zamr/graphs/contributors)

[![Stars](https://img.shields.io/github/stars/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f)](https://github.com/zelect0r/zamr)
[![Forks](https://img.shields.io/github/forks/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f)](https://github.com/zelect0r/zamr)
[![Watchers](https://img.shields.io/github/watchers/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f)](https://github.com/zelect0r/zamr)
[![Last commit](https://img.shields.io/github/last-commit/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f)](https://github.com/zelect0r/zamr/commits)


- [Module index (JSON)](json/modules.json)
- [VirusTotal results (JSON)](json/vt.json)
- [Changelog](CHANGELOG.md)
- [RSS feed](feed.xml)
- [Weekly digests](docs/weekly/)
- [Contributors](https://github.com/zelect0r/zamr/graphs/contributors)
- [Open issues](https://github.com/zelect0r/zamr/issues)
- [Source code](https://github.com/zelect0r/zamr)
- [Support on Ko-fi](https://ko-fi.com/zelect0r)
