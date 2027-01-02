#!/usr/bin/env python3
"""Run `mmrl-util sync` with a safeguard for inline markdown changelogs.

mmrl-util==2.15.24 assumes `update.json` `versions[].changelog` is always a
URL/filename and implements `VersionItem.changelog_filename` as
`self.changelog.split("/")[-1]`. When a track stores inline markdown release
notes and an old version is evicted (`len(versions) > max_num`), calling
`path.exists()` on that multiline/long string crashes with
`OSError: [Errno 36] File name too long`.

This wrapper keeps mmrl-util's behavior unchanged for real filenames/URLs and
returns `""` for inline markdown or oversized tails (resolving to the module
directory, which `is_file()` safely skips).
"""
import sys


def _safe_changelog_filename(self) -> str:
    val = str(self.get("changelog") or "")
    tail = val.split("/")[-1]
    if not tail or "\n" in val or "\r" in val or len(tail.encode("utf-8")) > 200:
        return ""
    return tail


def main() -> int:
    from sync.model.UpdateJson import VersionItem

    VersionItem.changelog_filename = property(_safe_changelog_filename)
    from sync.__main__ import main as mmrl_main

    sys.argv = ["mmrl-util", *sys.argv[1:]]
    mmrl_main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
