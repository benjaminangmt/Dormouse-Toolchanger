# Dormouse project notes

A reference for the whole Dormouse project: what each part does, why it is designed the way it is, how it goes together, and what to change when adapting it to another printer. The Klipper side has its own, more detailed file: [klipper_release/klipper_notes.md](klipper_release/klipper_notes.md).

It is written for two readers: you, and an AI assistant you ask about the project. If you use one, give it this file and [README.md](README.md), plus `klipper_notes.md` for anything firmware-related. Photos of your own printer and toolhead, and your measurements, help it give answers that fit your machine. Section 12 lists what an assistant should keep in mind.

Status: v0.1. The hardware runs on the reference build (a RatRig V-Core 3.1-based CoreXY with a moving bed, called "Purple" in the example config). Values from that build are given as examples, not as settings to copy.

---

## 1. What the Dormouse is

An auxiliary hotend that lives in a dock on the printer frame. The main toolhead picks it up, prints with it, and puts it back. There are no servos or extra actuators: pickup and park are ordinary X/Y moves of the carriage. On the reference build it prints soluble or breakaway support material (for example HIPS interface layers under an ABS part) while the main hotend prints the part.

- **Main hotend (T0)** stays on the toolhead permanently.
- **Dormouse (T1)** is a separate, light tool: a TZ E3 2.0 hotend on a printed toolplate, fed by bowden from an extruder mounted on the frame.
- **Coupling** between the toolhead and the Dormouse: 3 dowel pins and 3 magnet pairs.
- **Dock** on a frame extrusion: 2 dowel pins and 1 magnet pair hold the Dormouse while it is parked. A nozzle wiper is mounted on the dock.
- **Electronics**: the Dormouse's extruder motor, heater, thermistor and hotend fan run from any Klipper-supported board, normally a small second MCU.

---

## 2. The parts and what they do

| Part (`stl/`) | Function | Holes / fit |
|---|---|---|
| `carriage.stl` | Mounts on the main toolhead, clamped between the toolhead and its 4010 hotend-cooling fan. Carries the 3 coupling pins and 3 magnets. | 3 triangular pin holes, **C fit** (pins pressed in, permanent) |
| `toolplate.stl` | The Dormouse's base plate. Takes the hotend, the fan adapter and the toolplate attachment. Its face mates with the carriage. Has an L-shaped ridge that squares up the hotend and the attachment. 3 magnets, 4 heat-set inserts. | 3 triangular pin holes, **T fit** (slides onto the carriage pins with no play) |
| `toolplate_attachment.stl` | Screwed to the toolplate. The part that engages the dock: 2 holes for the dock pins, 1 magnet. | Dock pin holes **deliberately loose** |
| `dock_2020.stl` / `dock_3030.stl` | Fixed to the frame. Holds the 2 dock pins (clamped by 2 M3 locking screws), 1 magnet and the nozzle wiper. The two versions differ only in the frame mount. The 3030 version is untested. | 2 triangular pin holes, **C fit**. The 2020 dock has support fins drawn into the model. |
| `hotend_fan_adapter.stl` | Sits between the hotend and the 3010 fan; part of the hotend stack. | 3 fan screw holes, 2 screws are enough |
| `nozzle_wiper.stl` | Holds a Bambu Lab A1 silicone brush. Slides up and down on the dock, clamped by 1 screw. | – |

Other files:

| Path | What it is |
|---|---|
| `stl/Hole Calibration coupon/` | The fit coupon (STL, STEP, Fusion archive, Fusion script) and two reference bodies: the carriage and toolplate pin-hole shapes the coupon was built from (at their SketchUp coordinates) |
| `Dromouse.skp` | The original SketchUp model of every part. The only editable source for the printed parts |
| `assembly/` | `dormouse_assembly.obj` (2020 and 3030 versions, plus the parts in print orientation), `parts_2020/` and `parts_3030/` (each part as an STL in its assembled position, including bought parts and the Rat Rig toolhead), `dormouse_visuals.f3d` (Fusion render scene) |
| `klipper_release/` | Klipper config (`generic/` and `example_purple/`), its README and `klipper_notes.md` |
| `docs/images/` | Renders and photos used in the README |

The printed parts exist as meshes (STL/OBJ) and in the SketchUp model. There is no parametric CAD for them; only the fit coupon is parametric (Fusion script).

---

## 3. How pickup and park work, mechanically

Directions are for the reference build: dock on the +X side near min Y, carriage approaching from +Y. A mirrored dock flips the signs (see `klipper_notes.md` section 4).

The two pin sets point in different directions. That is what lets one move engage one set while the other set holds.

- **Coupling pins** (carriage → toolplate) are engaged and released with **Y** moves.
- **Dock pins** (dock → toolplate attachment) are engaged and released with **X** moves.

**Pickup:** the Dormouse sits on the dock pins. The empty carriage lines up in X with the dock and moves in Y towards it. The carriage pins enter the toolplate's triangular holes and the magnets pull the toolplate onto the carriage. The Dormouse primes and wipes on the brush beside the dock. The carriage then moves in X away from the dock, sliding the attachment off the dock pins.

**Park:** the carriage, with the Dormouse on it, lines up beside the dock and moves in X towards it. The dock pins slide into the attachment's holes and the dock magnet takes hold. The carriage then moves back in Y. The dock pins stop the Dormouse following, so the carriage pins pull out of the toolplate.

What this means for the design:
- **Accurate location only matters at the coupling.** The carriage pins in triangular holes set where the Dormouse nozzle sits relative to the main nozzle, so they need a tight, repeatable fit. The dock only has to hold the tool roughly in place until the next pickup, so the attachment's dock-pin holes are loose on purpose. That tolerates small dock errors.
- **The magnets have to be balanced.** The carriage magnets must hold the Dormouse firmly during printing and travel. During park, the dock pins and magnet have to hold the tool while the carriage pulls away in Y. If the tool follows the carriage, the usual cause is that the attachment didn't go fully onto the dock pins in X; magnets on the carriage stronger than the dock's hold can also do it.
- **Polarity matters.** The carriage magnets must attract the toolplate magnets, and the dock magnet must attract the attachment magnet. Check before fixing them.

---

## 4. The pin coupling and the fit coupon

The coupling uses 3 mm dowel pins in **triangular holes**. Each hole touches its pin on three flat faces. That locates the pin in X and Y without depending on how round a printed hole comes out. Two fits are needed:

| Fit | Where | Wanted |
|---|---|---|
| **C** | carriage, dock | Pin pressed in with firm pressure, stays put |
| **T** | toolplate | Pin slides fully in, no noticeable play, no force |

Rather than shipping pre-sized variants, the project uses **one fit coupon plus the slicer's hole compensation**:

- The coupon (96 × 40 × 10 mm) has two rows of 11 holes, a C row and a T row. Each hole is offset per side in steps of 0.02 mm, from −0.10 to +0.10 mm. The label under each hole is that offset in hundredths of a millimetre.
- Print it flat, labels up, with **hole compensation set to 0**, using the same filament and settings as the real parts. Find the best hole in each row with a pin inserted from the labelled face.
- Enter label ÷ 100 as **X-Y hole compensation** in OrcaSlicer. Orca applies the value **per side**, which matches the labels. The two rows usually agree. If they don't, set the value per object.
- Hole compensation affects every hole in the part, not only the pin holes. At these values that is harmless.

Coupon geometry, for anyone rebuilding it in other CAD:
- **C row:** carriage hole profile, an inscribed Ø3.00 triangle with R0.866 corner fillets and a Ø3.4 round entry over the top 2 mm.
- **T row:** toolplate profile, Ø3.06 with Ø3.4 round-and-triangle entry ends, 0.3 mm tapers and a 4 mm land in the middle.
- The triangle's vertex points to −X.

To make a variant, edit `DEFAULTS` in `dormouse_fit_coupon.py` and run it in a new, empty Fusion design. Its `fc_*` user parameters are for reference only and don't drive the geometry.

Slicer notes:
- **OrcaSlicer:** recommended.
- **Bambu Studio:** documents its hole compensation as round-holes-only, so check the preview.
- **PrusaSlicer:** has no hole-only option.
- **Cura:** *Hole Horizontal Expansion* works on any closed hole, with *Max Diameter* set above 5 mm. Whether Cura applies the value per side is unconfirmed.

---

## 5. Printing

- **Material:** heat-resistant. The Dormouse sits right next to both hotends. The reference build uses ABS-GF.
- **Settings used on the reference build** (a starting point): 0.5 mm line width, 4 walls, 5 top and 5 bottom layers, 35 % full honeycomb infill. Speeds, temperatures and cooling are left to the user.
- All STLs directly in `stl/` are in print orientation, on Z = 0. Print one of each, and one dock only (2020 or 3030).
- Print the fit coupon and set hole compensation **before** printing the carriage, toolplate and dock.

---

## 6. Bought parts

| Qty | Part | Notes |
|---|---|---|
| 1 | TZ E3 2.0 hotend | Comes with its heater and thermistor |
| 1 | 3010 fan | Dormouse hotend cooling |
| 1 | Bowden extruder + motor | User's choice; any bowden setup works |
| 1 | Klipper-supported board | User's choice (reference build: BTT SKR Pico as a second MCU) |
| – | PTFE tube, 4 mm OD | Bowden, about 750 mm on the reference build |
| 1 | Bambu Lab A1 silicone wiper brush | Nozzle wiper |
| 5 | Dowel pin Ø3 × 30 mm | 3 carriage, 2 dock |
| 8 | Magnet Ø6 × 4 mm | 3 carriage, 3 toolplate, 1 attachment, 1 dock |
| 7 | M3 heat-set insert, 4 mm long, 4.5 mm OD | 4 toolplate, 2 dock, 1 wiper |
| 2 | M3 × 10 | Dock pin locking screws |
| 2 | M3 × 10 | Toolplate attachment to toolplate |
| 2 | M3 × 20 | Fan adapter + hotend to toolplate |
| 2 | M3 washer, DIN 9021 | Optional spacers between hotend and toolplate |
| 2 | M3 × 12 or 14 | 3010 fan to fan adapter |
| 4 | M3 × 16 | 4010 fan + carriage to the toolhead (replace the stock fan screws) |
| 1 | M3 × 16 | Nozzle wiper to dock |
| 2 | M5 × 12 (2020) or M5 × 14/16 (3030) + T-nuts | Dock to frame, one screw into each of two faces of the extrusion |

Any screw head type works. The reference build uses socket head cap screws for M3 and flat heads for M5.

---

## 7. Assembly, in order

1. **Prepare the printed parts.**
   - Fit the heat-set inserts.
   - Fit the magnets, after checking polarity. They are press-fit on the reference build; glue also works.
   - Press 3 pins into the carriage and 2 into the dock.
2. **Carriage onto the toolhead.** Remove the toolhead's 4010 hotend fan and fit it into the carriage. Screw fan and carriage back where the fan was, with 4 × M3 × 16.
3. **Build the tool.**
   - Stack fan adapter → hotend → washers → toolplate and fix with 2 × M3 × 20. Push the hotend against the L ridge before tightening.
   - Fix the 3010 fan to the adapter.
   - Index the toolplate attachment against the L ridge and fix it with 2 × M3 × 10.
   - Run the PTFE tube into the hotend.
4. **Dock.**
   1. Tighten the 2 locking screws against the dock pins.
   2. Mount the wiper at its **lowest** position, so it stays out of the way during setup.
   3. Mount the dock on the frame with the M5 screws slightly loose.
   4. **Z alignment:** put the Dormouse on the carriage and index it into the dock, tapping the dock until its pins line up with the attachment's holes and the tool sits fully home. Tighten the M5 screws. Back off and re-engage to check.
   5. After the X/Y dock position is set in Klipper, raise the wiper to the Dormouse nozzle's height and tighten it.

The dock's Z position is set by hand only. Klipper never moves the toolhead in Z to meet the dock, because on a moving-bed printer the toolhead's height is fixed. The dock's X/Y position is found in Klipper (`klipper_notes.md` section 7.4): a rough value from step counting, then fine-tuning by eye.

---

## 8. Electronics

Board, extruder and wiring are the user's choice, and the docs assume the user can wire a Klipper board. The Dormouse needs:

- an extruder stepper (bowden extruder on the frame)
- a heater output and a thermistor input (TZ E3 2.0 heater and thermistor)
- a fan output for the 3010 hotend fan, run as a `heater_fan`
- optionally, a filament sensor input

The Dormouse has no part-cooling fan of its own. Its cable has to reach the tool in every position the carriage takes while the Dormouse is on it, and must not drag it off the coupling.

---

## 9. Klipper, in brief

Full detail is in `klipper_notes.md`. The key ideas:

- The Dormouse is `[extruder1]`, and `T0`/`T1` macros do the tool change.
- `printer.cfg` only gets `[include dormouse/dormouse.cfg]`.
- While the Dormouse is active, a gcode offset (`nozzle_x/y/z`) shifts everything so the slicer's toolpaths land under its nozzle. On the reference build, the Dormouse nozzle sits 44.84 mm towards −Y of the main nozzle and 6.575 mm lower.
- The dock position values are machine coordinates of the main nozzle with no offset active.
- `backoff_x/y` (15/15) and `exit_x` (25) are fixed by the Dormouse's geometry. Only their signs change, for a mirrored dock.
- The config is board-agnostic (`REPLACE_*` placeholders in `generic/dormouse.cfg`). It is a starting point that each user finishes and checks on their own printer.

---

## 10. Adapting it

**Other toolheads.** The carriage is clamped between the toolhead and its 4010 hotend-cooling fan, so almost any toolhead that cools its hotend with a 4010 should be able to use the Dormouse. It has only been tested on the Rat Rig toolhead. Things to check on another toolhead:
- that the carriage clears the toolhead body and its other fans, and the 4 fan screw holes line up
- that the Dormouse nozzle hangs below the main nozzle by a sensible amount; the Z offset handles either sign, but the parked tool must not hit the print
- that the toolhead's cables, probe and part-cooling ducts don't collide with the Dormouse or the dock

**Other printers.**
- **Moving-bed printers only.** The bed must move in Z and the toolhead must not (V-Core, Voron Trident, VZbot and similar). Flying-gantry printers (Voron 2.4) and i3-style printers would need a Z move to the dock height before every pickup and park, and protection against hitting the print. That is not supported in v0.1.
- **Frame:** docks for 2020/2040 and 3030 extrusion. Another frame needs a new mount; the dock geometry above it can stay the same.
- **Dock position:** the dock must sit where the carriage can reach it, with room for the staging and exit moves (`backoff`, `exit` distances).
- **Usable bed area:** the Dormouse can't reach the whole bed, because its offset shifts the area it can print in (about 45 mm in Y on the reference build).

**Modifying parts.** Edit `Dromouse.skp` in SketchUp, or import the STLs/OBJ into other CAD as meshes. If the coupling hole shape changes, regenerate the fit coupon to match (the reference bodies in the coupon folder show the current shapes).

---

## 11. Known limitations (v0.1)

- **Klipper config:** a starting point, derived from the reference build; board, pins and tuning are set and checked per printer.
- **Printers:** moving-bed Z printers only.
- **Toolheads:** only tested on the Rat Rig toolhead.
- **3030 dock:** untested.
- **Bed reach:** the Dormouse can't reach the whole bed.
- **Untuned on the reference build:** pressure advance, load/unload temperatures and `rotation_distance`.
- **After a restart:** tool state is forgotten unless `persist_tool_state` is enabled.
- **Filament auto-load:** auto-load on insert hasn't been confirmed on hardware.

---

## 12. Notes for AI assistants

1. **Ask before assuming.** Board, extruder, toolhead, frame size, dock side and slicer all vary between users. Ask, or ask for a photo, rather than taking the reference build's values.
2. **Reference values are examples only.** Offsets, dock coordinates, bowden length and temperatures belong to one printer.
3. **Hole compensation is per side** in OrcaSlicer and on the coupon labels. Don't double or halve it.
4. **The coupon must be printed with compensation at 0.** A reading taken with compensation already on is wrong.
5. **C and T fits are different on purpose.** Carriage and dock holes are press fits; toolplate holes are sliding fits. The attachment's dock-pin holes are loose by design and don't need tuning.
6. **The precise location is the coupling, not the dock.** Nozzle-to-nozzle repeatability problems point to the carriage/toolplate fit, magnets, or a loose hotend or carriage. Pickup/park failures point to the dock position or alignment.
7. **Dock Z is mechanical.** Never suggest a Z move in the macros to meet the dock on a moving-bed printer; re-align the dock by hand instead.
8. **Sign conventions.** For anything to do with offsets or dock directions, follow `klipper_notes.md` sections 3 and 4. Most "it went the wrong way" problems are a sign.
9. **Printed-part tolerances are the user's business.** The fit coupon exists so each user tunes their own; don't second-guess clearances in the model.
10. **Licence.** The project is CC BY-NC-SA 4.0 and includes or modifies Rat Rig Toolhead V1.0 files (Rat Rig, Lda., also CC BY-NC-SA 4.0). Derivatives must keep attribution, stay non-commercial and use the same licence.

---

## 13. Mechanical troubleshooting

| Symptom | Likely cause |
|---|---|
| Dormouse wobbles on the carriage | T holes too loose (re-check with the coupon), carriage screws loose, or a magnet not seated |
| Toolplate needs force to go onto the pins, or doesn't seat fully | T holes too tight, or elephant's foot / burrs at the hole entry |
| Carriage pins loose or pushed out | C holes too loose; re-print the carriage with the coupon's C value |
| Tool drops during travel | Engagement incomplete at pickup (`dock_y`), weak or wrongly oriented magnets, or travel accelerations too high |
| Tool follows the carriage at park | The attachment wasn't fully on the dock pins in X (`dock_x`), `backoff_y` too small, or carriage magnets stronger than the dock's hold |
| Carriage hits the tool or dock at pickup | Dock X/Y position, dock not aligned in Z, or the dock has moved on the extrusion |
| Dormouse prints shift between pickups | Coupling fit, a loose hotend (re-seat it against the L ridge), or a loose carriage |
| Nozzle catches on the wiper | Wiper too high; it should be at the Dormouse nozzle's height and no higher |
| Main nozzle or ducts hit the parked Dormouse | Dock too close to the print area, or the toolhead differs from the Rat Rig one (section 10) |

For firmware-side problems (offsets, macros, temperatures), see `klipper_notes.md` section 13.
