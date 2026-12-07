# Dormouse Klipper notes

A detailed reference for setting up the Dormouse on your own printer. It explains how the macros work, what every setting does, how to port the config to another board, and what tends to go wrong.

It is written for two readers: you, and an AI assistant you work through the setup with. If you use one, give it this file, the `generic/` folder, your own `printer.cfg` (and anything it includes), your board's pin diagram, and your measurements of the dock. Section 12 lists the Klipper quirks an assistant is most likely to trip over when it edits these macros.

Status: v0.1. The macros are derived from the config running on the reference build, reorganised for release, and checked by rendering every macro against a mock printer; the dock-finding procedure was worked out on the reference build. The release files themselves have not been run as-is, and board, pins and printer differ per user, so treat the first runs on any printer as a test.

---

## 1. What the Dormouse is, from Klipper's point of view

- A second hotend (`[extruder1]`, called **T1**) that lives in a dock on the printer frame. Your main hotend stays `[extruder]` (**T0**) and is never removed.
- The main toolhead's carriage picks the Dormouse up by moving into the dock (magnets and dowel pins hold it), and puts it back the same way. No servos or extra actuators.
- While the Dormouse is on the carriage, a **gcode offset** (`SET_GCODE_OFFSET`) shifts all coordinates so the slicer's toolpaths land under the Dormouse nozzle instead of the main nozzle.
- The Dormouse has its own extruder motor (bowden), heater, thermistor and hotend fan. Which board runs them is up to you: a second MCU (`[mcu dormouse]`, as in the shipped config) or spare outputs on the main board.

### Assumptions the macros make

| Assumption | Why it matters | If yours differs |
|---|---|---|
| The bed moves in Z and the toolhead never does (V-Core, Voron Trident, VZbot, most CoreXY with a 3-point Z bed) | The dock is fixed to the frame. Pickup and park happen at whatever Z the print is at, so the toolhead must be at the dock's height at all times | Flying-gantry (Voron 2.4) or i3-style machines need a Z move to the dock height before every pickup/park, plus print-collision handling. Not supported in v0.1 |
| The main extruder is named `extruder`, the Dormouse `extruder1` | Hardcoded in the macros | Rename in `dormouse_macros.cfg` and `dormouse_filament.cfg` (search for `extruder1` and `EXTRUDER=extruder`) |
| Only one Dormouse | T0/T1 are written for two tools | Out of scope for v0.1 |
| Bowden-fed Dormouse | Load/unload pull the filament through a long tube | Set `bowden_length` to your tube length; the filament macros are optional anyway |
| The Dormouse nozzle may hang lower than the main nozzle | Pickup drops the bed by the Z offset before the tool leaves the dock | Works whichever nozzle is lower; the sign of `nozzle_z` handles it |
| No other toolchanger, IDEX or MMU config defines `T0`/`T1` | These files define `T0` and `T1` | Klipper merges duplicate sections, so a second `[gcode_macro T0]` silently replaces the gcode of whichever was read first. Remove the other definition or merge the logic |

---

## 2. Files and how they load

```
~/printer_data/config/
├── printer.cfg                     <- add ONE line: [include dormouse/dormouse.cfg]
└── dormouse/
    ├── dormouse.cfg                <- EDIT: hardware + includes the other four
    ├── dormouse_settings.cfg       <- EDIT: all variables + 4 hooks
    ├── dormouse_macros.cfg         <- tool change logic (don't edit)
    ├── dormouse_filament.cfg       <- load/unload/runout (optional)
    └── dormouse_offset_panel.cfg   <- DORM_* buttons (optional)
```

- Klipper resolves an `[include]` relative to the file that contains it, so `dormouse.cfg` can include its neighbours by bare filename.
- To leave out an optional file, comment out its `[include]` line in `dormouse.cfg`. If you drop `dormouse_filament.cfg`, also delete the `[filament_switch_sensor dormouse_filament]` section, which calls its macros.
- **Duplicate sections merge.** If two files both declare `[respond]` or `[force_move]`, Klipper merges them and a later option overrides an earlier one. That is why `dormouse.cfg` declares both without checking.
- **The exception is `[save_variables]`.** It allows one file per printer, so a second declaration silently changes the filename of the first, and anything else that used the old file seems to lose its saved values. Declare it in `dormouse.cfg` only if your config has none (see section 10).
- Remove the Dormouse by deleting the include line. Nothing else is written into `printer.cfg`.

---

## 3. Coordinates and the offset

### Machine coordinates
Every dock value in `dormouse_settings.cfg` is a **machine coordinate of the main nozzle with no gcode offset active**. That is what Mainsail/Fluidd shows as the toolhead position when T0 is active, nothing has applied an offset, and no Dormouse is on the carriage.

### The Dormouse offset (`nozzle_x`, `nozzle_y`, `nozzle_z`)
The three numbers are the gcode offset applied while T1 is active. They equal **minus the Dormouse nozzle's position relative to the main nozzle**:

```
nozzle_x = main_nozzle_x - dormouse_nozzle_x      (same for y, z)
```

Worked example from the reference build: `nozzle_y = 44.84` means the Dormouse nozzle sits 44.84 mm towards -Y of the main nozzle. To print at Y=100, the carriage must go to Y=144.84, and the offset adds that. `nozzle_z = 6.575` means the Dormouse nozzle hangs 6.575 mm **lower** than the main nozzle, so the bed is moved 6.575 mm further away.

Practical rule: **increasing a value moves the Dormouse's printed result in the + direction of that axis** (for Z: further from the bed). The `DORM_*_P_*` buttons do exactly that.

### What the live gcode offset should look like
- T0 active: whatever your own setup uses (normally 0, or your first-layer babystep).
- T1 active: your T0 offset + (`nozzle_x`, `nozzle_y`, `nozzle_z`).

`DORMOUSE_OFFSET_SHOW` prints both. The macros only ever add or subtract the Dormouse offset with `*_ADJUST`, so your own Z babystep carries through tool changes.

**Don't** put an absolute `SET_GCODE_OFFSET Z=...` (or `X=`, `Y=`) in slicer gcode that can run while T1 is active. It wipes the Dormouse offset, and the next park then removes an offset that is no longer there. An absolute offset in the **start** gcode is fine, because the Dormouse is parked at that point.

---

## 4. The dock geometry

Top view, reference build: dock on the +X side, near min Y, carriage engaging from +Y.

```
              +Y
               ^
               |      staging (dock_x, dock_y + backoff_y)
               |            o   carriage lined up, NOT engaged
               |            |
               |            |   engage / disengage: Y move at engage_speed
               |            v
   exit o<-----------o------o   dock (dock_x, dock_y): carriage engaged
 (dock_x - exit_x)   |
                     park approach (dock_x - backoff_x, dock_y): tool on the carriage,
                     in line with the dock, just clear of it
                                                          ---> +X
```

- **Pickup (`DORMOUSE_DEPLOY`)**: travel to staging → Y move into the dock (engages the magnets/pins) → prime and wipe on the brush beside the dock → X move out to `exit` (pulls the toolplate off the dock pins).
- **Park (`DORMOUSE_PARK`)**: travel to the park approach point → X move into the dock (toolplate slides onto the dock pins) → Y move back to staging (carriage pulls away, toolplate stays).
- The signs of `backoff_x`, `backoff_y` and `exit_x` set the directions. For a dock on the -X side, use negative `backoff_x` and `exit_x`. If the carriage engages from -Y, use a negative `backoff_y`.
- The wipe strokes are relative X moves starting at the dock position: out by `wipe_distance` and back, `wipe_passes` times. A negative `wipe_distance` reverses the direction, for a mirrored dock.

---

## 5. What happens during a tool change

### T1 (main → Dormouse), when the Dormouse is parked
1. `_DORMOUSE_CHECK`: errors if `configured` is False or the printer is not homed.
2. `_DORMOUSE_TOOL_STANDBY` on the main hotend: stores its target, retracts `toolchange_retract` (skipped when cold), drops it to target − `idle_drop`.
3. Z hop by `z_hop` (moving bed: the bed drops).
4. `_DORMOUSE_BEFORE_T1` hook.
5. `DORMOUSE_DEPLOY`:
   - Starts heating the Dormouse to its stored target, if it has one.
   - `SAVE_GCODE_STATE`, travel to staging at `travel_speed`, engage at `engage_speed`.
   - `ACTIVATE_EXTRUDER extruder1`.
   - `SET_GCODE_OFFSET Z_ADJUST=nozzle_z MOVE=1`: drops the bed by the Dormouse's Z offset **now**, so the lower nozzle clears the print when it leaves the dock.
   - `_DORMOUSE_TOOL_RESUME`: restores the stored target, waits for it, unretracts.
   - `DORMOUSE_NOZZLE_WIPE`: primes `prime_length`, optionally retracts `prime_retract`, wipes.
   - X move to `exit` at `dock_out_speed`.
   - `RESTORE_GCODE_STATE ... MOVE=0`: takes the temporary Z offset back off **without moving**. The full X/Y/Z offset is then applied in one step with `MOVE=0`. The bed stays where it is, which is already correct for the Dormouse.
   - Marks the Dormouse as deployed.
6. `_DORMOUSE_AFTER_T1` hook (still hopped).
7. Z back to the print height (now measured at the Dormouse nozzle), feedrate set to `travel_speed`, `G92 E0`.

### T0 (Dormouse → main), when the Dormouse is deployed
1. `_DORMOUSE_CHECK`.
2. `_DORMOUSE_TOOL_STANDBY` on the Dormouse.
3. Z hop.
4. `_DORMOUSE_BEFORE_T0` hook.
5. `DORMOUSE_PARK`: removes the X/Y offset (no move), travels to the park approach at `loaded_travel_speed`, slides in at `dock_in_speed`, disengages at `engage_speed`, then removes the Z offset **with** a move (the bed comes back up) and activates `extruder`.
6. `_DORMOUSE_TOOL_RESUME` on the main hotend.
7. `_DORMOUSE_AFTER_T0` hook (still hopped). This is where a main-nozzle wipe or purge goes.
8. Z back to the print height, feedrate set to `travel_speed`.

Neither macro moves back to the old X/Y. The slicer's next move does that. If T0 or T1 is called for the tool that is already active, it only runs `ACTIVATE_EXTRUDER`.

### Temperatures
- The tool that is put away idles at target − `idle_drop` (never below 0) and remembers its target.
- The tool that is picked up gets its remembered target back and Klipper waits until it is within 3 °C. If it never had a target (first use in a print), the macros wait on whatever target the slicer has already set. If there is none either, they don't wait and don't unretract, and a message says so.
- The prime heats to the Dormouse's own target. `prime_fallback_temp` is used only when the target is 0 or below `min_extrude_temp`.
- Use your slicer's ooze-prevention / standby temperature features or these macros, not both, or they will fight over the idle temperature.

---

## 6. Settings reference

`dormouse_settings.cfg`, macro `_DORMOUSE_SETTINGS`. Units are mm, mm/s and °C.

| Variable | Generic | Reference build | What it does |
|---|---|---|---|
| `configured` | False | True | T1/DEPLOY/PARK refuse to move until True |
| `dock_x`, `dock_y` | 0 | 222.0, 9.2 | Main-nozzle machine position where the carriage is engaged with the docked toolplate |
| `backoff_y` | 15 | 15 | Staging = `dock_y + backoff_y`. Sign = side the carriage engages from |
| `backoff_x` | 15 | 15 | Park approach = `dock_x - backoff_x`. Positive = dock on the +X side |
| `exit_x` | 25 | 25 | After pickup the tool moves to `dock_x - exit_x`. At least `backoff_x` |
| `nozzle_x/y/z` | 0 | 4.430, 44.840, 6.575 | Dormouse offset (section 3). Saved values override these at startup |
| `save_offsets` | True | True | Save each `DORMOUSE_OFFSET` change with SAVE_VARIABLE (needs `[save_variables]`) |
| `travel_speed` | 150 | 700 | Empty-carriage travel to the dock; feedrate left set after a change |
| `loaded_travel_speed` | 100 | 400 | Travel to the dock while carrying the Dormouse |
| `engage_speed` | 30 | 100 | Y move engaging/disengaging the carriage |
| `dock_in_speed` | 50 | 200 | X move into the dock (park) |
| `dock_out_speed` | 100 | 500 | X move out of the dock (pickup) |
| `z_speed` | 20 | 20 | Z hop speed |
| `z_hop` | 0.5 | 0.5 | Lift before a tool change |
| `idle_drop` | 25 | 25 | Degrees below target for the tool that is put away |
| `toolchange_retract` | 1.0 | 1.0 | Retract on put-away, given back on pickup (a matched pair). 0 = off |
| `toolchange_retract_speed` | 35 | 35 | |
| `prime_fallback_temp` | 220 | 230 | Prime temperature only when the Dormouse has no usable target |
| `prime_length` | 5 | 8 | mm extruded at the dock before the wipe. 0 = no prime |
| `prime_speed` | 3 | 3 | |
| `prime_retract` | 0 | 1.0 | Retract after the prime, left retracted (section 9) |
| `prime_retract_speed` | 35 | 35 | |
| `wipe_enabled` | True | True | Wipe on the brush after priming |
| `wipe_passes` | 3 | 3 | Out-and-back strokes |
| `wipe_distance` | 15 | 15 | Stroke length along X; sign sets direction |
| `wipe_speed` | 100 | 100 | |
| `persist_tool_state` | False | False | Section 10. Off by default; your decision |

Macro `_DORMOUSE_FILAMENT_SETTINGS` (same file):

| Variable | Generic | Reference build | What it does |
|---|---|---|---|
| `bowden_length` | 0 | 750 | Tube length, extruder gears to hotend. Load/unload refuse while 0 |
| `load_temp` | 230 | 235 | Loading temperature, used when the target is below `load_min_temp` |
| `load_min_temp` | 220 | 230 | A target at or above this is kept for loading |
| `unload_temp` | 225 | 230 | Unload heats to this if the target is lower |
| `load_fast_short` | 50 | 50 | Fast feed = `bowden_length - load_fast_short` (FORCE_MOVE, works cold) |
| `load_fast_speed` | 70 | 70 | |
| `load_slow_length`, `load_slow_speed` | 2, 10 | 2, 10 | Slow feed into the melt zone |
| `purge_length`, `purge_speed` | 50, 4 | 50, 4 | Purge after loading |
| `tip_ram_length` | 20 | 20 | Pushed through the hot nozzle before tip forming. 0 = skip |
| `tip_cooling_pause` | 2 | 2 | Seconds the tip waits in the cold zone |
| `unload_extra` | 30 | 30 | Unload pulls `bowden_length + unload_extra` |
| `unload_speed` | 40 | 40 | Long pull speed |
| `enable_autoload` | True | True | Load when filament is inserted at the sensor |
| `enable_runout_pause` | True | True | Pause on runout while printing |
| `enable_unload_after_runout` | False | False | Unload automatically after that pause |
| `enable_beep` | False | False | M300 at load/unload (needs an M300 macro) |

---

## 7. Setup, step by step

### 7.1 Wiring and the MCU
Wiring is not covered here: the Dormouse is an ordinary extruder, heater, thermistor and fan, and connects to any Klipper-supported board the same way any other extruder would. `dormouse.cfg` in `generic/` has a placeholder for every pin (`dormouse:REPLACE_...`), so Klipper won't start until each one is set to your board's pin names. `example_purple/dormouse.cfg` shows one complete, working assignment for reference.

- **Second MCU:** flash it as Klipper's documentation describes for your board, then `ls /dev/serial/by-id/` gives the `serial:` path for `[mcu dormouse]`. Keep the `dormouse:` prefix on the pins.
- **Main MCU instead:** delete `[mcu dormouse]` and drop the `dormouse:` prefix.
- **Stepper driver:** if your board's drivers are TMC in UART or SPI mode, add the `[tmcXXXX extruder1]` section your board's documentation calls for (a commented TMC2209 template is in `dormouse.cfg`) and set `run_current` for your extruder motor.
- **Thermistor:** the `[thermistor HT-NTC100K]` table is the TZ E3 2.0's. For another hotend, use its own sensor type.

### 7.2 First boot
1. Install the folder and the include line. Leave `configured: False`.
2. Restart. Fix any config errors Klipper reports; the most likely ones are the serial path and pin names.
3. Check the thermistor reads room temperature, and the hotend fan turns on above 50 °C.

### 7.3 Heater and extruder
1. `PID_CALIBRATE HEATER=extruder1 TARGET=240`. Copy `pid_Kp/Ki/Kd` into `dormouse.cfg` **by hand**. `SAVE_CONFIG` can't save them, because the section lives in an included file. Klipper refuses with "SAVE_CONFIG section 'extruder1' option 'pid_Kp' conflicts with included value".
2. With filament loaded and the hotend hot, check the extruder direction (`ACTIVATE_EXTRUDER EXTRUDER=extruder1`, then a short `G1 E10 F300` in relative mode). Flip `!` on `dir_pin` if it runs backwards. Then calibrate `rotation_distance` the usual way.
3. Measure your bowden length, set `bowden_length`, and make sure `max_extrude_only_distance` in `[extruder1]` is at least `bowden_length + unload_extra`.

### 7.4 The dock position

The dock is set up in three stages: align it in Z by hand, measure a rough X/Y position with the printer, then fine-tune X/Y by eye.

`backoff_x`, `backoff_y` and `exit_x` come from the Dormouse's own geometry (dock pins, magnets, toolplate). Keep the defaults (15, 15, 25). Only flip their signs if your dock is mirrored (section 4).

#### 7.4.1 Z alignment (manual, do this first)
1. Mount the dock on the frame extrusion, with its screws in but **not tightened**.
2. Mount the Dormouse on the carriage by hand.
3. Move the carriage by hand and index the Dormouse into the dock, tapping and wiggling the dock until its pins line up with the toolplate in Z.
4. Once the toolplate is fully seated on the dock, tighten the dock screws completely.
5. Back the carriage off and re-engage it to double-check the alignment.

No Klipper involved. Every later step assumes the dock is at the right height.

#### 7.4.2 Rough X/Y position from the step counters
This is a version of the Core One / INDX dock setup: you push the carriage into the dock by hand, the printer homes, and the dock position is worked back from how far the motors turned.

It works because `GET_POSITION` prints each motor's raw step count (the `mcu:` line). Klipper keeps that count running through homing, while the reported position is reset. Klipper cannot track a carriage moved by hand with the motors off, so the counting starts after the motors are switched back on.

1. Put the Dormouse in its dock. Switch off the X and Y motors (on a moving-bed printer, `M84` is fine if your bed does not drop with Z unpowered; otherwise use `SET_STEPPER_ENABLE STEPPER=stepper_x ENABLE=0` and the same for `stepper_y`).
2. Push the **empty** carriage into the dock until it is seated on the docked toolplate.
3. Paste into the console. Replace `100` with any X/Y in the middle of your bed, and `15` with your `backoff_y` (it backs the carriage off the toolplate, so homing does not carry the Dormouse out of the dock):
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
   If the console only runs the first line of a pasted block, send the lines one by one. The full `G28` includes your normal Z homing, so the printer ends up properly homed; every move it makes is part of the step count.
4. Copy the two `GET_POSITION` outputs (Mainsail's console lists the newest first), plus `rotation_distance`, `microsteps` and `full_steps_per_rotation` (default 200) from your `[stepper_x]` / `[stepper_y]`, and your kinematics. Paste them to your AI assistant, or work it out by hand:

   ```
   step_distance = rotation_distance / (full_steps_per_rotation * microsteps)

   For each of stepper_x and stepper_y:
     travel   = (mcu_after - mcu_before) * step_distance
     at_dock  = stepper_after - travel        # stepper_after: the "stepper:" line of the 2nd GET_POSITION

   CoreXY (Klipper: stepper_x = X + Y, stepper_y = X - Y):
     dock_x = (at_dock_x + at_dock_y) / 2
     dock_y = (at_dock_x - at_dock_y) / 2
   Cartesian:
     dock_x = at_dock_x,  dock_y = at_dock_y
   ```
   Check the CoreXY mapping against your own output: the second `GET_POSITION`'s `stepper:` values should equal X+Y and X−Y of its `kinematic:` values. If the result is far outside your axis limits, a sign is wrong.
5. Optionally repeat two or three times and average. The spread between runs shows how far to trust the result.

How accurate it is: when a motor is switched back on, it snaps to the nearest position its driver holds, which repeat every 4 full steps. That can shift each motor by up to about two full steps (0.4 mm with a 40 mm rotation distance). Hand-pushing also seats the carriage a little differently from how the machine drives it in. Expect a result within about 1 mm: a good starting value, not the final one.

**Worked example (reference build, CoreXY, rotation_distance 40, 64 microsteps, 200 full steps → 0.003125 mm per step):**

| | stepper_x | stepper_y |
|---|---|---|
| `mcu:` before | 9 | −51 |
| `mcu:` after | −64918 | −81804 |
| travel | −64927 × 0.003125 = −202.897 | −81753 × 0.003125 = −255.478 |
| `stepper:` after | 27.000 | −43.000 |
| at dock | 27 − (−202.897) = 229.897 | −43 − (−255.478) = 212.478 |

dock_x = (229.897 + 212.478) / 2 = **221.19**, dock_y = (229.897 − 212.478) / 2 = **8.71**.
Final tuned values on that machine: 222.0 / 9.2. Y was effectively right; X needed +0.8 mm.

#### 7.4.3 Fine-tuning X/Y by eye
With the rough values entered and the printer homed:

1. Make sure Klipper counts the Dormouse as parked and no Dormouse offset is active (`DORMOUSE_OFFSET_SHOW`; if needed, `DORMOUSE_SET_STATE DEPLOYED=0`).
2. Mount the Dormouse on the carriage by hand.
3. Move to the park approach point: X = `dock_x - backoff_x`, Y = `dock_y`.
4. Jog until the dock pins are almost in line with the holes in the `toolplate_attachment`.
5. Tune Y until the pins line up exactly with the holes. That Y is `dock_y`.
6. Jog X towards the dock, sliding the attachment onto the pins, until the gap between the `toolplate_attachment` and the dock closes. That X is `dock_x`.
7. Enter both values, set `configured: True`, restart.
8. Slide the nozzle wiper (fitted at its lowest position during assembly) up to the height of the Dormouse nozzle and tighten it.

#### 7.4.4 First runs
1. Set all speeds low for the first runs (for example `travel_speed: 100`, everything else 20–30).
2. Test, watching closely: `DORMOUSE_DEPLOY`, then `DORMOUSE_PARK`. Repeat a few times, then raise the speeds step by step.
   - Pickup heats and primes. For a cold test, set `prime_length: 0` and `wipe_enabled: False` temporarily, and expect the "no target temperature" message.
3. Set the wiper (brush) height and position so the wipe strokes at the dock pass the nozzle over it.

### 7.5 The offset
1. Measure roughly: with both nozzles in view, the X and Y distance between them, and how much lower or higher the Dormouse nozzle is. Convert with section 3 and enter `nozzle_x/y/z`.
2. Z first: pick up the Dormouse (`T1`), and do a paper test or print a single-layer square with T1. Adjust with `DORMOUSE_OFFSET Z=±0.01` or the `DORM_Z_*` buttons until the first layer matches T0's.
3. X/Y: print a two-colour calibration object (for example concentric squares or a cross, one colour per tool) and correct with the `DORM_X_*` / `DORM_Y_*` buttons or `DORMOUSE_OFFSET`.
4. With `save_offsets: True` and `[save_variables]`, every change is saved and reloaded at startup. Once you're happy, also copy the final values into `nozzle_x/y/z` as the fallback.

### 7.6 Slicer
- **Tool change gcode:** `T[next_extruder]` (OrcaSlicer, PrusaSlicer, Bambu Studio) or `T[new_tool]` (Simplify3D). Nothing else is required.
- **Extruder offsets:** leave the slicer's per-extruder X/Y offsets at 0. Klipper applies the offset.
- **Printable area for T1:** the Dormouse reaches only the part of the bed where the carriage position (print position + offset) stays within your axis limits. Klipper stops with "Move out of range" otherwise. Keep T1 parts away from the edge that the offset pushes towards (on the reference build, about 45 mm off the max-Y side).
- **Retraction across a tool change:** see section 9.
- **Start gcode:** home and level with the Dormouse parked, which it is at the start of a print. If your start gcode calls `T0`, that is harmless.

---

## 8. Hooks

Four macros at the bottom of `dormouse_settings.cfg`, empty by default, run inside every tool change with the nozzle Z-hopped:

| Hook | Runs | Typical use |
|---|---|---|
| `_DORMOUSE_BEFORE_T1` | after the main hotend is put in standby, before pickup | `SET_VELOCITY_LIMIT` for the heavier toolhead |
| `_DORMOUSE_AFTER_T1` | after pickup, prime and wipe | extra Dormouse purge, LED colour |
| `_DORMOUSE_BEFORE_T0` | after the Dormouse is put in standby, before park | |
| `_DORMOUSE_AFTER_T0` | after park and the main hotend is back at temperature | main-nozzle wipe/purge; restore speed limits |

The reference build moves to its main-nozzle brush and calls its own `WIPE_NOZZLE` macro in `_DORMOUSE_AFTER_T0`. That macro is part of that printer's config, not of Dormouse.

Hooks run inside T0/T1, so they must not call T0 or T1, and anything that changes the gcode offset absolutely will break the offset bookkeeping (section 3).

---

## 9. Retraction across a tool change

Two separate mechanisms:

- **`toolchange_retract`** (default 1 mm): a matched pair. The tool being put away is retracted, and the same amount is given back when that tool is picked up again. Net zero, independent of the slicer.
- **`prime_retract`** (default 0): after the prime at the dock, the Dormouse can be retracted, and **nothing in these macros gives it back**. The Dormouse then starts printing that much retracted. Only use it if your slicer unretracts after a tool change. The reference build uses 1 mm with Simplify3D, whose tool change retraction settings unretract on the new tool. With 0, the Dormouse starts with a full nozzle.

If your slicer also retracts before the tool change, the amounts add up. Watch the first layer after a change for gaps (too much retraction) or blobs (too little).

---

## 10. Saving across restarts

### `[save_variables]`
Needed for `save_offsets` and `persist_tool_state`. Variables used, all prefixed `dormouse_`: `dormouse_nozzle_x`, `dormouse_nozzle_y`, `dormouse_nozzle_z`, `dormouse_deployed`.

- Config has no `[save_variables]`: uncomment the block in `dormouse.cfg`.
- Config already has one: leave it commented. The Dormouse variables go into the existing file.
- No `[save_variables]` at all: everything still works; the offset resets to the settings file at each restart, and `DORMOUSE_OFFSET` prints a warning that it didn't save.

At startup, `_DORMOUSE_STARTUP` (1 s after Klipper starts) loads `dormouse_nozzle_*` if present and `save_offsets` is True.

### Tool state (`persist_tool_state`, default off)
Klipper does not know where the Dormouse physically is. After every restart it starts with the Dormouse counted as parked.

- **Off (default):** if the Dormouse was on the carriage when Klipper restarted (power loss, firmware restart, crash), the state is wrong. Recover with one of:
  - take it off by hand and put it in the dock, or
  - `DORMOUSE_SET_STATE DEPLOYED=1`, then `T0` once it is safe to home.
- **On:** the state is saved on every pickup and park and restored at startup, including the offset and `ACTIVATE_EXTRUDER extruder1`. A warning is printed. This stops a T1 from driving a loaded carriage into the dock. But the printer will then home with the Dormouse attached:
  - its nozzle may hang below the main nozzle and the probe, so a Z probe move can drive it into the bed;
  - a `homing_override` that uses `G0`/`G1` sees the Dormouse offset and probes somewhere else.

  Check both on your machine before turning it on.

`DORMOUSE_SET_STATE DEPLOYED=0|1` never moves anything; it only applies or removes the offset and switches the active extruder.

---

## 11. Filament macros

- `DORMOUSE_LOAD`: heats if needed (the fast feed runs cold, in parallel), FORCE_MOVEs `bowden_length - load_fast_short`, waits for temperature, feeds slowly, purges, restores the previous target and active extruder.
- `DORMOUSE_UNLOAD`: heats if needed, forms a tip (ram, pull back, wait, push, pull), pulls the filament out of the bowden, restores temperature and extruder.
- Sensor insert → `_DORMOUSE_INSERT` → `DORMOUSE_LOAD` (if `enable_autoload` and not printing).
- Sensor runout → `_DORMOUSE_RUNOUT` → `PAUSE` only while printing and if `enable_runout_pause`; optionally an unload after the pause. When not printing, it just reports "filament removed". An unload pulling the filament past the sensor also lands here.
- Both refuse to run while printing. While paused they run, and the purge lands wherever the Dormouse nozzle is (in the dock if it is parked).
- Needs `[force_move]` with `enable_force_move: True` (declared in `dormouse.cfg`).

---

## 12. Notes for editing the macros (and for AI assistants)

Klipper's macro language is Jinja2 with Klipper-specific settings. These are the things most likely to go wrong:

1. **`{-x}` is not negation.** Klipper uses `{` `}` as the expression delimiters, and Jinja treats a `-` right after the opening delimiter as a whitespace-control marker. `{-s.nozzle_x}` renders as the **positive** value. Write `{0 - s.nozzle_x}`. Text before the expression (`E-{retract}`) is fine for values that are always positive.
2. **A macro's template is rendered completely before any of its commands run.** A value changed with `SET_GCODE_VARIABLE` is not visible later in the same macro. Read it in a separate macro called afterwards (that is why `DORMOUSE_OFFSET_SHOW` and `_DORMOUSE_RESTORE_DEPLOYED` are separate macros).
3. **An error raised in a nested macro aborts the whole chain**, including the caller's remaining commands. `_DORMOUSE_CHECK` relies on this.
4. **Parameters are uppercase** (`params.X`). **Variable names are lowercase**: `variable_Foo` becomes `foo`.
5. **`SET_GCODE_VARIABLE VALUE=` is parsed as a Python literal.** Numbers and True/False work as-is. Strings need quotes inside the value.
6. **`SAVE_GCODE_STATE` / `RESTORE_GCODE_STATE` include the gcode offset.** The pickup uses this on purpose to undo a temporary Z offset without moving (section 5). Any edit between the save and the restore must keep that in mind.
7. **`SET_GCODE_OFFSET` with `MOVE=0`** changes the coordinate system without moving, so the reported position changes instead. With `MOVE=1` the toolhead (or bed) moves. The bookkeeping depends on which is used where.
8. **`SAVE_CONFIG` can't write a value that is set in an included file** (PID values here).
9. **Macro names:** letters, digits and underscores, and Klipper only parses digits as one run at the very end. `DORM_Z_M_0_01` would arrive as `DORM_Z_M_0`.
10. **`printer.configfile.settings` keys are lowercase section names** (`printer.configfile.settings.extruder1.min_extrude_temp`).
11. **Duplicate sections merge silently**, including `gcode_macro`: a second `[gcode_macro T0]` replaces the first one's gcode without any error. Search the user's whole config for existing `T0`/`T1`, `[save_variables]` and `[filament_switch_sensor]` definitions before adding these files.
12. When suggesting values, keep the sign conventions in sections 3 and 4. Most "it went the wrong way" problems are a sign.

---

## 13. Troubleshooting

| Symptom | Likely cause |
|---|---|
| "the dock position is not set" | `configured` is still False |
| "home all axes first" | Not homed (also happens after a restart with `persist_tool_state` on) |
| Dormouse prints shifted by a constant amount | Offset sign or value; check section 3, tune with `DORM_*` |
| First layer after T1 too high/low, but T0 fine | `nozzle_z` |
| Both tools' first layer off together | Your normal probe/Z offset, not the Dormouse |
| Offset doubles or drifts after some tool changes | An absolute `SET_GCODE_OFFSET` ran while T1 was active (slicer gcode, a hook, or a UI button), or `DORMOUSE_SET_STATE` was used while the state was already right |
| Carriage misses the dock / hits it | `dock_x/y`, or the sign of `backoff_*` / `exit_x`; slow everything down and re-measure |
| Tool stays on the carriage after park | `backoff_y` too small or wrong sign; magnets on the carriage stronger than the dock's hold |
| Tool drops during travel | Engagement incomplete at pickup (`dock_y`), or travel accelerations too high for the magnets |
| "Move out of range" with T1 | The toolpath plus the offset leaves the axis limits (section 7.6) |
| "Extrude only move too long" on unload | `max_extrude_only_distance` < `bowden_length + unload_extra` |
| "Extrude below minimum temp" | A move on a cold hotend; check temperatures in the slicer, `prime_fallback_temp` |
| SAVE_CONFIG error about extruder1 | PID values in the include (section 7.3) |
| Offsets not kept after restart | No `[save_variables]`, `save_offsets` False, or a second `[save_variables]` elsewhere redirected the file |
| Print pauses when unloading at idle | Shouldn't happen in v0.1; check that `dormouse_filament.cfg` is the current version |

---

## 14. Known limitations (v0.1)

- The config is a starting point: derived from the reference build, but board, pins and tuning have to be set and checked on each printer. First real runs are a test.
- Moving-bed Z printers only.
- On the reference build, pressure advance, load/unload temperatures and `rotation_distance` are not yet properly tuned. Don't copy those values.
- The 3030 dock is untested.
- The Dormouse can't reach the whole bed; its usable area is shifted by its offset.
- Klipper forgets the tool state on restart unless `persist_tool_state` is enabled (section 10).
- Auto-load on filament insert has not been confirmed on hardware.
