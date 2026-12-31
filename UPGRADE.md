# Upgrade v2.0.0-rc7 → v2.0.0-rc9 (in-place Git overlay)

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).

For RC9 use a clean extraction, not an overlay. Preserve the existing repository and profiles separately. Follow PUBLIC_RELEASE.md before any public push.


RC8 retains RC7 engine and RC6 pit geometry but archives physics revision 2 bests under `physics_records["revision-2"]`. Difficulty profile migrates from four indices to ten without changing the selected percentage. Old replays retain their historical circuit design. Back up the user profile before upgrade/downgrade; never overwrite a dirty checkout without backup.

```bash
git status
[ ! -f ~/.wire_gp_profile.json ] || cp -p ~/.wire_gp_profile.json ~/.wire_gp_profile.pre-v2.0.0-rc8.json
unzip -t ~/Downloads/wire_gp_v2.0.0-rc8_full.zip
unzip -o ~/Downloads/wire_gp_v2.0.0-rc8_full.zip -d ..
source .venv/bin/activate
python -m unittest discover -s tests -v
python tools/validate_ai.py --output /tmp/rc8-ai.json
python tools/validate_pitlane.py --output /tmp/rc8-pit.json
python tools/validate_powertrain.py --output /tmp/rc8-powertrain.json
python wire_gp.py
```

After successful local playtest:

```bash
git add -A
git diff --cached --stat
git commit -m "Release v2.0.0-rc8 - Competitive AI and Circuit Design [skip ci]"
git tag -a v2.0.0-rc8 -m "WIRE GP v2.0.0-rc8"
git push origin HEAD
git push origin v2.0.0-rc8
```

Do not enable or run GitHub Actions. Existing repo settings are untouched; packaged workflows remain manual-dispatch only. No new required dependencies or native binaries in this ZIP. The following upgrade notes are historical.

---
RC7 retains A/Z, analog configuration, separate pit geometry and all previous source/documentation files. Physics revision 2 archives revision 1 Classic records under `physics_records["revision-1"]` and begins new bests; profile stats, settings, valid championship and old recordings remain. Back up your profile independently before upgrade or downgrade. Old times are retained in JSON, not shown as current bests. All earlier release details below are historical.

From the existing `wire_gp` directory, after verifying a clean working tree:

```bash
git status
[ ! -f ~/.wire_gp_profile.json ] || cp -p ~/.wire_gp_profile.json ~/.wire_gp_profile.pre-v2.0.0-rc7.json
unzip -t ~/Downloads/wire_gp_v2.0.0-rc7_full.zip
unzip -o ~/Downloads/wire_gp_v2.0.0-rc7_full.zip -d ..
source .venv/bin/activate
python -m unittest discover -s tests -v
python tools/calibrate_physics.py --output /tmp/rc7-physics-local.json
python tools/validate_powertrain.py --output /tmp/rc7-powertrain-local.json
python tools/validate_pitlane.py --output /tmp/rc7-pit-local.json
python wire_gp.py
```

If the checkout is not named `wire_gp`, extract to a temporary directory and copy the contents (including dotfiles) of the archive's `wire_gp/` directory into the checkout. Never overwrite a dirty checkout without a backup. No new dependencies, compiled executables, `.git`, `.venv` or user profiles are bundled. Activate/install the existing requirements only if needed. For Windows use the same overlay layout and activate its venv.

After successful local acceptance:

```bash
git status
git add -A
git diff --cached --stat
git commit -m "Release v2.0.0-rc7 - Powertrain and Driving Dynamics [skip ci]"
git tag -a v2.0.0-rc7 -m "WIRE GP v2.0.0-rc7"
git push origin HEAD
git push origin v2.0.0-rc7
```

**GitHub Actions remain disabled by the repository owner.** Do not enable them or dispatch a workflow. Both bundled test/native verification workflows are manual-dispatch only, so branch and tag pushes do not automatically trigger it even if Actions are enabled in the future. Use the local build scripts only when needed; no native artifacts verified here. See [PHYSICS](PHYSICS.md), [TESTING](TESTING.md), [RELEASE_CHECKLIST](RELEASE_CHECKLIST.md).

## Historical migration details (not current instructions)



v1.9.3 keeps track revision 2 and Classic physics revision 1. Profile schema 1.9.1 adds livery, compact HUD, dynamic FOV and session archive preferences, preserves resolution indices 0–2 and adds widescreen indices 3–5, supports the fourth camera and preserves existing six-round championship lengths; new seasons have seven rounds. Strategy/weather and compound settings remain; Classic is default and existing v1.7 records remain valid. Strategy sessions do not overwrite persistent Classic bests. Direct older upgrades retain the existing `legacy_records` and `physics_records["v1.5-v1.6"]` migration. Existing career/valid championship data is retained. A progressed legacy championship defaults to Classic. Keep an independent backup for downgrade; RESET SCORES clears active and archived records, stats and championship.

## Builds

Run `./build.sh` then `./install_desktop.sh` to replace the installed Linux binary; Windows: `./build.ps1` in PowerShell on Windows. Existing dependencies remain unchanged and PyInstaller follows static imports of `wgpcore`. Native builds are not included or verified here.

Historically, tag pushes triggered the native build workflow; RC7 switches to manual dispatch only. Do not activate Actions. The optional Inno Setup recipe (`packaging/wire_gp.iss`) requires a native Windows EXE and Inno Setup 6; it has not been compiled in this environment.

## v1.9.3 compatibility

Six legacy livery indices remain unchanged; ten choices are appended. Historical AI timing tags, track revision 2 and physics revision 1 unchanged. Existing records remain valid; profile schema label becomes 1.9.3. Replay Library reads v1.9.1 files from the existing export directory; no migration or deletion. `Esc` from Weekend Setup opens Home; use X/F10 or Exit to quit. Run native executable smoke after build; Earlier workflows were automatic; RC7 is not. No native binaries are included in this source ZIP.


New `muted` and `show_fps` booleans default to false and true; all previous livery indices, records and championship data remain. All files from v1.9.2 retained. Full ZIP includes documentation and images.
