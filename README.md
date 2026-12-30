# Flatpack2 HE rear case

3D-printable rear case for the **Eltek Flatpack2 HE 48V/2000W** rectifier, with the
[neggles/flatpack2-adapter](https://github.com/neggles/flatpack2-adapter) PCB mounted inside.

![Exploded view](preview/exploded.png)

| Assembled | Rear |
|---|---|
| ![Assembled](preview/assembled.png) | ![Rear](preview/rear.png) |

- Enclosed mains section with an M20 cable gland and an internal wall between mains and low voltage
- Openings for an Amass XT60PW (or TE ELCON Mini) DC connector and a 3.5 mm CAN terminal
- Vents for the PSU's exhaust air, no supports needed, parametric CadQuery source

> **Status: untested design.** Fit has only been checked in CAD; no print has been verified yet.
> The PCB's position relative to the PSU was estimated from a photo (about ±1 mm), so print `fit_test.stl` first.

> **Warning: mains voltage and high DC current.** Build this only if you are competent to work on mains wiring.
> The case is not certified and has had no thermal or electrical safety testing. Use at your own risk.

The case grips the last 15 mm of the PSU and extends 72 mm behind it.

## Print
| File | Size (mm) | Notes |
|---|---|---|
| `stl/fit_test.stl` | 53 x 120 x 12 | **Print first** (about 15 cm3) |
| `stl/base.stl` | 87 x 120 x 45 | floor down |
| `stl/lid.stl` | 87 x 114 x 36 | already flipped, top face on the bed |
| `stl/front_foot.stl` | 22 x 114 x 15 | levels the front of the PSU |
| `stl/shims.stl` | - | 4 x 1.0 mm and 8 x 0.4 mm |

PETG, ASA or ABS, preferably flame-retardant (V-0). Not PLA: PSU exhaust air passes through the case.
0.2 mm layers, 4 walls, 30 % infill, no supports.

## Hardware
- 4x M2.5x8 screws (PCB), 5x M3x10 countersunk (lid), 2x M3x8 blunt-tipped (side clamps)
- M20 cable gland, 3-core mains cable (1.5 mm2), 10 mm stick-on feet

## Check with the fit test
Plug the PCB into the PSU and slide the assembly into the test part. Check:
1. PSU width (`PSU_W`) - it should slide in with slight play.
2. The four PCB holes line up (`PSU_YOFF` sideways, `PSU_REAR` in depth).
3. The gap between standoffs and PCB (`PCB_TOP`): 1.0 mm nominal, filled with shims.

If something is off, change the value at the top of `flatpack2_case.py` and run it again.

## Assemble (mains unplugged)
1. Screw the PCB into the base on its shims.
2. Feed the mains cable through the gland and wire the plug. L is the outermost pin, earth the middle,
   N the inner pin; confirm against the board print. Push it on and tighten the gland.
3. Slide the PSU in from the front until the PCB seats fully.
4. Fit the lid. Tighten the side clamp screws lightly; they must only press on the metal, never pierce it.
5. Before first power-up, check continuity from the earth pin of the mains plug to the PSU's metal case.

Keep the vents clear. DC polarity on the case follows the PCB netlist: + next to CAN, - on the outside (the TE connector also has earth in the middle).

## DC connector
The files are built for an Amass XT60PW (`DC_CONN = "XT60PW"`). For the TE ELCON Mini set `DC_CONN = "TE"` and re-run.
The board's footprint is for the **XT60PW-M** (male). An XT60PW-F fits the same holes, but its pin order is mirrored,
so its moulded + and - would be swapped. Check polarity with a multimeter before connecting anything.
Solder the XT60 before screwing the PCB into the base; it drops in from above and the lid tab closes the gap over it.

## Rebuild from source
```
pip install cadquery
python flatpack2_case.py
```
All dimensions are parameters at the top of the script. Output goes to `stl/` and `step/`.

## Credits and sources
- Adapter PCB: [neggles/flatpack2-adapter](https://github.com/neggles/flatpack2-adapter) (CC BY-SA 4.0). Board outline, hole and
  connector positions come from its KiCad files; its connector models appear in the preview images. No PCB files are included here.
- PSU size: [Eltek datasheet](https://cdn.shopify.com/s/files/1/0036/9413/3297/files/Datasheet_Flatpack2_48V_HE_Rectifiers_WEB.pdf),
  cross-checked against [LekhaLug/flatpack2-he-2000-psu](https://github.com/LekhaLug/flatpack2-he-2000-psu)
- XT60PW size: [Amass datasheet](https://static.chipdip.ru/lib/583/DOC047583448.pdf)

## License
Copyright (c) 2026 [ismal](https://github.com/ismal). Licensed under
[Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) (see [LICENSE](LICENSE)):
reuse and modify it, including commercially, as long as you give credit and share changes under the same license.

Not affiliated with Eltek, Delta or Amass. Designed with the help of Claude Code.
