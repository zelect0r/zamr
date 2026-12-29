# AlwaysStrong changelog

## v1.0.7

**New**
- **A Troubleshoot tab in the WebUI.** It checks on the spot whether there is a Zygisk to load the fingerprint, whether the fingerprint is there and still fresh, whether a keybox is in place and whether Play Integrity API Checker came from the Play Store, and explains what each Play Integrity result means and what to do about it: all red (keybox revoked), only BASIC (fingerprint), only DEVICE (reinstall the checker from the Play Store), no STRONG (keybox banned), and when there is nothing to do but wait for a new keybox. When nothing helps, it walks through a clean start with only Zygisk Next (or any Zygisk fork) and AlwaysStrong. An animated guide shows how to check from the Play Store itself, without a checker app.
- **Custom keybox asks where the keybox comes from:** Local (a file on the phone) or Evoker keys (the site). The separate Evoker keys row is gone.
- **Recommended fingerprints** (bluejay, cubs, tangorpro) are starred and listed first under Beta fingerprints, and the Pixel 11 series is shown by name.
- **Action says when Zygisk is missing.** Without it every step succeeds and nothing passes. The first lines now say so and to install Zygisk Next or any Zygisk fork, and the installer uses the same check, so it also catches Magisk with Zygisk switched off.
- **Green keyboxes are preferred.** Google signs the boot state of the provisioning phone into an RKP keybox, and Duck Detector answers anything but `green` with "Policy-backed attestation evidence needs review", whatever the keystore engine. When the server's keybox is `orange` and the site lists a green one that is just as STRONG, not revoked and valid for at least another day, that one is used. Play Integrity is not affected either way. `prefer_green=0` in the config file turns it off.
- **Clean ROM traces (Advanced > ROM, on by default).** `Build.DISPLAY` shows the plain build id instead of the ROM's name (`lineage_...-userdebug`), and ROM spoof props are emptied rather than deleted, because a deleted prop leaves a hole detectors look for. It reduces the traces, it does not hide the ROM: its apps, services and system files are still visible. The ROM version, the updater and the fast-charge switch are left alone.
- **The ROM spoof block leaves fewer traces.** It used to set every known toggle (`persist.sys.pixelprops.*`, `persist.sys.spoof.gms`, ...) on every custom ROM, and Duck Detector flags those names whatever their value. It now sets only the ones the ROM's framework reads and removes the rest. Infinity-X keeps the full list, since its spoof is on when they are missing.
- **RKP keyboxes show how long they have left** ("Expires in 5 days") on the keybox card and in Evoker keys.
- **The hourly check writes nothing when nothing changed**: same fingerprint and same keybox leave every file alone, and when the server cannot be reached the current fingerprint stays instead of being replaced by another one.
- **A fingerprint or keybox imported while a refresh is downloading is no longer overwritten** by that refresh.
- **Action works offline**: when the server cannot be reached it sets the last fingerprint it downloaded, which is now saved on the phone and survives updates and imports, or a newer one shipped in the zip.
- **The page shows which versions are inside**: the keystore engine and PlayIntegrityFork / Fix, at the bottom of the first tab, in the installer and in the logs.
- **Action and the module list speak your language.** All 15 languages of the WebUI: the phone's, or the one picked in the WebUI, and changing it there changes all three at once. In Hindi the Action screen stays English on Magisk, whose terminal cannot draw Devanagari.
- **Action names the keybox in use** (evokerrkey75, or the name of your custom file) instead of only saying "keybox ok".
- **Action ends on a short hint,** picked at random on every tap: the checker fix above, a word on Shamiko being outdated, and where to find settings such as Custom keybox, Target apps and Status notification.
- **Works together with the Manufacturer Matcher module.** An RKP keybox is provisioned for one OEM, and key-attestation checks (Duck Detector) flag, say, a OnePlus keybox on a Xiaomi phone. [Manufacturer Matcher](https://gitlab.com/Evokerr/ManufacturerMatcher) makes the two agree. It stays a separate, optional module, because changing the manufacturer upsets some phones: AlwaysStrong itself never touches it. When it is installed, its switch, override and detector restart are in Advanced too, both pages always show the same settings, a new keybox reaches it at once, and Action says what it reports. The bundled TEESimulator-RS also puts the keybox's OEM into the attestation itself when an app requests device-ID attestation.
- **"Only Play Integrity apps" targeting (Advanced > Targeting, opt-in).** When on, apps that do not use the Play Integrity API are dropped from the auto-target list (root managers, root/dev tools, and Google apps that don't check PI), so the keystore engine isn't forging attestations for apps that never ask for one. The Google stack, detectors, OEM wallet apps and anything you add by hand are always kept. The list is bundled and editable (`exclude_nonpi.txt`), seeded from TrickyStore-Addon's community list. Mirrors its "deselect unnecessary apps" feature.
- **A fingerprint dropped in by hand is picked up on its own.** Saving a `pif.prop` into `/data/adb/tricky_store/` is now treated exactly like Advanced > Import: it is adopted the moment the file lands, the automatic refresh is switched off so nothing fetches over it, and the module's own writes to that same file are never mistaken for yours.
- **Two more keystore engines, nightly only: CustomMyKeymint (`-CMK`) and OhMyKeymint (`-OMK`).** `./build.sh --engine cmk` builds against ITxiao6666/CustomMyKeymint, a third-party fork of qwq233/OhMyKeymint; `./build.sh --engine omk` builds against OhMyKeymint itself. Both are software KeyMint implementations that keep their config under `/data/misc/keystore/omk/`, and AlwaysStrong bridges either one the way it bridges TEESimulator: the managed keybox is mirrored into its keybox path, the attested identity and security patch follow the active fingerprint (never the current month), its target list is regenerated from `target.txt`, and verified boot is reported as locked with a device-stable key so an unlocked bootloader cannot pin an all-zero root of trust. The generated `[crypto]` secrets are never touched. Because the fork kept every path, the two engines share one config directory and only one of them can be installed at a time, but swapping builds is supported: each repairs the config keys the other engine's parser would reject, and both derive the same verified-boot key so existing keys stay readable. Like `-TSOSS` and `-TEESIM` they stay out of releases; take one from a nightly or build it yourself. Both need a 64-bit device: `-CMK` Android 12 or newer, `-OMK` Android 13 or newer.
- **Wider detector coverage.** The target list now includes more environment/attestation test apps (matching TrickyStoreOSS's list): nativecheck, hunter, mahoshojo, a second keyattestation and duckdetector, nativetest, luna and riskdetector.
- **A custom keybox that is one of the Evoker keys gets that key's status.** The keybox is recognised by its certificate serial numbers, so `xxx.xml` that is really evokerrkey85 says "Matches evokerrkey85" in amber below its name, and the status card, the module list, the notification and Action follow that key's grade instead of the one the server hands out. Only the public key list is downloaded. A key the site has not graded yet shows dimmed checks.
- **Evoker keys can be sorted** by expiry (longest first) or by name.
- **Evoker keys shows the brand emblem** of each RKP keybox (19 brands, from OnePlus, Xiaomi and Samsung to nubia and Nothing) and a chip for hardware ones. They are part of the page, nothing is downloaded.
- **Hide the KsuWebUI root message** (Advanced, on by default with Magisk, the only root manager that shows it): stops the "granted Superuser rights" message Magisk shows on every open, for that app only.

**Fixes**
- **An update no longer brings back an old fingerprint.** It kept the one saved on the phone even when the zip shipped a newer one, and where the server could not be reached an expired one stayed: three green checks became one. The newest of the two is now used, by the update, the hourly check and Action alike. A fingerprint you picked yourself is left alone.
- **The right security patch without GitHub.** Where only Google's own build list can be reached, the new fingerprint was given the previous month's patch.
- **CMK/OMK/TEE-Simulator-RS: the attested security patch no longer trips a Build.VERSION cross-check.** These engines write ro.build.version.security_patch to the attested date themselves (CMK/OMK as keymint starts, RS as its PatchLevelManager derives it), but only once their daemon is up, after zygote has cached android.os.Build. The live prop then showed the fingerprint date while Build.VERSION.SECURITY_PATCH kept the ROM's, which key-attestation checkers (Duck Detector) flag as a security-patch coherence mismatch. sync_patch.sh now seeds that prop in post-fs-data, before zygote, on those engines, so the Java constant matches the live value. No extra exposure: the engine rewrites the prop device-wide regardless. Other engines still leave the prop alone unless Spoof security patch is on.
- **A standalone OhMyKeymint or CustomMyKeymint module is disabled as a conflict.** Both ship under the id `oh_my_keymint`, and with the `omk_control` WebUI add-on they hijack keystore2 and keep state under `/data/adb/omk` and `/data/misc/keystore/omk`; running one next to AlwaysStrong double-hooks the engine. The install-time cleanup and the every-boot conflict scan now disable them. On the bundled `-CMK`/`-OMK` builds, which live in those same paths, `oh_my_keymint`'s own uninstall script (it `rm -rf`s both directories) is deliberately not run, so disabling the standalone never wipes the engine's own config, keybox and keys.
- **CMK and OMK builds no longer stop attesting after a restart.** On its first run the engine picks its own verified-boot key and encrypts its boot key with it. AlwaysStrong then pinned a different one, so the engine could not read its own key and exited at every start. The key the engine already uses is now kept, and a phone already stuck in that loop recovers on the next boot without losing any keys.
- **Evoker keys installs the row you tapped.** The site lists some different keys under the same file name, and the pick went by name.
- **Fingerprint fetch fallback on phones running it in Android's own shell**: the device name was split wrong there, so the query for a random Pixel never matched.
- **Status notification is translated** in every language.
- **Evoker keys keeps opening as the list grows.** The list was handed to the phone's shell as one argument, which Android caps at 128 KB, and it had reached 104 KB. Past that the page would have said it could not reach evoker.qzz.io with a working connection. It now goes through a file.
- **A spoof variable no longer turns the automatic fingerprint off.** Flipping one switch under Advanced > Spoof variables rewrote every prop file the engine reads, including the drop-in path the module watches for a hand-placed fingerprint. That looked like the user had just installed their own pif, so the module quietly switched to "custom fingerprint" and stopped refreshing. Every write the module makes itself is now marked as its own.
- **Settings no longer go missing when two of them are written at once.** Each setting was saved by rewriting the whole settings file, so two writes landing together kept only one of them: on a test device twelve simultaneous writes left one. Toggles could silently revert, and a deleted internal marker could come back and make the module ignore a fingerprint the user dropped in by hand. Writes are now serialised.
- **The fingerprint is no longer reinstalled every hour.** The hourly check compares the server's fingerprint against the one in use, across all seven identity fields, and does nothing at all when they match: no reinstall, no patch rewrite, no Play Store restart. A tap on Action still forces a real check, and the screen now says when the fingerprint was already current. The spoof flags are still repaired whenever they actually drift.
- **The shipped default fingerprint and the drop-in watcher were missing from the install.** Both files shipped in the zip but were never copied into the module, so a fresh install started with no fingerprint at all and a pif.prop placed by hand was never picked up.
- **The WebUI footer names the right keystore** on `-CMK` and `-OMK` builds instead of TEE-Simulator-RS.
- **The keybox card no longer claims "Hardware" for an RKP keybox** on a device whose CPU has no bundled parser. "Could not read the keybox" and "this keybox is not RKP" are now told apart.
- **Your own exported fingerprint can be imported again.** A finished pif that carries only the populated system properties, which is what the module itself writes, was rejected as "not a pif file"; it is now accepted and its build fields are filled in.
- **The WebUI shows the fingerprint you are actually spoofing.** The spoofed-device line in the header is now taken only from the live state, never from the root manager's cached WebUI data, so a model picked by an earlier install can no longer linger (e.g. "Pixel 11 Pro" while the device is on Pixel 6a).
- **The keybox status card shows the server's real answer, not a stale STRONG.** The WebUI card read only the module.prop prefix and defaulted to three green checks, so right after an install/update, or with the indicator off, it could show STRONG while the server reported lower. It now stores every answer and refreshes on open.
- **The status reply can only be the status dots.** A crafted or malformed status body can no longer add lines to module.prop.
- **"Block ROM spoof" is fully reversible.** Uninstalling, or turning the toggle off, now restores the ROM's own spoof props and ProjectInfinity-X Settings.Secure config (the restore even finishes after boot when it runs too early); one shared list drives the block, its keep-list and the revert.
- **"Reset to defaults" keeps your custom keybox** instead of fetching the mirror's over it.
- **The Widevine L1 row works** (its helper is now installed), and a `-TEESIM` build no longer aborts a fresh install when its keystore ships no seed keybox.
- **A cut-off keybox download is discarded** instead of replacing a working keybox.
- **A just-imported per-app keybox is not deleted** by a target rebuild landing before you assign it.
- **The imported-fingerprint flags and the teesim/keymint identity read the active pif first**, and going back to automatic clears the saved import.
- **asfetch never retries https over http** (no silent downgrade of a verified download) and fails a transfer that stops short instead of saving half a file; the WebUI app install uses only a certificate-verified download.
- **The weekly auto-release bumps four-part versions** and names the keystore the build actually ships.
- **aswatcher's conflict count matches the installer's list** (adds the TEESimulator id and the keystore add-ons).
- **Switching Custom keybox off brings the automatic keybox back at once**, also with the automatic check off, and your own file is put aside and returns when you switch it on again. That includes a file copied in by hand. The trash can on the row removes only the keybox in use, and an uninstall leaves a file that was put aside in `/data/adb/tricky_store/custom_keybox.xml`.
- **The keybox card only speaks for the keybox in use.** It could keep the previous key's name, checks or expiry. A custom keybox the site does not list shows its file name and no verdict, because nobody has given one.
- **Picking a custom keybox while a refresh is running keeps your pick.** The refresh could put the automatic key back over it.
- **An imported fingerprint stays** when a download that began before it fails later: the offline fallback in Action, at the hourly check and after an update used to replace it.
- **Values in a fingerprint file are never run as commands.** PlayIntegrityFork's `migrate.sh` evaluates them in a root shell, so a crafted pif.prop could run code while being imported. Lines with `$`, backquotes or backslashes are now dropped before it sees them.
- **A pif.prop without a line break at the end imports in full**, and a finished one (only `ro.*` lines) or a JSON dropped into the folder is picked up too.
- **Lite: a standalone Play Integrity Fix or Fork keeps its own fingerprint.** Its inject-s file `/data/adb/pif.prop` is no longer overwritten or deleted, its refreshes are no longer mistaken for a file you placed, and newer PlayIntegrityFork builds are recognised by their new id.
- **Inject: a spoof variable takes effect right away** instead of at the next refresh.
- **"Block ROM spoof" off now really leaves the ROM's spoof on**: the bundled PlayIntegrityFork script switched it off again at every boot.
- **"Only Play Integrity apps" applies as soon as it is switched**, Target apps shows the apps it leaves out as unticked, and ticking one adds it.
- **Background workers start on every boot.** With Magisk's own shell a missing process id counted as "still running", so the CMK, OMK and TEESimulator keep-alive could stay off.
- **A CMK or OMK reinstall keeps the verified-boot key** the engine's stored keys were made with.
- **The verified-boot digest is set before apps start**, it was empty for about a minute after boot.
- **The WebUI no longer freezes** while a keybox is switched or the fingerprint list loads, waits for a slow download instead of giving up on it, and no longer shows a stray `__done__`.
- **Large system fonts:** the keybox brand and expiry wrap instead of being cut off.
- **Translations** for the Play Integrity app filter, the security patch dialog and the progress messages, in every language.
- **You are told when a recovery folder is moved.** A TWRP, OrangeFox or PBRP folder with something in it is moved off the internal storage, where apps can detect it. That used to happen silently. Now a notification says where it is, and so does "Where is my recovery backup?" in the Troubleshoot tab, a second one no longer ends up inside the first, and an uninstall puts it back. All of them are kept in `/data/adb/.moved_folders`, and neither text names the recovery, because detectors look for those names too.
- **asfetch** keeps the case of a redirect address, never follows a redirect from https to http, and reads damaged keybox certificates safely.

**Upstream**
- PlayIntegrityFix inject-s v4.10 on the `-inject` line, and the module keeps its own module.prop. Upstream now rewrites module.prop from its own name, version and description on every boot and every app launch, which on this module would have shown it as "Play Integrity Fix [INJECT]" in the root manager and wiped the integrity status prefix on each launch.
- TEESimulator (JingMatrix) canary-77 on the `-TEESIM` builds, CustomMyKeymint v1.4.6-299 on the new `-CMK` ones, and OhMyKeymint 1.3.0-7742865 on the new `-OMK` ones. The two version lines are not comparable: each project counts its own commits, so the fork's 1.4.6 is not ahead of upstream's 1.3.0 and the pins are tracked separately.
- PlayIntegrityFork v19 plus CI #686: upstream's own fix for the hung `nc` call in its fingerprint fetcher, scratch-file cleanup, and advanced settings written on every run. Upstream also renamed its module id, which this build now accounts for; before the fix its new "remove the other module" step was rewritten to point at AlwaysStrong itself, which would have marked the module for removal on every boot.
- A changed CI pin is now actually downloaded. The cache was keyed on the file name alone, so bumping the pin kept building the previous CI artifact while reporting it as cached.

## v1.0.6.1

**New**
- **Status notification (opt-in, Advanced > Automatic, default off).** When on, AlwaysStrong posts one notification with the current integrity level (STRONG / DEVICE / BASIC / CHANGE KEY) after each hourly check and on every Action. It updates the same notification in place instead of stacking new ones, and only re-posts when the level actually changes, so it never spams. Posting it from the shell user keeps it visible on every root manager.

**Fixes**
- **Install no longer fails on some KernelSU-Next setups.** On a device whose root manager could not create its temp dir (the install log shows "/dev/tmp: No such file or directory"), busybox "mkdir -p" aborted on the root path and the install died with "extract failed". Module subdirectories are now created without that pitfall, and the optional helper binaries (aswatcher, asfetch) warn instead of aborting when they cannot be extracted, so the attestation core still installs.
- **"Block ROM spoof" now also stops Infinity-X's Play Store spoof.** On ProjectInfinity-X's Android 16 scheme, the Play Store kept being spoofed after a reboot because the ROM's real master switch (spoof_pif_enabled) was never turned off. It is now set correctly, verified against the ROM source.
- **Duck Detector's "RSA-OAEP MGF1 failed" is fixed.** In v1.0.6 an RSA key generated in generate mode came back without the RSA_OAEP_MGF_DIGEST tag in its key characteristics, which a real KeyMint 3+ (Android 14+) always echoes, so Duck Detector reported "Generated key characteristics omit RSA_OAEP_MGF_DIGEST on KeyMint 3+". The bundled keystore now returns the tag, falls back to SHA-1 when an operation names no MGF digest, and rejects a wrong or unsupported one with the same error codes real hardware uses.
- **Keyboxes with a PKCS#8 private key work.** A keybox whose key block is "BEGIN PRIVATE KEY" used to be dropped, and every key generation failed with "No usable attestation key in keybox.xml".
- **No more KeyMint version mismatch on devices that declare KeyMint without a version.** Such a device (seen on a MediaTek KeyMint, Android 13) is KeyMint v1, but the attested version fell back to a guess from the Android version, which Duck Detector flagged as a KeyMint VINTF mismatch.
- **The simulated KeyMint fails the way real hardware does.** Correct KeyMint error codes, AES-GCM tag length and nonce checks, HMAC length checks, unsupported digests rejected instead of silently replaced, and generated keys written to storage safely.
- **A new keybox or fingerprint also lands on Android 17 builds where "am" fails.** Where the activity service call fails with "Failed transaction", Play Store and DroidGuard kept the old keybox and fingerprint; they are now always restarted through a second path as well.
- **Upgrading in place no longer fails with "extract failed".** The helper binaries are now replaced safely while the old ones are still running (the cause was "Text file busy").
- **The Action screen always shows output**, even when an early step hangs (it stayed black on some KernelSU-Next setups).
- **With Auto targeting off, the app list shows what is really targeted**, and ticking an app adds it to the target list.

**Changed**
- **Duck Detector is targeted in auto mode by default** (it was generate mode), and choosing auto for an app whose default is generate now sticks.

**Upstream**
- Keystore: patched TEESimulator-RS v6.1.0-319 (v1.0.6 shipped v6.1.0-313). The exact source diff is in `vendor/`.

## v1.0.6

**New**
- **Patched TEESimulator-RS keystore (v6.1.0-313).** The bundled attestation engine now carries the open community fixes for Android 17 / KeyMint v5 that upstream has not released yet: A17 Canary injection, correct osVersion / attestVersion / keymasterVersion, a per-instance VINTF scan, an RSA block-mode fix, a cached-response purge so a key survives an app "clear data", and Xiaomi / Redmi / Poco secure-boot alias normalization. Source and the exact PRs are credited under Upstream.
- **"Spoof security patch" is back as an opt-in (Advanced, default off).** When on, it rewrites the system patch date (Settings / getprop) to the attested value for the rare key-attestation checker that compares the two. Off, the default, keeps your device's real patch date, so custom-ROM users no longer see it frozen. Play Integrity is unaffected either way (it reads the patch through the fingerprint hook and the TEE attestation).

**Fixes**
- **The monthly security patch reaches every device again.** The fingerprint fetch pulled only from `raw.githubusercontent.com`, which is throttled or blocked on some carriers; with no Pixel 6 fallback on the flashstation API, the hourly refresh there failed silently and the phone stayed frozen on an older month's patch. Both the automatic refresh and the beta picker now fall back to a jsDelivr CDN mirror of the same repo, so a blocked GitHub host no longer strands a device on a stale patch.
- **A picked or imported fingerprint takes effect right away.** The Play Integrity recycle reaches Google's DroidGuard sandbox through `am kill` (which `killall` cannot signal), so a new fingerprint or keybox applies without force-closing Play Store by hand.
- **The WebUI tells the truth while applying.** Selecting a fingerprint shows a real "Applying → Applied" (and surfaces the actual error on failure) instead of flashing straight to "Applied" before anything landed.
- **The beta picker accepts an already-complete Canary fingerprint** instead of reporting "engine rejected the fingerprint".
- **Better ROM-spoof blocking for custom ROMs.** "Block ROM spoof" now also neutralizes ProjectInfinity-X on its newer schemes (the Android 16 / 17 Settings.Secure keys, not just the older PixelProps / pihooks props); every change is backed up and restored on uninstall.
- **LineageOS Updater works again.** "Hide ROM identity" no longer clears the `ro.lineage.*` build props the Updater reads, so OTA checks keep working; only the cosmetic ROM markers are hidden.

**Changed**
- **Faster fingerprint apply.** The STRONG spoof flags are enforced in a single native pass (`asfetch enforce-spoof`) rather than a `sed` + `grep` spawned per prop file, and the four settings writes are batched into one. Every step falls back to the pure-shell path on any device without a native prebuilt, so behaviour is identical everywhere.
- **Detector apps are targeted automatically.** Known integrity-detector apps (Duck Detector and others) are added to the target list in generate mode by default, like the Play stack.
- **The beta fingerprint picker no longer labels a print "STRONG".** Reaching STRONG depends on the device (only models that launched on Android 12 or earlier can), not on the fingerprint alone, so the badge was misleading.

**Upstream**
- Keystore: [TEESimulator-RS](https://github.com/Enginex0/TEESimulator-RS) v6.0.1-307 plus open PRs [#68](https://github.com/Enginex0/TEESimulator-RS/pull/68) and [#73](https://github.com/Enginex0/TEESimulator-RS/pull/73) (Android 17 / KeyMint v5), [#63](https://github.com/Enginex0/TEESimulator-RS/pull/63) (RSA block mode), [#77](https://github.com/Enginex0/TEESimulator-RS/pull/77) (cached-response purge) and [#47](https://github.com/Enginex0/TEESimulator-RS/pull/47) (Xiaomi secure-boot aliases). GPL-3.0 open source, thanks to its author and the PR contributors.
- PlayIntegrityFork v19.

**Builds**
- Three release zips: `AlwaysStrong-<ver>.zip` (default / Fork), `-inject.zip`, `-nopif.zip` (Lite), all on the patched TEESimulator-RS.
- Want a different keystore? The TrickyStoreOSS (`-TSOSS`) and TEESimulator-by-JingMatrix (`-TEESIM`) engines stay nightly-only, never in a release: grab a build from the [download table in docs/ADVANCED.md](https://gitlab.com/Evokerr/AlwaysStrong/-/blob/main/docs/ADVANCED.md#cmk-omk-and-the-other-keystore-engines) or build with `./build.sh --engine trickystoreoss` / `--engine teesim`.

## v1.0.5

**New**
- **New WebUI design.** The whole panel is redrawn, with an Advanced tab, a theme picker (System / Light / Dark) and a native file picker that sorts, filters to `.xml` and remembers the last folder.
- **Beta fingerprint picker.** Advanced lists Google's current Pixel beta/canary fingerprints; the ones that still pass STRONG (the Pixel 6 series) are badged and sorted to the top.
- **Import your own fingerprint.** Drop a `pif.json` / `pif.prop` to use it as the active fingerprint; the WebUI shows its device name with a button to revert to automatic.
- **"Get security patch" button.** Fills the System / Vendor / Boot patch fields from the active fingerprint's own date.
- **Widevine L1 restore (opt-in).** Advanced action to restore Widevine L1 on Qualcomm devices that lost it.
- **DenyList hides root from the Play stack (Magisk).** The Google Play processes are added to the DenyList at boot so a hider scrubs the module's mounts out of them (entries only, Enforce is never touched).
- **15 languages, fully translated.** Every screen is covered in all 15 languages, not just English and Turkish.

**Changed**
- **The attested security patch follows the fingerprint.** It is written verbatim to system / vendor / boot instead of the current month, with per-partition manual overrides.
- **Automatic and manual fingerprint are mutually exclusive.** Turning Fingerprint on drops a picked or imported one; picking or importing one turns it off.
- **Faster Action on a manual tap.** The cosmetic pauses between steps are trimmed; the bounded network work is unchanged.
- **One config directory.** Every setting lives in one `key=value` file under `alwaysstrong/`, written out in full on install, boot and reset; old marker files are imported and cleared.
- **Faster WebUI.** The first screen loads in one root call and paints its last state instantly, and old WebViews / odd DPIs render correctly (plain `rgba`, font boosting off, long labels wrap).

**Fixes**
- **TEESimulator reaches STRONG on an unlocked bootloader.** The adapter writes the `overrides.json` root of trust (Verified + locked, non-zero boot key, resolved VBMeta digest) on every config push.
- **The panel no longer freezes on a setting change.** Picking or importing a fingerprint, flipping a spoof flag or the patch toggle now runs its work in the background; the control updates at once.
- **An imported or beta fingerprint is the one attested.** The patch sync and Action read the engine's active fingerprint before the stale auto-fetch copy, and importing clears the old copy.
- **Action fetches a STRONG-capable fingerprint.** It pulls a Pixel 6-series Canary fingerprint (the identities that still hold STRONG) instead of the newest Pixel; fallbacks are Pixel 6a / 6.
- **Custom target apps survive a reboot.** The builder now reads the WebUI-added packages list, so a hand-added app sticks.
- **Stable vbmeta digest.** `ro.boot.vbmeta.digest` is resolved deterministically instead of ever falling back to a random value.
- **A shorter check interval takes effect at once.** Writing the interval tells the refresh loop to drop its current wait and restart.
- **Target list taps register.** A tap only has to stay within 12 px; the long-press (per-app keybox / mode) is unaffected, and no Copy / Share bar opens over the dialog.
- **Status indicator comes back at once.** Turning it on fetches and stamps the status right away instead of waiting for the next hourly run.
- **Reset to defaults.** One button puts every WebUI setting back to fresh-install state and re-runs Action, keeping your keybox.
- **Action works on newer Magisk Alpha.** It re-executes under the manager's busybox, so the ash-only line no longer kills it under `mksh`, and the Action rows line up again.
- **Honest keybox status.** Action asks the mirror every tap instead of trusting any keybox-looking file.
- **TEESimulator (JingMatrix) reloads on a keybox / target change** instead of waiting for the first hourly tick. Collect logs is richer and every probe is time-bounded so the button cannot hang.

**Upstream**
- PlayIntegrityFork CI #623 (post-v18, Canary-print fixes), PlayIntegrityFix inject-s v4.9 (from v4.7). TEESimulator-RS kept at v6.0.1-307 per the Telegram poll.

**Builds**
- Three release zips: `AlwaysStrong-<ver>.zip` (default / Fork), `-inject.zip`, `-nopif.zip` (Lite). The TrickyStoreOSS and TEESimulator (JingMatrix) engines stay nightly-only, see `docs/ADVANCED.md`.

## v1.0.4

**New**
- **Lite build** (`-nopif`): hardware attestation + auto keybox, no bundled fingerprint spoof — for setups where the bundled PlayIntegrityFork conflicts with Google Play Services. Drives your own PlayIntegrityFork / Fix if you have one.
- **WebUI Advanced tab**: import your own fingerprint (`pif.json` / `pif.prop`), toggle any spoof flag by name, add custom target packages, select all / unselect unnecessary.
- **Zero-touch first boot**: the first boot after install runs the Action by itself, so a fresh install lands `STRONG` without opening the module.
- Upstream releases now auto-publish (PlayIntegrityFork / PlayIntegrityFix / TEESimulator-RS bumps become a release on their own).

**Fixes**
- **Action no longer gets stuck on a black screen.** Every network step is bounded and falls back to the next downloader; limits are progress-based, so slow networks are never cut off. The native fetcher prefers IPv4 and retries over the other address family when a connection stalls.
- Custom ROMs: ROM version no longer shows "unknown", the LineageOS fast-charging toggle is back, and the security patch follows OTAs again (the aggressive hides are opt-in in the Advanced tab).
- Uninstalling a Lite build no longer removes your own PlayIntegrityFork / Fix.
- The system security-patch date follows the attested patch again (as in v1.0.3), so attestation checkers no longer report "OS patch differs". It never moves the date backwards, and a new **Advanced → Spoof security patch** toggle turns it off.

**Upstream**
- PlayIntegrityFork v18, TEESimulator-RS v6.0.1-307.

**Builds**
- Releases ship three zips: `AlwaysStrong-<ver>.zip` (default), `-inject.zip`, `-nopif.zip` (Lite). The TrickyStoreOSS / TEESimulator (JingMatrix) engines are nightly-only — see `docs/ADVANCED.md`.

## v1.0.3

- Added a second build, `-inject`, running on PlayIntegrityFix inject-s. A lot of you asked for it. Try it if the default doesn't reach STRONG on your device.
- Per-app keybox: assign a different keybox to specific apps from the WebUI, instead of one keybox for everything. Import your own keybox files, pick which app gets which, and the rest keep using the default — handy when one app needs a separate key.
- Collect logs button in the WebUI (also `sh action.sh logs`) that saves a diagnostic report to `/sdcard` for issue reports.
- Updated TEESimulator-RS to v6.0.1-307.
- Bug fixes.

## v1.0.2

New keybox mirror, a far more reliable fetcher, a custom-keybox file picker in the WebUI, strong-integrity fixes, and a faster, steadier Action.

**Strong integrity**
- **The fingerprint reaches PlayIntegrityFork.** PIF's zygisk reads `custom.pif.prop` from the module dir; every fetch path — native, autopif4, and the shipped fallback — now runs `migrate.sh` to produce that file and enforces the STRONG spoof settings (`spoofProvider=0`, `spoofVendingFinger=1`), so STRONG holds with a valid keybox (3 green).
- **Strong survives the hourly refresh.** The hourly fingerprint refresh regenerated `custom.pif.prop` but skipped re-applying the STRONG spoof settings, so ~1 h after boot the fingerprint silently reverted to a weak config (`spoofProvider=1`, `spoofVendingFinger=0`) and STRONG dropped even though the WebUI still showed 3 green. The native fetch now enforces the STRONG settings itself, and the hourly loop re-enforces them, so every refresh stays strong.
- **Faster fingerprint.** The fast native crawl (~10s) is primary; autopif4 — whose crawl stalls up to ~1 min on some devices — is the fallback.

**ROM spoof**
- The disable list now matches PlayIntegrityFork's current engines (adds `persist.sys.pp.*`, plus AOSPA / PixelOS / Afterlife detection). Uninstalling AlwaysStrong now restores the ROM's own spoof engines — the persist props it set are cleared on uninstall (only if still unchanged), so removing the module frees PixelProps / pihooks / entryhooks again.

**Keybox & status**
- Moved to the new mirror: keybox from `http://evoker.qzz.io/key`, status from `/status`.
- The WebUI status now shows which keybox is in use (e.g. `evokerrkey27`) alongside the health.

**Custom keybox (WebUI)**
- New "Custom keybox" toggle — use your own keybox instead of the auto one.
- Built-in file manager to pick a keybox from storage: breadcrumb path, folder navigation, file size + date, and sort (name / newest / oldest).
- While custom keybox is on, the module stops auto-fetching (Action shows "custom keybox — skip fetch").

**Fingerprint**
- The fingerprint is now fetched by a native crawl of the same Google servers PlayIntegrityFork uses — fast and reliable on devices where autopif4's busybox-wget crawl used to hang. autopif4 is kept as a bounded fallback, and shipped static fingerprints guarantee one always lands.
- The Action never shows a bare "offline": a failed primary is shown once as "trying with fallback", and it drops through quickly (bounded timeouts).

**Fetcher (asfetch)**
- Rewritten to connect IPv4-first — fixes "keybox missing" and stuck downloads on networks that advertise IPv6 in DNS but have no working IPv6 route.
- Handles http + https, redirects, chunked responses, and custom request headers.
- Every download (keybox, status, fingerprint crawl, WebUI) falls back across asfetch → busybox wget → curl → wget, so it works on every device.

**Misc**
- Removed the "recheck in ~1 min" line from the Action output.

## v1.0.1

Hotfix, same upstream as v1.0.0.

- Added a native fetcher (Rust/rustls) so the keybox downloads on every device — busybox's TLS was stalling on the mirror.
- Action button no longer hangs, and it stops force-enabling Magisk's Enforce DenyList.
- Smaller banner / lighter zip.

## v1.0.0

Initial release.

- Bundles TEESimulator-RS v6.0.1-282 (Rust TEE simulator, hardware attestation injection)
- Bundles PlayIntegrityFork v17 (zygisk Build/property spoofing for GMS DroidGuard)
- Installer removes conflicting standalone modules (TrickyStore, PIF, USNF, MHPC, etc.)
- Bootloader / verified-boot prop spoofing in `post-fs-data.sh`
- Late OEM-specific prop spoofing in `service.sh` (Samsung, Realme, OnePlus, Xiaomi, Oppo)
- Action button refreshes fingerprint via `autopif4` and restarts PI processes via `killpi`
- Optional keybox auto-fetch (`keybox_fetch.sh`) — set `KEYBOX_URL` to any raw HTTPS URL
- Daemon classpath renamed to `tee_classes.dex` so PIF zygisk's `classes.dex` lookup doesn't collide
- `build.sh` / `build.ps1` download pinned upstream release ZIPs and repackage — rebuild on any upstream release by bumping the version variables
