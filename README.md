# zamr - zelect0r's Android Modules Repository

![](https://raw.githubusercontent.com/zelect0r/zamr/main/assets/zelect0r-banner.png)

A curated collection of root modules for **Magisk**, **KernelSU**, **APatch**, and **MMRL** — kept up to date automatically, verified with VirusTotal, and browsable on a live page.

<p align="center"><a href="https://zelect0r.github.io/zamr/"><img src="https://raw.githubusercontent.com/zelect0r/zamr/main/assets/landing-preview-dark.png?v=52f6851b" width="100%" alt="Landing page preview (dark mode)"></a></p>


---

## Status

<p align="center">
<a href="https://github.com/zelect0r/zamr/actions/workflows/check-updates.yml"><img src="assets/badges/white/check-updates.svg" width="400" height="30" alt="Check upstream releases"></a>
</p>

<p align="center">
<a href="https://github.com/zelect0r/zamr/actions/workflows/download-stats.yml"><img src="assets/badges/white/download-stats.svg" width="400" height="30" alt="Download stats"></a>
</p>

<p align="center">
<a href="https://github.com/zelect0r/zamr/actions/workflows/update-modules.yml"><img src="assets/badges/white/update-modules.svg" width="400" height="30" alt="Update modules"></a>
</p>

<p align="center">
<a href="https://github.com/zelect0r/zamr/actions/workflows/vt-scan.yml"><img src="assets/badges/white/virustotal-scan.svg" width="400" height="30" alt="VirusTotal viruschecker"></a>
</p>

<p align="center">
<a href="https://github.com/zelect0r/zamr/issues?q=is%3Aissue+label%3Awatchdog"><img src="assets/badges/white/watchdog.svg" width="400" height="30" alt="Watchdog"></a>
</p>

<p align="center">
<a href="https://github.com/zelect0r/zamr/tree/main/modules"><img src="assets/badges/white/modules.svg" width="400" height="30" alt="Modules"></a>
</p>

<p align="center">
<a href="https://zelect0r.github.io/zamr/?sort=downloads&amp;dir=-1"><img src="assets/badges/white/modules-with-downloads.svg" width="400" height="30" alt="Modules with downloads"></a>
</p>

<p align="center">
<a href="https://zelect0r.github.io/zamr/?sort=vt"><img src="assets/badges/white/virustotal-clean.svg" width="400" height="30" alt="VirusTotal clean"></a>
</p>

<p align="center">
<a href="https://zelect0r.github.io/zamr/?sort=vt"><img src="assets/badges/white/virustotal-flagged.svg" width="400" height="30" alt="VirusTotal flagged"></a>
</p>

<p align="center">
<a href="https://zelect0r.github.io/zamr/#top-section"><img src="assets/badges/white/total-downloads.svg" width="400" height="30" alt="Total module downloads"></a>
</p>

<p align="center">
<a href="https://zelect0r.github.io/zamr/#top-section"><img src="assets/badges/white/top-downloads.svg" width="400" height="30" alt="Top downloads"></a>
</p>

<p align="center">
<a href="https://zelect0r.github.io/zamr/"><img src="assets/badges/white/module-overview.svg" width="400" height="30" alt="Module Overview - Open Live Index"></a>
</p>

<p align="center">
<a href="https://zelect0r.github.io/zamr/#top-section"><img src="assets/badges/white/total-views.svg" width="400" height="30" alt="Total Views"></a>
</p>

<sub>Views are counted cumulatively from 28 Dec 2026 onward (GitHub only provides the last 14 days).</sub>
<sub>Download counts aggregate the latest release of each published module (GitHub release assets).</sub>

---

## Quick start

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

## Features

- **Live module index** — search, filter, and sort all 93 modules on the [live page](https://zelect0r.github.io/zamr/); filters are reflected in the URL and shareable
- **VirusTotal checks** — every latest release is scanned daily; results (`detections/total`) with scan date appear right on the page, `?sort=vt` shows flagged modules first
- **Downloads leaderboard** — all modules ranked by GitHub release downloads, plus a stats overview (modules, modules with downloads, downloads, VirusTotal, views)
- **Safety indicators** — health dot per module (up to date / stale / flagged) and a stale badge linked to open watchdog issues
- **PWA** — installable, works offline, light/dark theme, mobile card layout
- **Extras** — module comparison (up to 3), "Latest updates" chips, average update-age tile, changelog toggles, copy buttons, CSV/JSON export, keyboard shortcuts, deep links, RSS feed, weekly digest

**Update schedule**
- **Modules/index:** upstream GitHub/GitLab releases are checked automatically several times per hour; new versions usually appear within a few minutes after the index updates
- **VirusTotal:** latest release URLs are scanned automatically once daily (`03:45 UTC`) and can also be triggered manually; results appear on the live page after `json/vt.json` is updated

## Statistics

| Metric | Value |
| --- | --- |
| Modules published | 93 |
| Modules with tracked downloads | 90 |
| Total downloads (latest releases) | 3,253,203 |
| Total views (cumulative since 28 Dec 2026) | 103 |
| VirusTotal clean / flagged | 92 / 1 |

Download counts reflect GitHub-hosted modules only; GitLab-hosted modules (AlwaysStrong variants) do not expose public download counters. Live values are always in the badges above; this table is refreshed manually along with releases.

---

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

<p align="left">
<a href="https://ko-fi.com/zelect0r"><img src="assets/badges/white/kofi-badge.svg" width="400" height="30" alt="Support zelect0r/zamr on Ko-fi"></a>
</p>

Your support helps me continue developing and maintaining zamr. Thank you! ❤️

## Requirements

- Android 8 or newer (depending on the module)
- A compatible root manager: Magisk, KernelSU, or APatch
- Check each module's supported architecture and Android API level before installing

## Safety

Root modules modify system behavior. Create a full backup before installation and read the upstream project's notes. Use at your own risk.

## License

Licenses may differ between modules and are listed in their `track.json` and module metadata. Repository metadata is Apache-2.0 unless stated otherwise.

## Roadmap / Status

**Done**
- [x] Live landing page (search/filter/sort, module comparison, "Latest updates", stats, leaderboard, changelog, CSV/JSON export, light/dark, PWA, deep links)
- [x] Average update-age statistic tile
- [x] Automatic index updates, VirusTotal scans, download & view statistics, RSS feed, weekly digest
- [x] Idempotent self-healing workflow (repairs corrupt index, track objects, versionCodes, badges, signature)
- [x] Badges for status, statistics and repository links; signed index verification
- [x] CI quality checks (JS, Python, ShellCheck, licenses, links), Dependabot auto-merge, branch protection
- [x] Documentation (CHANGELOG, CONTRIBUTING, issue/PR templates)

**Planned / Ideas**
- [ ] New-release notifications as GitHub releases
- [ ] VirusTotal history archive across scans
- [ ] Issue forms with dropdowns (category, compatibility)

## Links

<p align="center">
<a href="https://github.com/zelect0r/zamr/graphs/contributors"><img src="https://img.shields.io/badge/Top%20contributors-View-4db80f?style=for-the-badge&logo=github&labelColor=444D56" alt="Top contributors"></a>
<a href="https://github.com/zelect0r/zamr"><img src="https://img.shields.io/github/stars/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f" alt="Stars"></a>
<a href="https://github.com/zelect0r/zamr/forks"><img src="https://img.shields.io/github/forks/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f" alt="Forks"></a>
<a href="https://github.com/zelect0r/zamr"><img src="https://img.shields.io/github/watchers/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f" alt="Watchers"></a>
<a href="https://github.com/zelect0r/zamr/commits"><img src="https://img.shields.io/github/last-commit/zelect0r/zamr?style=for-the-badge&logo=github&labelColor=444D56&color=4db80f" alt="Last commit"></a>
</p>

<p align="center">
<a href="json/modules.json"><img src="assets/badges/white/module-index.svg" width="400" height="30" alt="Module index"></a>
</p>
<p align="center">
<a href="json/vt.json"><img src="assets/badges/white/virustotal-results.svg" width="400" height="30" alt="VirusTotal results"></a>
</p>
<p align="center">
<a href="CHANGELOG.md"><img src="assets/badges/white/changelog.svg" width="400" height="30" alt="Changelog"></a>
</p>
<p align="center">
<a href="feed.xml"><img src="assets/badges/white/rss-feed.svg" width="400" height="30" alt="RSS feed"></a>
</p>
<p align="center">
<a href="docs/weekly/"><img src="assets/badges/white/weekly-digests.svg" width="400" height="30" alt="Weekly digests"></a>
</p>
<p align="center">
<a href="https://github.com/zelect0r/zamr/graphs/contributors"><img src="assets/badges/white/contributors.svg" width="400" height="30" alt="Contributors"></a>
</p>
<p align="center">
<a href="https://github.com/zelect0r/zamr/issues"><img src="assets/badges/white/open-issues.svg" width="400" height="30" alt="Open issues"></a>
</p>
<p align="center">
<a href="https://github.com/zelect0r/zamr/tree/main"><img src="assets/badges/white/source-code.svg" width="400" height="30" alt="Source code"></a>
</p>
<p align="center">
<a href="https://ko-fi.com/zelect0r"><img src="assets/badges/white/kofi-badge.svg" width="400" height="30" alt="Support zelect0r/zamr on Ko-fi"></a>
</p>
