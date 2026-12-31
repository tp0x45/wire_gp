# WIRE GP

![WIRE GP icon](assets/wire_gp.png)

**Retro Graphics. Modern Racing.**

Retro CPU-rendered Formula-style racing simulator in Python/Pygame, born from a generative AI development experiment.

**Version:** `v2.0.0-rc10` · Source-only prerelease · MIT

**RC10:** more effective keyboard braking while cornering within the existing friction circle (physics revision 5). Retains the accepted HUD, audio and renderer improvements below. See [Driving Feel](DRIVING_FEEL.md).

**RC10-dev4:** visual-only CPU caches for shared world vertices, static scenery edge keys and road ribbon geometry. No change to the dev3 HUD, audio or physics. See [Performance](PERFORMANCE.md).

**RC10-dev3:** restores dev1 procedural audio, simplifies Chase HUD (H toggles Compact/Full), retains larger cockpit digits and pace notes (F6), and fixes pause dialog sizing. Physics revision 4 is unchanged.

**RC10-dev1:** improved keyboard pedal transitions and low-speed steering. Analog controls and the vehicle force model are unchanged. Previous lap records are preserved under physics revision 3. See [Driving Feel](DRIVING_FEEL.md).

## About this project

WIRE GP is an independent hobby and educational software project by Tomo Popović, inspired by the vector and early polygonal racing games of the 1980s and 1990s. It explores iterative human–AI software development, procedural geometry, vehicle dynamics, racing AI, CPU rendering and audio synthesis.

Google Gemini and OpenAI ChatGPT were extensively used for AI-assisted programming, documentation and illustration, alongside human direction, design decisions, review and hands-on playtesting. Generative AI is part of the development process, not a runtime dependency: no AI account, subscription or API key is required to play.

All circuits and racing identities are fictional interpretations. WIRE GP is not affiliated with or endorsed by Formula 1, the FIA, any racing team, circuit operator or the makers of the classic games that inspired it.

## Screenshots / game-rendered previews

The three RC9 baseline images below are staged outputs of the actual RC9 drawing functions through a Pillow adapter, not native SDL screenshots or measured FPS evidence. Historical images remain in [Development History](DEVELOPMENT_HISTORY.md).

**Wireframe — classic vector graphics**

![Wireframe chase view on Veloce](images/102_rc9_wireframe.png)

**GP Solid — filled polygonal graphics**

![GP Solid chase view on Adriatic](images/103_rc9_solid.png)

**Formula Cockpit — onboard view**

![Formula Cockpit in GP Solid mode](images/104_rc9_cockpit.png)

## Features

- Two CPU renderers, four camera modes, seven fictional circuits and up to 20 cars.
- Practice, Qualifying, Grand Prix, Championship and Spectator sessions; ten AI difficulty settings (70–110%).
- Fixed 120 Hz simulation, eight-speed gearbox, active aero, ERS, tyre grip, damage and low-speed recovery.
- DRY, WET and CHANGEABLE weekends with five tyre compounds, separate pit lanes and AI pit strategy; CLASSIC mode for simplified sessions.
- Keyboard, calibrated USB wheel, pedals, joystick and gamepad input. Physical device compatibility remains to be verified.
- Replay library, telemetry, ghost laps, procedural engine audio, scalable graphics quality and compact HUD.

## Download and quick start

The published baseline is RC9 on the repository's Releases page. This RC10 development tree is intended for local evaluation. No pre-built executables are supplied with this edition.

Install Python 3.12 (the locally tested version), then from the extracted `wire_gp` directory:

**Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python wire_gp.py
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python wire_gp.py
```

Linux source execution has been tested in development. Windows source and frozen builds require platform-specific validation. See [Distribution](DISTRIBUTION.md) for optional local builds.

## Controls

| Key | Action |
|---|---|
| Arrow keys | Steer, throttle, brake/reverse |
| A / Z | Gear up / down (manual mode) |
| F2 / F3 | Automatic gearbox / brake assist |
| F4 / F5 | Automatic aero / TC and ABS |
| E or Left Shift | Hold ERS boost |
| Space | Manual active aero |
| C / V / H | Camera / renderer / HUD |
| B / T | Request pit service / select next tyre |
| F1 / Esc | Help / back |
| J | Rescan controllers |
| P / N | Pause / return to menu |
| F12 | Save local screenshot |

For a first pit stop choose Practice, DRY, zero opponents and Pit Stop Assist ON. Choose tyres with T, request B, enter left before the start/finish line, observe 80 km/h, stop at box 10, wait for TYRES FITTED, then merge right. CLASSIC does not activate the separate pit complex. See [Manual](MANUAL.md) and [Pit Lane](PIT_LANE.md).

## Seven fictional circuits

| Circuit | Character |
|---|---|
| Autodromo Veloce | High-speed permanent circuit |
| Ardennes GP | Forest, elevation and sweepers |
| Pacifica Technical | Technical hills and bends |
| Monte Harbor | Protected waterfront street circuit |
| Highlands GP | Rolling terrain and banking |
| Neon Strip GP | Night-time urban circuit |
| Adriatic GP | Coastal circuit, hills and tunnel |

## Performance and limitations

The renderer is CPU-based; a dedicated GPU is not required. Start at 800×600, LOW, AUTO render scale and Compact HUD on older systems. Actual FPS depends on scene, CPU, rasterization and audio. Full grid tests are included. Native SDL smoke testing passed on the maintainer's RC9 Linux system; RC10-dev1 native playtesting, actual FPS, real wheel/force-feedback compatibility and frozen binary distribution remain separate gates. AI uses a simplified spline-based driver, not a fully dynamic copy of the player. No network multiplayer or GPU backend is included yet.

Local profiles and exports are kept in the user's home directory (`~/.wire_gp_profile.json` and `~/.wire_gp_exports/`). They are not part of the source package. Back them up separately and review screenshots, telemetry and replays before sharing.

## Documentation

| User and project | Technical and reproducibility |
|---|---|
| [Manual](MANUAL.md), [Controls](CONTROLS.md), [Input Devices](INPUT_DEVICES.md) | [Architecture](ARCHITECTURE.md), [Physics](PHYSICS.md) |
| [Performance](PERFORMANCE.md), [Known Issues](KNOWN_ISSUES.md) | [Track Design](TRACK_DESIGN.md), [Pit Lane](PIT_LANE.md) |
| [Roadmap](ROADMAP.md), [Changelog](CHANGELOG.md), [Release Notes](RELEASE_NOTES.md) | [Rebuild](REBUILD.md), [Reference Data](REFERENCE_DATA.md) (large generated JSON) |
| [Development History](DEVELOPMENT_HISTORY.md), [Historical Releases](HISTORICAL_RELEASES.md) | [Car Design](CAR_DESIGN.md), [Branding](BRANDING.md), [Context](CONTEXT.md) |
| [Public Release](PUBLIC_RELEASE.md), [Distribution](DISTRIBUTION.md), [Upgrade](UPGRADE.md) | [Testing](TESTING.md), [Release Checklist](RELEASE_CHECKLIST.md) |

## Local development and testing

```bash
python -m unittest discover -s tests -v
python tools/public_release_audit.py
python tools/validate_ai.py --output /tmp/wgp-ai.json
python tools/validate_pitlane.py --output /tmp/wgp-pit.json
python tools/validate_powertrain.py --output /tmp/wgp-powertrain.json
```

Use platform-appropriate temporary output paths on Windows. Optional preview and build dependencies are listed in [Distribution](DISTRIBUTION.md). GitHub workflow files are manual-dispatch only; local testing is the default. See [Contributing](CONTRIBUTING.md), [Code of Conduct](CODE_OF_CONDUCT.md) and [Security](SECURITY.md).

Related independent GenAI experiments: [PolyRally 4x4](https://github.com/tp0x45/polyrally-4x4) and [Ray Nova](https://github.com/tp0x45/ray-nova).

## License, credits and disclaimer

Original project code, documentation and illustrations are offered under the [MIT License](LICENSE), to the extent the maintainer holds applicable rights. Dependencies and third-party material retain their own terms; see [Third-party notices](THIRD_PARTY_NOTICES.md).

The software, documentation and any future binaries are provided **AS IS**, without warranty, under the MIT License. This experimental simulation is not a validated professional motorsport engineering, driver training or safety-critical tool. No commercial affiliation, support obligation or fitness for a particular purpose is implied.
