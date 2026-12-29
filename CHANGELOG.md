# Changelog

All notable changes to this repository are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Auto-merge for Dependabot pull requests (GitHub Actions bumps).
- ShellCheck workflow that statically checks every `run:` block in the workflows.
- Python smoke test that runs the generators (RSS, badges, weekly digest) in CI.
- Changelog file for this repository.
- Daily history archives for views and downloads with sparkline charts on the landing page.
- "New since your last visit" filter on the landing page.
- Changelog content included in the landing page search.
- Offline fallback page (`offline.html`) served by the service worker.
- CI watchdog workflow that files an issue when a workflow run fails.
- Issue auto-labeler workflow.
- Repo badges (stars, forks, watchers, last commit) in the README links section.

## [2026-12-29]

### Added

- Modern glassmorphism redesign of the landing page (Inter font, aurora background, glass panels, fixed responsive table layout).
- Tag `table-layout: fixed` with stable percentage column widths so all 12 columns stay visible.
- Unified 46px toolbar controls (search, selects, buttons).
- Copy button for every module download link (clipboard API with fallback).
- Sticky module name column while scrolling horizontally.
- Light theme now defaults to the system color scheme (`prefers-color-scheme`).
- Leaderboard category filter, author links, and formatted changelog rendering.
- `CHANGELOG.md` and README statistics section.
- Branch protection on `main` (no force pushes, no deletions), Dependabot config, pinned Action SHAs.
- `robots.txt`, `sitemap.xml`, JSON-LD site metadata, and generated OpenGraph image.
- Structured `python-check` workflow (compile + smoke-run generators).

### Fixed

- Downloads column overlap by adding `nowrap` and column min-widths.
- Stale/verified data display and leaderboard rendering.

## [2026-12-28]

### Added

- Live landing page: search/filter (URL-shareable), sortable columns, statistics tiles, downloads leaderboard, changelog toggles, stale badges, mobile card layout, light/dark theme, PWA support.
- VirusTotal integration: daily scans, per-release results with verified date, `?sort=vt` support.
- Badges (SVG) for workflow status, views, downloads, watchdog issues, and module statistics.
- Weekly digest (`docs/weekly/`), RSS feed (`feed.xml`), issue/PR templates, `CONTRIBUTING.md`.
- Signed index verification on the landing page.
- Rate-limit retry/backoff for API-facing scripts.
- Site engagement metrics: 14-day view counts (cumulative counter) and release download counts.
