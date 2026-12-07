# Dormouse

<p align="center">
  <img src="docs/images/photos/dormouse_deployed.jpg" width="85%" alt="Dormouse picked up by the main toolhead">
</p>

<!-- Your note to the reader goes here. Replace the placeholder line below. Anything inside these comment markers is not shown on GitHub. -->
For awhile now I've wanted to equip my printers with a second extruder for support material. The current offerings require too much of a change, and my current toolhead is excellent as it is. the Dormouse is a different kind of tool changer, and Aux hotend if you will. It adds minimal weight to the main tool, allowing you to keep all the performance of the base printer, and only picks up the aux tool when needed. the bowden set up allows a simple but robust mounting system. 

My intital target was to do support material reliably, but it turned out robust enough as a general toolchanger. with some modifications to the dock you can mount multiple aux tools ala INDX, but that hasnt been fleshed out yet. The Dormouse will technically fit on any printer that uses a 4010 fan for its hotend, its carriage is easily moddable and will work as long as you keep the pin and magnet positions. my own printers use the ratrig toolhead, but use 2040 extrusion. Ive included a dock for 3030 extrusion though i cant try it out myself. 

The actual design and testing was done by myself (a human) but i have dependent extensively on claude to collate this repo. I have included dormouse_notes.md that you can feed claude to help you get started. Feel free to reach out with any questions. 



## What it is

An auxiliary, dockable bowden hotend for Klipper printers with a moving bed, built on a RatRig V-Core 3.1. It mounts on the toolhead's 4010 hotend fan, so it suits almost any toolhead that uses one. The main toolhead picks the Dormouse up from a dock, prints with it, and parks it again. 

> **Status: v0.1, working but not polished.** It runs on my printer. See [Known limitations](#known-limitations).

> **Using an AI assistant?** Give it [dormouse_notes.md](dormouse_notes.md) (the whole project) and, for the firmware, [klipper_notes.md](klipper_release/klipper_notes.md).

<p align="center">
  <img src="docs/images/photos/dormouse_docked.jpg" width="45%" alt="Dormouse parked in its dock beside the main toolhead">
</p>
<p align="center"><em>parked in the dock.</em></p>

### Example prints

<p align="center">
  <img src="docs/images/photos/print_abs_hips_1.jpg" width="19%" alt="ABS part with HIPS support interface, view 1"> 
  <img src="docs/images/photos/print_abs_hips_2.jpg" width="19%" alt="ABS part with HIPS support interface, view 2"> 
  <img src="docs/images/photos/print_abs_hips_3.jpg" width="19%" alt="ABS part with HIPS support interface, view 3"> 
  <img src="docs/images/photos/print_abs_hips_4.jpg" width="19%" alt="ABS part with HIPS support interface, view 4"> 
  <img src="docs/images/photos/print_abs_hips_5.jpg" width="19%" alt="ABS part with HIPS support interface, view 5">
</p>
<p align="center"><em>ABS part (black, main hotend) with a HIPS support interface (white, Dormouse), before the supports are removed.</em></p>

<p align="center">
  <img src="docs/images/photos/print_alignment_test_1.jpg" height="360" alt="Two-tool alignment test, side view">
  <img src="docs/images/photos/print_alignment_test_2.jpg" height="360" alt="Two-tool alignment test, alternating layers">
</p>
<p align="center"><em>Alignment test: alternating layers from the two tools.</em></p>

## Contents

- [Files](#files)
- [What you need](#what-you-need)
- [Printing the parts](#printing-the-parts)
- [Tuning the pin coupling (fit coupon)](#tuning-the-pin-coupling-fit-coupon)
- [Assembly](#assembly)
- [Klipper setup](#klipper-setup)
- [Known limitations](#known-limitations)
- [Licence](#licence)
- [Credits](#credits)

## Files

| Path | What it is |
|---|---|
| `stl/` | The parts to print, in print orientation |
| [`stl/Hole Calibration coupon/`](stl/Hole%20Calibration%20coupon/) | Fit coupon for tuning the pin holes, with its source files (see [below](#tuning-the-pin-coupling-fit-coupon)) |
| `Dromouse.skp` | The original SketchUp model of every part, for anyone who wants to modify the design |
| `klipper_release/` | Klipper config and documentation (see [Klipper setup](#klipper-setup)) |
| `assembly/` | The whole assembly: `dormouse_assembly.obj` (2020 and 3030 versions, plus the parts in print orientation), the parts as STLs in their assembled position (`parts_2020/`, `parts_3030/`), and the Fusion render scene |
| `docs/images/` | Renders and photos used in this README |
| [`dormouse_notes.md`](dormouse_notes.md) | The whole project explained in depth (design, assembly, adapting it, troubleshooting), written so you can hand it to an AI assistant and ask it about the project |

## What you need

**Main components**

| Qty | Part | Used in |
|---|---|---|
| 1 | TZ E3 2.0 hotend | Dormouse hotend |
| 1 | 3010 fan | Dormouse hotend cooling |
| 1 | Bowden extruder with its motor | Dormouse extruder (your choice, see below) |
| 1 | Klipper-supported board | Dormouse MCU (your choice; I used a BTT SKR Pico as a second MCU) |
| – | PTFE tube, 4 mm OD | bowden from the Dormouse extruder to the hotend (about 750 mm on my printer) |
| 1 | Bambu Lab A1 nozzle wiper silicone brush (commonly sold on AliExpress) | nozzle wiper |

**Pins and magnets**

| Qty | Part | Used in |
|---|---|---|
| 5 | Dowel pin Ø3 × 30 mm (Misumi MS3-30) | 3 × carriage (toolhead coupling), 2 × dock |
| 8 | Neodymium magnet Ø6 × 4 mm | 3 × carriage, 3 × toolplate, 1 × toolplate attachment, 1 × dock |

**Fasteners**

Any head type works in every position. I used socket head cap screws for all M3 and flat-head screws for the M5.

| Qty | Part | Used in |
|---|---|---|
| 7 | M3 heat-set insert, 4 mm long, 4.5 mm OD | 2 × dock, 1 × nozzle wiper, 4 × toolplate |
| 2 | M3 × 10 | dock locking screws |
| 1 | M3 × 16 | nozzle wiper to dock |
| 2 | M3 × 10 | toolplate attachment to toolplate |
| 2 | M3 × 20 | hotend fan adapter + hotend to toolplate |
| 2 | M3 washer, DIN 9021 (large OD) | spacers between hotend and toolplate; optional, any washer that fits will do |
| 2 | M3 × 12 or M3 × 14 | 3010 fan to hotend fan adapter (the adapter has 3 holes; 2 screws are enough) |
| 4 | M3 × 16 | 4010 fan + carriage to the RatRig toolhead (replace the stock fan screws) |
| 2 | M5 × 12 + M5 T-nut for 2020 | dock to frame, 2020 dock (one screw into each of two faces of the extrusion) |
| 2 | M5 × 14 or M5 × 16 + M5 T-nut for 3030 | dock to frame, 3030 dock (one screw into each of two faces of the extrusion) |

The carriage mounts using the RatRig toolhead's existing 4010 hotend fan. Remove the fan, fit it into the carriage, and screw the assembly back where the fan was. No extra fan is needed.

The Rat Rig toolhead itself (Rat Rig Toolhead V1.0 and its toolhead plate) isn't part of the Dormouse build: print or buy it as usual from [Rat Rig](https://wiki.ratrig.com/products/v-core-3-1/rat-rig-toolhead-v1-0). The assembly files and the SketchUp model include it, in places modified, for reference (see [Licence](#licence)).

**Extruder, board and wiring are up to you.** Any extruder set up as a bowden will work; mine is a repurposed Ender-3-style bowden extruder mounted on the frame. The TZ E3 2.0 comes with its heater and thermistor: wire them, the extruder motor, the 3010 fan and (optionally) a filament sensor to your board like any other extruder, and put the pin names into the Klipper config.

<p align="center"><img src="docs/images/photos/bowden_extruder.jpg" width="300" alt="Bowden extruder mounted on the printer frame"></p>
<p align="center"><em>The bowden extruder on the reference build, for illustration only.</em></p>

## Printing the parts

All STLs directly in `stl/` are already in their print orientation. Print one of each, with only one dock: 2020 *or* 3030. The fit coupon is in its own subfolder (next section).

| File | Size (mm) | Coupling holes | Notes |
|---|---|---|---|
| `carriage.stl` | 52 × 57 × 16 | yes, C fit (pins pressed in) | |
| `toolplate.stl` | 52 × 61 × 7 | yes, T fit (mates with carriage pins) | |
| `toolplate_attachment.stl` | 47 × 12 × 32 | no (dock pin holes are a loose fit by design) | secured with screws |
| `dock_2020.stl` | 154 × 36 × 46 | yes, C fit (pins pressed in) | for 2040/2020 extrusion |
| `dock_3030.stl` | 161 × 46 × 46 | yes, C fit (pins pressed in) | for 3030 extrusion, **untested** |
| `hotend_fan_adapter.stl` | 36 × 41 × 4 | no | |
| `nozzle_wiper.stl` | 23 × 17 × 12 | no | |

**Material:** use a heat-resistant filament. The Dormouse sits right next to both hotends. I printed everything in ABS-GF.

**Settings I used**, as a starting point: 0.5 mm line width, 4 walls, 5 top and 5 bottom layers, 35 % full honeycomb (hexagon) infill. Speeds, temperatures and cooling are up to you and your printer.

<p align="center">
  <img src="docs/images/photos/printed_parts.jpg" width="35%" alt="Freshly printed parts on the build plate">
  <img src="docs/images/photos/printed_parts_2.jpg" width="47%" alt="Freshly printed parts, second view">
</p>

Slice the parts in **OrcaSlicer**. The coupling holes are tuned with Orca's *X-Y hole compensation*, which other slicers either lack or apply differently (see [Slicer notes](#slicer-notes)).

Before printing the carriage and toolplate parts, print the fit coupon below and set your hole compensation from it.

## Tuning the pin coupling (fit coupon)

The Dormouse locates on the toolhead with 3 mm dowel pins in triangular holes. Each hole contacts the pin on three flat faces. How well these fit depends on your printer, filament and settings, so instead of guessing, print the coupon and read off the right setting.

There are two kinds of hole:

| Row | Hole | Wanted fit |
|---|---|---|
| **C**: carriage | Pin is pressed in and stays put | Snug. The pin goes in with firm pressure and does not fall out. |
| **T**: toolplate | Pin is in the part that docks and undocks | Just right. The pin slides in fully with no noticeable play and no force. |

### 1. Print the coupon

File: [`stl/Hole Calibration coupon/dormouse_fit_coupon.stl`](stl/Hole%20Calibration%20coupon/dormouse_fit_coupon.stl), 96 × 40 × 10 mm.

- Print it **flat, labels facing up**. Don't rotate it: the holes should be vertical, like the holes in the real parts.
- Set **X-Y hole compensation to 0** for the coupon. It measures your printer as-is, so any existing compensation would give a wrong reading.
- Use the **same filament, nozzle, layer height, wall settings and speeds** as you'll use for the Dormouse parts.

Each row has 11 holes. The number under each hole is its size change **per side**, in hundredths of a millimetre: `-10` is 0.10 mm smaller per side than nominal, `0` is nominal, `+6` is 0.06 mm bigger per side. The chamfered corner is bottom-left when the labels read correctly.

### 2. Test the fit

Insert a 3 mm dowel pin into each hole from the **top (labelled) face**, which is the entry side of the hole.

- In the **C** row, find the smallest hole the pin presses into fully with firm pressure.
- In the **T** row, find the hole where the pin slides fully in with no play.

### 3. Set the compensation

Divide the label by 100 and enter that as **X-Y hole compensation** in OrcaSlicer (Process → Quality → Precision). Orca applies this value per side, the same way the coupon labels work.

| Coupon label | Orca X-Y hole compensation |
|---|---|
| -4 | -0.04 mm |
| 0 | 0 mm |
| +6 | 0.06 mm |

Both rows usually agree, since they come from the same printer. If they don't, set the value per object in Orca: give the carriage parts the C value and the toolplate part the T value.

### Things to know

- **Compensation applies to every hole in the part**, not only the pin holes, so screw and clearance holes move by the same amount. At these values that's normally harmless.
- To change the coupon's sizes or spacing, regenerate it with `dormouse_fit_coupon.py` (see [Coupon source files](#coupon-source-files)) rather than editing the STL.

### Slicer notes

- **OrcaSlicer**: recommended. *X-Y hole compensation* works on holes of any shape, and the value is per side.
- **Bambu Studio**: its hole compensation is documented as working only on round holes, so it may skip the triangular pin holes. Check the sliced preview, or slice these parts in Orca.
- **PrusaSlicer**: no hole-only compensation. *XY size compensation* changes the outside of the part too.
- **Cura**: *Hole Horizontal Expansion* works on closed holes of any shape. Set *Hole Horizontal Expansion Max Diameter* above 5 mm so the pin holes are included. Not tested with the Dormouse; check whether your Cura version applies the value per side.

### Coupon source files

All in [`stl/Hole Calibration coupon/`](stl/Hole%20Calibration%20coupon/):

| File | What it is |
|---|---|
| `dormouse_fit_coupon.stl` | The coupon to print |
| `dormouse_fit_coupon.step` | Neutral CAD format, for importing into other CAD programs |
| `dormouse_fit_coupon.f3d` | Fusion archive of the coupon as released |
| `dormouse_fit_coupon.py` | Fusion script that generates the coupon |
| `dormous v2 Carriage cut out.stl`, `dormous v2 toolplate cut out.stl` | Reference only: the carriage (C) and toolplate (T) pin-hole shapes as solid bodies, exported from the original SketchUp model. The coupon's hole profiles were built from these. They are at their SketchUp coordinates, not on the bed |

To make a variant (different step, range, plate size or hole geometry), edit the values in the `DEFAULTS` list at the top of `dormouse_fit_coupon.py`. Then run the script in a **new, empty** Fusion design (*Utilities → Scripts and Add-Ins*). It stores the values as `fc_*` user parameters for reference, but the geometry is built by the script, so changing a parameter in an existing design does not update it. Re-run the script instead.

## Assembly

![Render: the Dormouse docked, with the RatRig toolhead (grey) picking it up](docs/images/overview.png)

In the renders, red parts are printed, grey is the RatRig toolhead, and steel/aluminium are bought parts. Screws and magnets are not drawn; see [What you need](#what-you-need).

### 1. Prepare the printed parts

- **Heat-set inserts** (M3, 4 mm long, 4.5 mm OD): 4 in the toolplate, 2 in the dock, 1 in the nozzle wiper.
- **Magnets** (Ø6 × 4 mm): 3 in the carriage, 3 in the toolplate, 1 in the toolplate attachment, 1 in the dock. Before fixing them, check the polarity so that the carriage magnets **attract** the toolplate magnets, and the dock magnet attracts the toolplate attachment magnet. I press-fitted them; glue works too.
- **Dowel pins** (Ø3 × 30 mm): press 3 into the carriage and 2 into the dock. These are the snug (C) holes from the [fit coupon](#tuning-the-pin-coupling-fit-coupon).

<p align="center"><img src="docs/images/photos/assembly_magnets_inserts.jpg" width="45%" alt="Carriage and toolplate with magnets, heat-set inserts and pins fitted"></p>

### 2. Carriage onto the RatRig toolhead

Remove the toolhead's 4010 hotend fan, fit it into the carriage, then screw fan and carriage back where the fan was with **4 × M3 × 16**.

The carriage's three pins locate in the triangular holes in the toolplate, and its three magnets hold the tool on:

![Toolhead and carriage pulled back from the Dormouse tool: carriage face with pins](docs/images/coupling_carriage_side.png)
![The toolplate face that mates with the carriage](docs/images/coupling_toolplate_side.png)

### 3. Build the tool

![Tool parts exploded: toolplate, toolplate attachment, hotend, fan adapter, 3010 fan, PTFE](docs/images/tool_exploded.png)

1. **Hotend.** Stack hotend fan adapter → TZ E3 2.0 hotend → DIN 9021 M3 washers → toolplate, and fix with **2 × M3 × 20** into the toolplate's inserts. Push the hotend against the toolplate's L-shaped ridge before tightening. The washers only space the hotend off the toolplate, so any washer that fits will do.
2. **Fan.** Fix the 3010 fan to the fan adapter with **2 × M3 × 12** (or 14). The adapter has 3 holes; 2 screws are enough.
3. **Toolplate attachment.** Index it against the L-shaped ridge and fix it with **2 × M3 × 10** into the toolplate's inserts.
4. **PTFE.** Run the bowden tube into the hotend.

<p align="center">
  <img src="docs/images/photos/assembly_toolplate_washers.jpg" width="24%" alt="Toolplate with M3 washers in place">
  <img src="docs/images/photos/assembly_no_hotend.jpg" width="24%" alt="Toolplate with the attachment fitted, before the hotend">
  <img src="docs/images/photos/assembly_no_fan.jpg" width="24%" alt="Tool with the hotend fitted, before the fan">
  <img src="docs/images/photos/assembly_complete.jpg" width="24%" alt="Completed tool">
</p>
<p align="center"><em>Left to right: washers on the toolplate; toolplate attachment fitted, no hotend; hotend fitted, no fan; complete.</em></p>

### 4. Dock

![Dock with the nozzle wiper and dock pins pulled out](docs/images/dock_exploded.png)

1. **Pin locks.** With the 2 dowel pins in the dock (step 1), tighten the **2 × M3 × 10** locking screws into the dock's inserts. They clamp the pins in place.
2. **Wiper.** Fit the Bambu A1 silicone brush into the nozzle wiper. Attach the wiper to the dock with **1 × M3 × 16** into the wiper's insert, at its **lowest position** so it stays out of the way while you set up the dock.
3. **Mount.** Fix the dock to the frame with **2 × M5** and T-nuts, one into each of two faces of the extrusion: M5 × 12 for 2020/2040, M5 × 14 or 16 for 3030. Leave the screws **slightly loose** for the Z alignment below.
4. **Z alignment.** Put the Dormouse on the carriage and index it into the dock, tapping the dock until its pins line up with the holes in the toolplate attachment and the tool sits fully home. Tighten the M5 screws, then back the carriage off and re-engage to check.
5. **Later, after the dock position is set in Klipper** (see [Klipper setup](#klipper-setup)): slide the wiper up to the height of the Dormouse nozzle and tighten it.

<p align="center">
  <img src="docs/images/photos/dock_nozzle_wiper.jpg" width="35%" alt="Nozzle wiper with silicone brush on the dock">
  <img src="docs/images/photos/dock_z_alignment.jpg" width="35%" alt="Tapping the dock with a soft mallet to align it in Z">
</p>
<p align="center"><em>Left: the nozzle wiper. Right: tapping the dock into Z alignment.</em></p>

The two dock versions differ only in the frame mount:

![2020/2040 dock (left) and 3030 dock (right)](docs/images/docks_2020_3030.png)

## Klipper setup

The Klipper config is in [`klipper_release/`](klipper_release/). It is board-agnostic: `generic/` is the starting point, with a placeholder for every pin and value, and `example_purple/` is the same config filled in for my printer as a worked example. In short:

1. Copy `klipper_release/generic/` into your Klipper config folder as `dormouse/`.
2. Add one line to `printer.cfg`: `[include dormouse/dormouse.cfg]`. Nothing else Dormouse-related goes there.
3. Fill in `dormouse.cfg` (MCU, pins, stepper driver, PID) and `dormouse_settings.cfg` (dock position, offset, speeds, your own gcode hooks).
4. Find the dock's X/Y position (step counting, then by eye), raise the nozzle wiper to the Dormouse nozzle's height, then tune the nozzle offset.
5. Set the slicer's tool change gcode to `T[next_extruder]` (OrcaSlicer) or `T[new_tool]` (Simplify3D).

Full instructions: [klipper_release/README.md](klipper_release/README.md). Every setting, macro and the tool change sequence are explained in [klipper_notes.md](klipper_release/klipper_notes.md), written so you can hand it to an AI assistant together with your own `printer.cfg`.

**Before you start:** this assumes you're comfortable with Klipper: wiring a board, writing pin definitions, and checking a new config before trusting it. The macros come from the config running on my printer, and the dock-finding procedure was worked out on it, but your board, wiring and printer are your own, so the config can only be finished and proven on your machine. Treat the first tool changes as a test: run them slowly and watch them.

## Known limitations

- **The Klipper config is a starting point, not plug-and-play.** It's derived from the config on my printer; board, pins and tuning are yours to set and check.
- **Moving-bed Z printers only** (the bed moves in Z, the toolhead doesn't). Flying-gantry printers such as the Voron 2.4 aren't supported.
- **Only tested on the Rat Rig toolhead.** The carriage mounts on the toolhead's 4010 hotend-cooling fan, so almost any toolhead that cools its hotend with a 4010 should be able to use the Dormouse.
- **The 3030 dock is untested.** I run 2040.
- **The Dormouse can't reach the whole bed.** Its nozzle offset shifts its usable area (about 45 mm in Y on my printer).
- **Pressure advance, load/unload temperatures and `rotation_distance` are not yet tuned** on my printer. Don't copy those values from the example.
- **Tool state is forgotten on a Klipper restart** unless you enable `persist_tool_state`.
- **Auto-load on filament insert** hasn't been confirmed on hardware.

## Licence

This project, CAD and Klipper config alike, is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/): you may share and modify it with attribution, for non-commercial use, and you must release modifications under the same licence. See [LICENSE](LICENSE).

Note that the non-commercial clause makes this "open, non-commercial" rather than open source in the OSI sense.

### Rat Rig attribution

This project includes or modifies files from the [Rat Rig Toolhead V1.0](https://wiki.ratrig.com/products/v-core-3-1/rat-rig-toolhead-v1-0) by **Rat Rig, Lda.**, available in the [RatRig-PrintedParts](https://github.com/Rat-Rig/RatRig-PrintedParts) repository. Licensed under the [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/) license.

## Credits

- Filament load/unload macro flow inspired by the Orbiter filament sensor macros.
- Designed around the Rat Rig Toolhead V1.0 by Rat Rig, Lda. (see [Licence](#licence)).
