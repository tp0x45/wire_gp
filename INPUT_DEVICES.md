# WIRE GP v2.0.0-rc9 — Input devices and calibration

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 input note

Controller calibration, axis response, device mapping and analog smoothing unchanged. Only digital steering accumulation above 30 m/s is slowed progressively, reaching a 38% gain reduction at 85 m/s; max lock remains unchanged. The brake advisory is independent of device and does not activate F3. See [TRACK_DESIGN](TRACK_DESIGN.md).

---
## RC7 input note

The calibrated analog input pipeline is unchanged. Paddles/A/Z act only in manual gearbox mode (F2 OFF); automatic shifts use the new 12,500 RPM point. Wheel, pedals, gamepad and keyboard share the same calibrated force model. Physical controller hardware tests are still pending. See [PHYSICS](PHYSICS.md).

---

## RC6 input note

All RC4 calibration/mappings and RC5 A/Z controls remain. The separate pit lane uses the same normalized gas, brake and steering; optional pit braking assistance never steers. T/B remain keyboard controls, no new controller mappings required. See [Manual](MANUAL.md).

---

RC5 retains the RC4 calibrated analog input system; default keyboard driving is arrows/AZ, with optional legacy WASD/QZ.

The keyboard remains the default. RC4 replaces the legacy heuristic axis assignment with explicit, saved calibration. Standard SDL joystick devices are targeted: racing wheels, separate USB pedals, gamepads and analog joysticks. No manufacturer/model is certified yet. No extra mandatory dependency or driver is installed by the game.

![Controller Setup, simulated USB wheel and pedals](images/72_rc4_controller.png)

*Actual offline rendering of the panel using simulated device readings, not a physical-device screenshot.*

## Getting started

1. Connect the controller(s) before launching WIRE GP. Open **Controller Setup** from Home. Press `J` to rescan if necessary.
2. Select **Capture device** using Left/Right. Choose the USB device that provides the control being mapped. Different actions can use different devices.
3. Select **Steering**, press Enter to start capture. Center the wheel/stick, press Enter; turn fully left, press Enter; turn fully right, press Enter. Return to center.
4. Select **Throttle**, choose the relevant capture device, press Enter to start. Release the pedal/trigger (or center the joystick), press Enter. Press fully (or move the stick toward throttle), press Enter. Release it. Repeat for **Brake**.
5. Optionally select each button action, press Enter, hold exactly one physical button on the selected device and press Enter on the keyboard. Release the button. Use different buttons for different actions.
6. Set Input mode to ANALOG. With all three axes mapped, inspect the three normalized live meters. Choose **SAVE & BACK** and press Enter. Center steering and release both pedals and buttons before driving; analog input arms only after this condition is met. Start a Practice session first.

![Steering calibration prompt](images/73_rc4_calibration.png)

If the game reports ambiguous motion, move only the requested axis. Minimum calibration movement is 0.25 on SDL's -1..1 scale. If a device changes during capture, restart capture. Esc cancels the current capture; Esc again discards the entire draft. Backspace clears a selected binding. J refreshes devices and disarms active analog input. A separate pair of pedals may be connected to a different USB device; combined pedals or a single joystick Y axis may share an axis only with approximately the same neutral and opposite full directions (cannot accelerate and brake simultaneously in this configuration).

## Suggested mapping (examples, not hard-coded defaults)

| Action | Racing wheel | Gamepad | Joystick |
|---|---|---|---|
| Steering | Wheel axis | Left stick horizontal | X axis |
| Throttle | Accelerator | Right trigger | Forward Y or separate throttle |
| Brake / reverse | Brake pedal | Left trigger | Backward Y or separate brake |
| Active Aero | Assigned button | B / Circle | Assigned button |
| ERS Boost | Assigned button | A / Cross | Assigned button |
| Gear up/down | Right/left paddles | RB/LB or R1/L1 | Two buttons |
| Camera | Assigned button | Y / Triangle | Assigned button |

Gamepad triggers must be exposed as analog axes by SDL; no digital-only pedal binding or hat/D-pad binding is included. Keyboard still handles menus and all non-mapped actions. Gear paddles use the existing hold-to-shift logic and shift cooldown; auto gearbox (F2) overrides manual forward gear changes. Brake held near a stop retains the existing reverse behavior. Aero toggles on press, ERS is held. Camera press changes camera outside Spectator mode. Keyboard driving keys override the three analog driving axes together when pressed; keyboard and mapped button actions are OR-combined. All five button bindings are optional.

## Tuning

Steering dead zone defaults to 3%, pedals to 2%. Choose 0%, 2%, 3%, 5%, 8%, 12% or 20%. Steering response exponent 1.0 is linear after the dead zone; 1.5–2.0 makes small stick/wheel movements gentler, 0.5–0.75 makes them more sensitive. Calibrate steering at the hardware travel you intend to use; hardware rotation range and centering forces must be configured outside the game. The game does not write wheel firmware settings. A pedal's direction is inferred from its measured rest and full values, not guessed from axis numbers. With analog steering active the physical simulation still imposes its existing steering/traction constraints.

![Actual normalization curves](images/architecture/10_input_response.svg)

## Persistence and recovery

The active mapping is stored in `~/.wire_gp_profile.json`, under `settings.controller`. All axes and optional buttons carry a device key (SDL GUID, name, enumeration occurrence) and an index. The three required axes must be valid and connected; a missing mapped button also disables the analog mapping until corrected or cleared. On a disconnect, invalid sample or rescan, outputs revert to neutral and keyboard remains available. After reconnection, release all controls to rearm. The game does not automatically assign unknown devices. Devices with identical names and GUIDs are distinguished by enumeration order, which may change after replugging; verify the mappings before driving. One active configuration can combine several devices; this is not a library of selectable saved presets. Switching to KEYBOARD retains bindings for later use. Older RC3 profiles migrate to keyboard mode without deleting records or championships.

## Linux and Windows checks

Use the OS's normal controller driver. Linux: verify detection with `lsusb` (USB) or desktop Bluetooth settings; optional `evtest`/`jstest` tools can help diagnose axes if installed. Windows: `joy.cpl` opens the Game Controllers control panel. If hardware does not expose axes/buttons to SDL, calibrating in WIRE GP cannot fix it. Never run the game as root merely to access a joystick; address device permissions through normal OS configuration. Pygame 2.5+ supplies SDL's joystick API. Real Logitech/Thrustmaster/Xbox/PlayStation and generic devices, native hotplug and device-specific layouts still require practical tests. No rumble or active Force Feedback, clutch/H-pattern, automatic manufacturer profiles, or controller-only menu navigation in RC4.

## Acceptance test on physical hardware

Verify neutral meters and full left/right/pedal travel. Check keyboard mode, cancel vs save, relaunch persistence, unplug/replug in Practice, separate pedal unit, combined axis if applicable, aero/boost/gear/camera buttons and stable FPS on the same RC3 graphics settings. Run keyboard-only regression afterward. Record OS, SDL version, device name, raw axis indices, observed issues and FPS. See [Architecture](ARCHITECTURE.md) and [Release checklist](RELEASE_CHECKLIST.md).
