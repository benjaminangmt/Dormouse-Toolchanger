# Dormouse Klipper config (v0.1)

Two folders, the same layout in each:

| Folder | What it is |
|---|---|
| `generic/` | The starting point for your printer. Placeholders and conservative defaults; every value you need to set is marked `<-- SET` or explained in place. |
| `example_purple/` | The same files filled in with the reference build's values ("Purple", a V-Core 3.1-based CoreXY), as a worked example. Don't copy it onto another printer as-is. |

`dormouse_macros.cfg`, `dormouse_filament.cfg` and `dormouse_offset_panel.cfg` are identical in both folders. Only `dormouse.cfg` and `dormouse_settings.cfg` differ.

| File | Edit? | Contents |
|---|---|---|
| `dormouse.cfg` | **yes** | Includes, MCU, extruder1, thermistor, stepper driver, hotend fan, filament sensor |
| `dormouse_settings.cfg` | **yes** | Dock position, offset, speeds, prime/wipe, filament lengths and temps, and the hooks for your own gcode |
| `dormouse_macros.cfg` | no | T0 / T1, pickup, park, offset, state |
| `dormouse_filament.cfg` | no (optional) | Load / unload / runout |
| `dormouse_offset_panel.cfg` | no (optional) | `DORM_*` offset buttons for Mainsail/Fluidd |

## Requirements

- Klipper with a printer where the **bed moves in Z** and the toolhead does not (V-Core, Voron Trident, VZbot and similar). The dock is fixed to the frame.
- The main hotend is `[extruder]`. The Dormouse becomes `[extruder1]`, on any Klipper-supported board (the config assumes a second MCU named `dormouse`). Wiring and pin assignment are up to you; `generic/dormouse.cfg` has a placeholder for every pin.
- A `PAUSE` macro (Mainsail and Fluidd configs provide one), used on filament runout.

## Install

1. Copy `generic/` into your Klipper config folder and rename it `dormouse/` (normally `~/printer_data/config/dormouse/`).
2. Add one line to `printer.cfg`, above the `SAVE_CONFIG` block:
   ```
   [include dormouse/dormouse.cfg]
   ```
   Nothing else Dormouse-related goes into `printer.cfg`.
3. Edit `dormouse.cfg`: serial path, every `REPLACE_..._PIN`, stepper driver section, PID placeholders. Decide on `[save_variables]` (instructions in the file).
4. Edit `dormouse_settings.cfg`: start with `bowden_length`, and leave `configured: False` until the dock is set (next section).
5. Restart Klipper.

## Setup

1. **Heater.** `PID_CALIBRATE HEATER=extruder1 TARGET=240`, then copy the three values into `dormouse.cfg` by hand. `SAVE_CONFIG` can't save values that live in an included file.
2. **Extruder.** Calibrate `rotation_distance`, set `run_current`.
3. **Dock position.** See the next section. Run the first pickups with low speeds and a hand near the e-stop.
4. **Offset.** Measure roughly, enter `nozzle_x/y/z`, then fine-tune with `DORMOUSE_OFFSET` or the `DORM_*` buttons while printing a two-tool test. With `save_offsets: True` and `[save_variables]`, each change is saved and reloaded at startup.
5. **Your own gcode.** Speed limits for the heavier toolhead, a main-nozzle wipe and the like go in the `_DORMOUSE_BEFORE_*` / `_DORMOUSE_AFTER_*` hooks at the bottom of `dormouse_settings.cfg`.

## Finding the dock position

Three stages; full instructions and a worked example in [klipper_notes.md](klipper_notes.md), section 7.4.

1. **Z alignment (by hand).** Done during assembly: see the main README, [Assembly → Dock](../README.md#4-dock), step 4.
2. **Rough X/Y (step counting).** With the Dormouse docked and the X/Y motors off, push the empty carriage into the dock, then paste this into the console (`100`: any point mid-bed; `15`: your `backoff_y`):
   ```
   SET_STEPPER_ENABLE STEPPER=stepper_x ENABLE=1
   SET_STEPPER_ENABLE STEPPER=stepper_y ENABLE=1
   GET_POSITION
   SET_KINEMATIC_POSITION X=100 Y=100
   G91
   G1 Y15 F1200
   G90
   G28
   GET_POSITION
   ```
   Give both `GET_POSITION` outputs, your stepper `rotation_distance` / `microsteps`, and your kinematics to an AI assistant, or use the formula in the notes. The result is usually within about 1 mm.
3. **Fine-tune by eye.** With the Dormouse on the carriage, go to `dock_x - backoff_x`, `dock_y`. Adjust Y until the dock pins line up with the holes in the `toolplate_attachment` (that is `dock_y`), then move X into the dock until the gap between the attachment and the dock closes (that is `dock_x`).

<p align="center">
  <img src="../docs/images/photos/dock_y_alignment.jpg" width="40%" alt="Dock pins lined up with the toolplate attachment holes in Y">
  <img src="../docs/images/photos/dock_x_gap_closed.jpg" width="40%" alt="Dormouse moved into the dock in X with the gap closed">
</p>
<p align="center"><em>Left: Y aligned, dock pins in line with the attachment's holes. Right: X moved in until the gap closes.</em></p>

Once the dock position is set, slide the nozzle wiper (fitted at its lowest position during assembly) up to the height of the Dormouse nozzle and tighten it.

`backoff_x`, `backoff_y` and `exit_x` are set by the Dormouse's geometry: keep the defaults and only change their signs for a mirrored dock.

## Slicer

Tool change gcode:

- OrcaSlicer / PrusaSlicer / Bambu Studio: `T[next_extruder]`
- Simplify3D: `T[new_tool]`

The macros retract and unretract the two tools as a matched pair (`toolchange_retract`). `prime_retract` defaults to 0, so the Dormouse starts printing with a full nozzle. The reference build uses 1 mm there, with Simplify3D's tool change retraction putting it back. Only use it if your slicer unretracts after a tool change.

## Commands

| Command | |
|---|---|
| `T0`, `T1` | Tool change |
| `DORMOUSE_DEPLOY`, `DORMOUSE_PARK` | Pick up / put away (T0/T1 call these) |
| `DORMOUSE_NOZZLE_WIPE` | Prime and wipe (Dormouse active) |
| `DORMOUSE_OFFSET X= Y= Z= [SET=1] [MOVE=0]` | Adjust the offset (relative, or absolute with SET=1) |
| `DORMOUSE_OFFSET_SHOW` | Print the offset and the live gcode offset |
| `DORMOUSE_SET_STATE DEPLOYED=0/1` | Tell Klipper where the Dormouse is after a restart or a manual move. Nothing moves. |
| `DORMOUSE_LOAD`, `DORMOUSE_UNLOAD` | Filament (needs `dormouse_filament.cfg`) |

## Tool state after a restart

By default Klipper forgets the Dormouse state on restart and counts it as parked. If it was on the carriage, take it off by hand. Alternatively, run `DORMOUSE_SET_STATE DEPLOYED=1` and then `T0` once homing is safe. `persist_tool_state` in `dormouse_settings.cfg` saves and restores the state instead. It is **off by default**, and the comment next to it explains what to check before turning it on.

## Status

v0.1. The macros are derived from the config running on the reference build, reorganised for release (settings separated out, hooks added), and the dock-finding procedure was worked out on that printer. Every macro was also checked by rendering it against a mock printer.

This config assumes you know your way around Klipper. Your board, wiring and printer are your own, so nobody can hand you a finished config: check each value, leave `configured: False` until the dock position is confirmed, and run the first pickups and parks slowly.

For a detailed walkthrough of how the macros work, every setting, porting to other boards, and troubleshooting, see [klipper_notes.md](klipper_notes.md). It is written so you can hand it to an AI assistant along with your own printer.cfg.
