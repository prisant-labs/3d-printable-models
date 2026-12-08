# Pool skimmer basket

[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg)](LICENSE)
[![OpenSCAD 2021.01+](https://img.shields.io/badge/OpenSCAD-2021.01%2B-f9d72c.svg)](https://openscad.org/downloads.html)

A parametric replacement basket for an in-ground pool skimmer, written in OpenSCAD. The diameters, height, walls, hole pattern and fit are all Customizer settings. One end of the basket detaches, so that every part prints flat on the bed.

![The basket the right way up, with its rim at the top and square holes all around](docs/hero.png)

```
pool-skimmer-basket.scad   the model
tools/verify.py            renders every configuration and measures the meshes
tools/customizer.py        checks the Customizer parameters against the house style
tools/render_images.py     regenerates the pictures in docs/
tools/check_readme.py      checks this README against the model
docs/                      images used by this README
LICENSE                    CC BY-NC 4.0
```

This folder is one model in the Prisant Labs collection, [prisant-labs/3d-printable-models](https://github.com/prisant-labs/3d-printable-models), and the paths above are relative to `models/pool-skimmer-basket/`.

---

## Contents

- [What it makes](#what-it-makes)
- [Gallery](#gallery)
- [Quick start](#quick-start)
- [Requirements](#requirements)
- [Presets](#presets)
- [Parameters](#parameters)
- [Printing](#printing)
- [Design notes](#design-notes)
- [How it is verified](#how-it-is-verified)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License and attribution](#license-and-attribution)
- [Changelog](#changelog)

---

## What it makes

A basket that sits in the skimmer's opening, hangs from its rim, and catches leaves while water passes through its holes.

- **Any round basket size.** Top diameter, bottom diameter and height are separate settings, so the wall can taper or run straight.
- **Square side holes in rows, and a grid of square holes in the base.** Each hole is cut at exactly the size you set.
- **A detachable base or a detachable rim.** The basket prints upside down on its rim with the base printed separately, or upright with the rim printed separately. Either way, nothing needs supports to hold up a flat floor or an overhanging rim.
- **A fit that you can tune.** `Fit_clearance` sets the gap between the detachable part and its seat.
- **Fit tests.** Three short sections check the fits before you spend a full basket's filament.
- **Guards.** A value that would break the part stops the render with a sentence that names the setting, its value and the limit.

The first basket was made to replace skimmer basket part R38013A, which is also listed as V38-135 and V38-136. Those part numbers are unverified: nobody has yet checked their dimensions against this model's settings. Measure your old basket before you print.

---

## Gallery

Every picture here is rendered from the current `.scad` by `tools/render_images.py`, so none of them can drift from what the model makes.

**What the settings can change.** These four baskets are drawn at the same scale, each with its detachable base in place. They show the range of the Customizer, not the sizes of real skimmers, so measure your own skimmer before you print.

![Four skimmer baskets at the same scale: the default size, a wider and shallower basket with larger holes, a taller straight-sided basket with slotted holes, and a smaller basket with a wider rim](docs/gallery/variations.png)

**Both parts as they print.** With a detachable base, the basket prints upside down on its rim and the base prints flat, nested inside the rim end. With a detachable rim, the basket prints upright and the rim prints flat around its foot.

![The two modes side by side: the upside-down basket with its base nested inside, and the upright basket with its rim around it](docs/gallery/modes.png)

**The fit tests.** Each one is a short section of the real part, in the same orientation, so it fits exactly as the full part will.

![The basket seat, detachable part and skimmer rim fit tests](docs/gallery/fit-tests.png)

---

## Quick start

### OpenSCAD desktop

Open `pool-skimmer-basket.scad` in OpenSCAD, then open **Window > Customizer**. Set the three sizes on the **Basket size** tab, choose what to export on the **Part** tab, then render with **F6** and export with **F7**.

### Command line

```bash
openscad -o basket.stl \
  -D Top_diameter=185 -D Bottom_diameter=183 -D Basket_height=195 \
  pool-skimmer-basket.scad
```

Export the detachable part, or a fit test, with `Part_to_print`:

```bash
openscad -o base.stl -D 'Part_to_print="Detachable part only"' pool-skimmer-basket.scad
openscad -o seat-test.stl -D 'Part_to_print="Fit test - basket seat"' pool-skimmer-basket.scad
```

`-D` values are OpenSCAD expressions, so a string keeps its double quotes inside the shell quotes. A checkbox takes `true` or `false` without quotes. On Windows, call `openscad.com` rather than `openscad.exe`, so that messages print to the console.

### MakerWorld Parametric Model Maker

Not listed yet. The Customizer follows the conventions that the Parametric Model Maker reads, but no upload has been tested.

---

## Requirements

| | |
|---|---|
| OpenSCAD | 2021.01 or newer. Tested on 2021.01 and on a 2025.12 development snapshot. |
| Libraries | None. |
| Tools (optional) | Python 3.10 or newer. `verify.py` needs `numpy` and `trimesh`, and `render_images.py` needs `Pillow`. |

Rendering speed depends on the geometry engine. On OpenSCAD 2021.01, which uses the CGAL engine, the basket and its base together took 49 s to render at the default size and 66 s at 185 by 185 by 195 mm on the maintainer's workstation. The 2025.12 snapshot's Manifold engine renders the same in under a second.

---

## Presets

None yet. Ready-made sizes for common replacement baskets will follow once their dimensions are measured from real parts.

---

## Parameters

The table is generated from the model's Customizer by `tools/check_readme.py --write-table`, so it always matches the file. Sizes are in millimetres.

<!-- parameters:start -->

### Part

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Part_to_print` | "Basket only" | "Basket only" / "Basket and detachable part" / "Detachable part only" / "Fit test - basket seat" / "Fit test - detachable part" / "Fit test - skimmer rim" | What to export. Fit tests are short sections that check a fit before a full print. |
| `Detachable_part` | "Base" | "Base" / "Rim" | Which end comes off. "Base" prints the basket upside down; "Rim" prints it upright. |
| `Nested_part_min_gap` | 3 | 0 to 20, step 0.5 | With both parts exported, the part nests inside the basket only if it clears it by this much (mm). |

### Basket size

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Top_diameter` | 190 | 60 to 400, step 0.5 | Outer diameter at the top of the basket, not counting the rim (mm). |
| `Bottom_diameter` | 145 | 60 to 400, step 0.5 | Outer diameter at the bottom of the basket (mm). |
| `Basket_height` | 130 | 30 to 400, step 0.5 | Overall height of the basket, including the rim and the base (mm). |

### Walls and rim

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Side_thickness` | 4.1 | 1 to 15, step 0.1 | Thickness of the side wall (mm). |
| `Base_thickness` | 4 | 1 to 15, step 0.1 | Thickness of the base (mm). |
| `Rim_width` | 10 | 2 to 40, step 0.5 | How far the rim sticks out past the top of the side wall (mm). |
| `Rim_height` | 6 | 1 to 30, step 0.5 | Height of the rim (mm). |

### Side holes

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Side_hole_width` | 2 | 0.5 to 20, step 0.1 | Width of each side hole, measured around the basket (mm). |
| `Side_hole_height` | 2 | 0.5 to 20, step 0.1 | Height of each side hole (mm). |
| `Side_hole_spacing` | 6 | 0.5 to 30, step 0.1 | Least solid wall between neighbouring holes in a row, on the outside of the wall (mm). |
| `Side_hole_row_spacing` | 6 | 0.5 to 30, step 0.1 | Solid wall between rows, and the least solid band next to the base and the rim (mm). |

### Base holes

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Base_hole_x_size` | 8 | 1 to 40, step 0.1 | Size of each base hole along X (mm). |
| `Base_hole_y_size` | 8 | 1 to 40, step 0.1 | Size of each base hole along Y (mm). |
| `Base_hole_x_spacing` | 6 | 1 to 40, step 0.1 | Solid strip between base holes along X (mm). |
| `Base_hole_y_spacing` | 6 | 1 to 40, step 0.1 | Solid strip between base holes along Y (mm). |
| `Base_hole_edge_margin` | 3 | 0 to 20, step 0.1 | Solid margin between the base holes and the edge of the base, in both modes (mm). |

### Fit

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Fit_clearance` | 0.25 | 0 to 2, step 0.05 | Gap on each side between the detachable part and its seat (mm). Print the fit tests to choose it. |
| `Interface_angle` | 45 | 10 to 80, step 0.5 | Angle of the joint between the basket and the detachable part, measured from vertical (degrees). |

### Fit test

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Coupon_seat_height` | 10 | 2 to 100, step 0.5 | Height of the basket seat fit test, measured from the end where the detachable part fits (mm). |
| `Coupon_rim_height` | 20 | 2 to 100, step 0.5 | Height of the skimmer rim fit test, measured from the rim end (mm). |
| `Coupon_ring_width` | 8 | 1 to 40, step 0.5 | Width of the detachable base fit-test ring, measured in from the edge of its narrow face (mm). |
| `Coupon_label` | on | checkbox | Engrave the fit clearance on the top face of the detachable-part fit test. |
| `Coupon_label_depth` | 0.6 | 0.2 to 2, step 0.1 | Depth of the engraved label (mm). |

### Clips (experimental)

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Clip_pairs` | 0 | 0 to 12, step 1 | Pairs of clips that hold the detachable part in place. Untested; 0 turns them off. |
| `Clip_height` | 1 | 0.2 to 5, step 0.1 | How far each clip stands out from the wall (mm). |
| `Clip_width` | 2 | 0.5 to 10, step 0.1 | Width of each clip (mm). |
| `Clip_distance_from_interface` | 1.75 | 0 to 10, step 0.05 | Distance from the joint to the clips (mm). |
| `Clip_overlap` | 0.5 | 0 to 5, step 0.05 | How far each clip overlaps the basket wall (mm). |

### Quality

| Parameter | Default | Range | What it does |
|---|---|---|---|
| `Circle_facets` | 0 | 0 to 1000, step 1 | Facets on every circle. 0 picks enough to stay within 0.02 mm of a true circle; more render slower. |

<!-- parameters:end -->

---

## Printing

**This version of the model has not been print-tested yet.** A basket from an earlier version has been in use since 2025-08-26. The fit tests below are how to check this version on your printer and skimmer.

| | |
|---|---|
| Orientation | As exported. No rotation is needed. With a detachable base, the basket stands upside down on its rim and the base lies flat. With a detachable rim, the basket stands on its floor and the rim lies flat. |
| Supports | None expected. `tools/verify.py` finds no surface that overhangs more than 45 degrees from vertical. The only flat overhangs are the tops of the side holes, which the printer bridges across `Side_hole_width`. Untested. |
| Material | **PETG.** A PETG basket from an earlier version of this model has been in a pool since 2025-08-26. The basket sits in chlorinated water and often in sun, and PLA softens in sun. ASA should also suit, but it is untested here. |
| Layer height and walls | Not tested. |

### Fit test before the full print

The three fit tests are short sections of the real parts. Each comes out in the same orientation as its full part, so it fits the way the full part will.

1. **Skimmer rim.** Print `Fit test - skimmer rim`. Drop it into the skimmer's opening. The rim should rest on the skimmer's ledge without binding. If it does not, adjust the **Basket size** and **Walls and rim** settings before printing anything else.
2. **Basket seat.** Print `Fit test - basket seat` once. It is the end of the basket that the detachable part fits into.
3. **Detachable part.** Print `Fit test - detachable part` three times, with `Fit_clearance` at 0.15, 0.25 and 0.35. Each ring has its clearance engraved on its top face, so the three cannot be mixed up.
4. **Choose.** Press each ring into the seat test. Choose the smallest clearance that goes in by hand and does not rock. A looser fit is easier to take apart; a tighter one holds better.
5. **Print the full parts** with that `Fit_clearance`.

At 185 mm top, 183 mm bottom and 195 mm tall, with a detachable base, the basket seat test uses about 34 g of PLA, which is 6% of the basket. Each detachable-part ring uses about 25 g, which is 31% of the base. The skimmer rim test uses about 102 g, which is 18% of the basket.

---

## Design notes

### Why one end detaches

A one-piece basket has a flat floor at one end and a rim that sticks out at the other. Printed upright, the rim overhangs; printed upside down, the floor has to bridge the whole opening. Making one of them a separate part lets both print flat on the bed. A detachable base is the default. The rim then prints as the basket's first layers, flat on the bed.

### The joint

The detachable part sits in a seat cut at `Interface_angle`, 45 degrees by default. The seat and the part share that angle, and `Fit_clearance` moves the part's whole surface inward by the same amount, so the gap is even all the way round. The base holes keep `Base_hole_edge_margin` of solid material inside the base's narrow edge, so the base never ends in a knife edge.

### Holes

Each side hole is cut at exactly `Side_hole_width` by `Side_hole_height`. Each row of holes is drawn as one 2D pattern and extruded once, because OpenSCAD 2021.01 renders that far faster than a separate cube for each hole. Each rectangle in the pattern is exactly one hole's footprint. The number of holes in each row is rounded down so that they spread evenly, so the solid wall between them is at least `Side_hole_spacing`.

### Layout

With "Basket and detachable part", the part nests inside the basket when the gap between them is at least `Nested_part_min_gap`. When it would sit closer, the part is placed beside the basket instead, so the two cannot weld together on the first layer. The render prints a note when that happens, because the pair is then wider than most beds.

### Circles

With `Circle_facets` left at 0, every circle gets just enough facets to stay within 0.02 mm of a true circle at the model's largest radius, which is 166 facets at the default size. All circles share one count, so the seat and the detachable part keep matching facets and the gap stays even. Set a number to override it; more facets render more slowly.

---

## How it is verified

Every change runs through a measurement pass rather than a visual check. `tools/verify.py` renders each configuration to STL, reads the mesh back and measures it.

```bash
python tools/verify.py                 # everything, on both OpenSCAD builds
python tools/verify.py --skip-2021     # the fast development snapshot only
python tools/check_readme.py --verify-log verify.log
```

It checks four configurations: the defaults with a detachable base (A) and with a detachable rim (B), and the 185 mm top, 183 mm bottom, 195 mm tall basket in each mode (C and D). That is the size of the first basket that printed and fitted, and it is close enough to straight-walled that the detachable part is placed beside the basket.

- **Customizer.** The parameter export has every setting in a named tab, with help text and a range, and nothing else.
- **Guards.** Bad values stop the render with the message that names them.
- **Clean solids.** OpenSCAD's own verdict on each solid: `Status: NoError` on the snapshot and `Simple: yes` on 2021.01.
- **One piece.** Every single-part choice exports one watertight body.
- **Fit.** The gap between the seat and the detachable part equals `Fit_clearance` at three heights, and both surfaces sit at `Interface_angle`.
- **Holes.** The side holes measure `Side_hole_width` across, and the base keeps its solid edge.
- **Fit tests.** Each fit test matches its full part's fitting surface at three heights above the bed.

**Current state: 100 of 100 checks pass on OpenSCAD 2021.01 and the 2025.12 snapshot.** At the default `Fit_clearance`, the gap between the seat and the detachable part measures 0.250 mm at three heights, and every side hole measures 2.000 mm across. No surface overhangs past 45 degrees, and the three fit-test rings step by exactly 0.100 mm. Nothing has been checked against a real skimmer yet.

---

## Troubleshooting

**An assertion fires.** Read it. Each one names the setting, the value you gave and the limit, for example `Side_hole_width is 0 mm; it must be more than 0 mm.`

**The render is slow.** OpenSCAD 2021.01 is slow on this model. A development snapshot with the Manifold engine renders it in about a second.

**The two parts come out side by side and do not fit on the bed.** The detachable part would have sat too close to the basket to nest safely. Export each part on its own with `Part_to_print`.

**The detachable part is too tight or too loose.** Run the fit test in [Printing](#printing) and change `Fit_clearance`.

**The engraved label is missing.** The label needs the Liberation Sans font, which OpenSCAD ships with. If an online customizer lacks it, turn off `Coupon_label` and mark the rings by hand.

---

## Contributing

See the repository's [`CONTRIBUTING.md`](../../CONTRIBUTING.md). Fit reports are especially welcome: your skimmer, your settings, your clearance, and whether the basket fitted.

If you change the geometry, run `python tools/verify.py` before and after, and keep it working on OpenSCAD 2021.01. New settings follow the house style in [`docs/standards.md`](../../docs/standards.md): a one-line help comment, a range, and a guard for any value that can break the part.

---

## License and attribution

This model is licensed under **[CC BY-NC 4.0](LICENSE)**. That covers the model, the helper scripts in `tools/` and the images in `docs/`.

It adapts "Customizable round pool skimmer basket" by Nmosfet on Thingiverse (thing:4795900, https://www.thingiverse.com/thing:4795900), used under Creative Commons Attribution. Prisant Labs has changed it, starting from Nmosfet's version 1.1.

You may share and adapt it, you must credit Nmosfet and this project, and you may not use it commercially. A suitable credit line for a remix:

> Based on "Pool Skimmer Basket" by Prisant Labs (github.com/prisant-labs/3d-printable-models/tree/main/models/pool-skimmer-basket), itself adapted from "Customizable round pool skimmer basket" by Nmosfet (thingiverse.com/thing:4795900). Licensed CC BY-NC 4.0.

**AI assistance.** Prisant Labs wrote versions v1.2 to v1.5 with AI assistance (Claude and ChatGPT), starting from Nmosfet's v1.1.

---

## Changelog

### v1.5 (unreleased)
- One `Part_to_print` dropdown replaces the separate basket and part switches, and defaults to the basket alone.
- Three fit tests: the basket seat, the detachable part labelled with its clearance, and the skimmer rim.
- The Customizer was tidied: tabs, readable names, help text and ranges on every setting, a Base/Rim dropdown, and guards for every value that can break the part.
- Renders about twice as fast on OpenSCAD 2021.01: rows of holes are cut as 2D patterns, and circles get just enough facets for a 0.02 mm tolerance. `Circle_facets` now defaults to 0, meaning automatic.
- Source: AI-assisted sessions (Claude), 2026-10-09 and 2026-10-10, from the maintainer's v1.5 plan.

### v1.4
- Side holes are cut at exactly the size set; v1.3's overcut had made 2 mm holes 2.3 mm.
- The base seat matches the base's 45-degree chamfer; v1.3 cut it at 34 degrees.
- Added a fit clearance between the detachable part and its seat.
- The base holes keep a solid margin inside the base's edge.
- A nested part that would touch the basket is placed beside it instead.
- Added guards and summary messages.
- Source: an AI-assisted session (Claude), 2026-10-08, from the maintainer's v1.4 plan.

### v1.3
- Made small holes robust: a tolerance on the hole cutters, clamped loop counts, and a pre-rendered cutter union.
- Source: an AI-assisted session (ChatGPT), 2025-08-20.

### v1.2
- Pre-rendered the hole cutters with `render()`, which fixed a normalization error with small holes.
- Source: unknown. A second, unrelated v1.2 from an AI-assisted session (Claude), 2025-08-20, capped the hole counts; its changes did not carry forward.

### v1.1
- Consolidated the functions and code, added experimental side clips, and added offsets for the base holes.
- Source: "Customizable round pool skimmer basket" by Nmosfet on Thingiverse (thing:4795900), under Creative Commons Attribution.
