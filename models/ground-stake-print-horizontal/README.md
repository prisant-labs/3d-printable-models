# Customizable Ground Stake (Horizontal Print)

[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg)](LICENSE)
[![OpenSCAD 2021.01+](https://img.shields.io/badge/OpenSCAD-2021.01%2B-f9d72c.svg)](https://openscad.org/downloads.html)

A parametric ground stake for OpenSCAD that prints lying on its side. It plugs into a square post or a round tube. Its section is solid, and no face overhangs more than 40 degrees, so it needs no supports.

![The "Solar path light, 24 mm" preset lying as it prints, with two grip rings and a collar on the plug end](docs/hero.png)

```
ground-stake-print-horizontal.scad   the model
ground-stake-print-horizontal.json   three saved presets, auto-loaded by OpenSCAD
tools/verify.py                      renders every configuration and measures the mesh
tools/render_images.py               regenerates the pictures in docs/
docs/                                images used by this README
LICENSE                              CC BY-NC 4.0
```

This folder is one model in the Prisant Labs collection, [prisant-labs/3d-printable-models](https://github.com/prisant-labs/3d-printable-models). The paths above are relative to `models/ground-stake-print-horizontal/`.

The `.scad` and `.json` have to share a stem, because that is how OpenSCAD finds the presets. If you rename one, rename both.

A sibling model, [Customizable Ground Stake (Vertical Print)](../ground-stake-print-vertical/), makes a fluted stake that prints standing up. [Choosing between the two stakes](#choosing-between-the-two-stakes) compares them.

---

## Contents

- [What it makes](#what-it-makes)
- [Gallery](#gallery)
- [Quick start](#quick-start)
- [Requirements](#requirements)
- [Presets](#presets)
- [Parameters](#parameters)
- [Printing](#printing)
- [Sizing it to your tube](#sizing-it-to-your-tube)
- [Design notes](#design-notes)
- [How it is verified](#how-it-is-verified)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License and attribution](#license-and-attribution)
- [Changelog](#changelog)

---

## What it makes

A spike that drives into soil, with a plug on the other end. The plug fits inside whatever you are staking down: the stem of a solar path light, a sign post, a garden marker or a length of tubing.

- **Square or round plug**, from one dropdown. A round plug is a circle trimmed flat underneath, so it stays round over 260 of its 360 degrees.
- **Prints lying down.** The spike's length runs along the layers instead of across them.
- **Support free by construction.** Every section shares one flat bottom on the bed, and no face leans more than 40 degrees.
- **Retention.** Grip rings that bite the tube wall, and a hole for a screw through the tube wall.
- **No libraries.** It needs plain OpenSCAD 2021.01 or later, and nothing else.
- **Guard rails.** A bad combination of values stops the build with a sentence that names the setting.

![The three saved presets, one per row, at the same scale](docs/presets.png)

### Choosing between the two stakes

| | This model | [Vertical print](../ground-stake-print-vertical/) |
|---|---|---|
| Prints | Lying on its side | Standing on its plug |
| Layer lines | Run along the spike | Run across the spike |
| Section | Solid | Fluted spines, or solid |
| Point | A wedge, with its flat side on the bed | Cone, ogive or chisel |
| Steepest face | 40 degrees | 45 degrees in its support-free mode |
| Library | None | BOSL2 |

Choose this model when you want the layers to run along the spike. Choose the vertical print when you want spines, a choice of tip or less plastic. Neither model has been load tested, so the strength comparison is reasoning about layer direction, not a measurement.

---

## Gallery

Every picture here is rendered from the current `.scad` by `tools/render_images.py`, so none of them can drift from what the model makes.

**What the settings can change.** The three saved presets, then a 30 mm square post with a longer spike, and a round plug with a screw hole and a short spike. All five lie as they print and are drawn at the same scale.

![Five horizontal stakes at the same scale, lying as they print: the three presets, a 30 mm square post with a longer spike, and a round plug with a screw hole and a short spike](docs/gallery/variations.png)

**The plug, cut through and seen end on.** Both plugs are 24 mm, and the line under each is the print bed. A round plug is trimmed flat where its curve would overhang by more than 40 degrees, and that flat is what sits on the bed.

![Square and round plugs cut through, each standing on the bed line](docs/gallery/sections.png)

**Retention.** A bare round plug, the same plug with two grip rings and a 0.3 mm clearance, and a screw hole through the plug. The rings stand proud on the top and sides only, so the bed side stays flat.

![A round plug bare, with grip rings, and with a screw hole](docs/gallery/retention.png)

**Size.** 9, 15 and 30 mm square plugs at the same scale, with everything else at its default.

![Stakes with 9, 15 and 30 mm plugs side by side at one scale](docs/gallery/sizes.png)

---

## Quick start

### OpenSCAD desktop

```bash
git clone https://github.com/prisant-labs/3d-printable-models.git
cd 3d-printable-models/models/ground-stake-print-horizontal
openscad ground-stake-print-horizontal.scad
```

Open **Window > Customizer**, pick a preset from the dropdown and adjust it. Then render with **F6** and export an STL with **F7**.

### Command line

Straight to STL from a preset:

```bash
openscad -o stake.stl \
  -p ground-stake-print-horizontal.json \
  -P "Solar path light, 24 mm" \
  ground-stake-print-horizontal.scad
```

Or override single values without touching the file:

```bash
openscad -o stake.stl \
  -D 'Connector_shape="circle"' -D Connector_size=19 -D Fit_clearance=0.3 \
  ground-stake-print-horizontal.scad
```

`-D` values are OpenSCAD expressions, so strings keep their double quotes inside the shell quotes.

Do not mix a preset with `-D` for the same setting. OpenSCAD 2021.01 applies the preset last, so the preset silently wins. Newer snapshots let `-D` win instead.

On Windows, call `openscad.com` rather than `openscad.exe`, because only `openscad.com` prints messages to the console. In PowerShell, put the command on one line:

```powershell
& "C:\Program Files\OpenSCAD\openscad.com" -o stake.stl -p ground-stake-print-horizontal.json -P "Solar path light, 24 mm" ground-stake-print-horizontal.scad
```

### MakerWorld Parametric Model Maker

MakerWorld's Parametric Model Maker has run the OpenSCAD 2021.01 release. This model needs no library, and every configuration below is tested on 2021.01. It has not been uploaded there yet.

---

## Requirements

| | |
|---|---|
| OpenSCAD | 2021.01 or newer. Tested on 2021.01 and on a 2025.12 development snapshot |
| Libraries | None |
| Tools (optional) | Python 3.10+ with `numpy` for `verify.py`, plus `Pillow` for `render_images.py` |

The model is a few hulls with no library, so it renders quickly. On 2021.01, the "Solar path light, 24 mm" preset takes about 1.2 seconds.

---

## Presets

`ground-stake-print-horizontal.json` sits beside the `.scad`, and OpenSCAD loads it automatically because the file names match. Each preset lists the values that define it. Everything else stays at the defaults in the `.scad`.

| Preset | For | Volume |
|---|---|---|
| **Square post 15 mm** | A 15 mm square post, with a light slip fit | 13561 mm³ |
| **Round tube 15 mm ID** | A tube 15 mm across the inside, with two grip rings | 9435 mm³ |
| **Solar path light, 24 mm** | The 24 mm pole of a solar path light, with two large grip rings and a 30 mm deep plug | 29391 mm³ |

Which presets have been printed is recorded under [How it is verified](#how-it-is-verified).

The volumes are measured by `tools/verify.py`, and they match on both OpenSCAD builds. The section is solid, so the slicer's infill setting decides how much of that volume becomes plastic. For PETG at about 1.27 g/cm³, 1000 mm³ of solid part weighs about 1.3 g.

The "Solar path light, 24 mm" preset grips hard. Its rings stand 1 mm proud on each side, and its clearance is 0.2 mm, so the rings come out 1.8 mm wider than the tube. That is the fit that held in a real pole. For a gentler fit, lower `Grip_ring_height`.

---

## Parameters

### Fit

| Parameter | Default | Range | Notes |
|---|---|---|---|
| `Connector_shape` | `square` | square / circle | Square post or round tube. It sets the section of the plug, the collar and the spike |
| `Connector_size` | 15 | 4 to 120 | Across the flats for a square post, or the diameter for a round tube. **Measure the inside of the tube** |
| `Connector_depth` | 15 | 4 to 80 | How far the plug reaches into the post or tube |
| `Fit_clearance` | 0 | 0 to 3 | Shrinks the plug alone, across its full width. 0.2 to 0.4 suits most tubing |
| `Lead_in_chamfer` | 0.8 | 0 to 8 | Chamfer on the leading end, so the plug starts into a tube easily. The bed side stays flat |

### Spike

| Parameter | Default | Range | Notes |
|---|---|---|---|
| `Spike_length` | 107 | 24 to 400 | From the underside of the collar to the point, collar included |
| `Spike_base_length` | 5 | 0 to 60 | Straight section between the collar and the start of the taper |
| `Tip_diameter` | 2 | 0.4 to 30 | Width and height of the point. Under 1.5 is fragile on a 0.4 mm nozzle |

### Grip

| Parameter | Default | Range | Notes |
|---|---|---|---|
| `Grip_rings` | 0 | 0 to 8 | Rings that stand proud of the plug and bite the tube wall. 0 turns them off |
| `Grip_ring_height` | 0.3 | 0 to 3 | How far each ring stands proud, per side. See [sizing](#sizing-it-to-your-tube) |
| `Grip_ring_thickness` | 1.6 | 0.4 to 15 | Thickness of each ring, measured along the spike |
| `Screw_hole` | 0 | 0 to 20 | Hole through the plug for a screw or nail through the tube wall. It runs straight up in the print, so it needs no support. 0 turns it off |

### Collar

| Parameter | Default | Range | Notes |
|---|---|---|---|
| `Collar_thickness` | 2 | 0.4 to 20 | Thickness of the plate that stops against the end of the post or tube |
| `Collar_lip` | 1 | 0 to 20 | How far the collar stands proud of the plug, on the top and sides. It is flush with the bed underneath |

### Printing

| Parameter | Default | Range | Notes |
|---|---|---|---|
| `Roundness` | 64 | 8 to 256 | Facets on the round plug and the screw hole. Higher is smoother and slower to render |

Three conventions are worth knowing:

- **`0` turns a feature off** in `Grip_rings` and `Screw_hole`.
- **Counts stay whole numbers.** `Grip_rings` and `Roundness` have integer steps. Every other setting accepts decimals.
- **The model reports what it built.** Every render echoes the section's size, the width of its bed contact and the point's angle. For the defaults, that is:

  ```
  ECHO: "Section 15 mm wide x 15 mm tall   bed contact 15 mm across the connector   point angle in plan 7.43799 deg"
  ```

---

## Printing

| | |
|---|---|
| Orientation | Lying on its side, exactly as it comes out of OpenSCAD. No rotation is needed |
| Material | **PETG or ASA** outdoors. PLA softens in summer sun and goes brittle under UV |
| Infill | The section is solid, so infill matters more than on a fluted stake. Use 25 to 40 percent gyroid, or more walls and less infill |
| Adhesion | The footprint is long and flat, so a brim is rarely needed |
| Supports | None |
| First layer | The first layer's squish lands on the plug's flat. Turn on elephant-foot compensation in the slicer, or add a little to `Fit_clearance` |

---

## Sizing it to your tube

1. Measure the **inside** of the tube, not the outside. That is `Connector_size`.
2. Set `Fit_clearance` to 0.3 and print a short test. A short `Spike_length` makes a quick one, and the guards tell you the minimum.
3. If the plug is too tight, raise `Fit_clearance` in 0.05 mm steps. If it is too loose, lower it.
4. Once it slides in, add `Grip_rings = 2`. Each ring stands `Grip_ring_height` proud on each side, while `Fit_clearance` comes off the plug's full width. So the rings come out `2 × Grip_ring_height − Fit_clearance` wider than the tube. With 0.3 and 0.3, they are 0.3 mm wider.
5. If the stake will see wind, set `Screw_hole` and drive a screw through the tube wall into the plug.

---

## Design notes

### Why it prints lying down

Standing up, every layer boundary runs square across the spike. Bending then pulls straight on the bonds between layers, which is where FDM parts are weakest. Lying down, the spike's length runs in the layer plane, so bending is carried along the extrusions. The point is drawn in the layer plane too, so it can be sharp. This is the reasoning behind the model. No load test has measured it.

### The round plug

A full circle lying on its side overhangs more and more below its widest point. Its bottom quarter leans past 45 degrees and would need support. So the round plug is a circle trimmed flat where its overhang would pass 40 degrees.

- It follows the tube wall over 260 of its 360 degrees. A hexagon would also print without support, but it would touch a round tube at six corners only.
- Its flat is `cos(40°)`, about 0.77, times the plug's width. On the 23.8 mm plug of the "Solar path light, 24 mm" preset, the flat is 18.2 mm wide.
- It stands `(1 + sin(40°)) / 2`, about 0.82, times its width tall. A 24 mm section is 19.7 mm tall.

The flat leaves a gap along the bottom of the tube.

### Why 40 degrees and not 45

Most printers manage 45 degrees. The model is drawn to 40, which leaves margin for the taper and for slicers that measure overhang differently. `verify.py` checks every configuration against 45 degrees and reports the steepest face it finds.

### The lead-in and the point

Near the leading end's chamfer and near the point, a section is too small for its trimmed circle to reach the bed. There, its sides run down to the bed along 40 degree tangents. Those tangents stay inside the plug's circle, so they never change the fit.

### One hull per piece

The plug is one `hull()`, and so is the spike. An earlier draft built each from a straight piece and a tapered piece joined in a union. On OpenSCAD 2021.01, the seam between them left needle triangles about 95 mm long, which the overhang check counted as steep faces. Both shapes are convex, so the hull is the same solid without a seam.

### Trade-offs

- The collar is flush with the bed underneath, so it stops against the end of the tube on the top and sides only.
- The section is solid, with no spines and no flutes, so it uses more plastic than a fluted stake of the same size.
- The point sits at the bed, so the spike is a wedge with one flat side. It may steer slightly toward that side when driven.

### Placement

The part lies along +x, from the leading end of the plug at x = 0 to the point. The bed is at z = 0. It comes out of OpenSCAD in its print orientation, so a slicer needs no rotation.

---

## How it is verified

Every change runs through a measurement pass rather than a visual check. `tools/verify.py` renders each configuration to STL, reads the mesh back and measures it. The commands below run from `models/ground-stake-print-horizontal/`. From the repository root, `python models/ground-stake-print-horizontal/tools/verify.py` works too, because the script finds its files from its own location.

```bash
python tools/verify.py                                   # presets plus the full matrix
python tools/verify.py --presets                         # just the three presets
python tools/verify.py --only "circle"                   # filter by name
python tools/verify.py --openscad "C:/Program Files/OpenSCAD/openscad.com"
python tools/verify.py --stl some.stl                    # measure a mesh you already have
```

What it checks:

- **Overhang.** It turns every facet's normal into an overhang angle, with the bed face excluded. Every build must show 0.00 mm² steeper than 45 degrees. It also reports the steepest face, which should be 40 degrees or less.
- **Clean solid.** It reads OpenSCAD's own verdict on the solid before export. On 2021.01 (CGAL), that must be `Simple: yes` with exactly 2 volumes, meaning one solid and the outside. On a snapshot with the Manifold engine, it must be `Status: NoError`.
- **One piece.** The exported STL must be a single connected part.
- **Regression numbers.** It records the triangle count, volume, bridged area and top area of every configuration. A refactor can then be shown to change nothing measurable. Compare triangle counts on the same OpenSCAD build only, because the two engines triangulate differently.

The matrix is the three presets plus ten variations run on both plug shapes. The variations are the defaults, grip rings with a 0.3 mm clearance, a screw hole with rings, 9 and 30 mm plugs, no lead-in chamfer, no straight base, a 1 mm point, a 24 mm plug 30 mm deep, and `Roundness = 8`. That is 23 configurations.

**Current state: 23 of 23 pass on OpenSCAD 2021.01 (CGAL) and on the 2025.12 snapshot (Manifold).** Every configuration is a single clean solid with 0.00 mm² past 45 degrees and nothing to bridge. The steepest face is 39.8 to 40.0 degrees on a round plug and 0 on a square one. The volumes on the two builds agree to within 1 mm³.

The guards are checked by tripping them. All eight `assert`s live together under `// ---- guards` in the `.scad`. Seven of them can be reached from the Customizer, and each was tripped with a `-D` override for both plug shapes on both builds. All 14 trips fired their own message, not a neighbour's. The eighth guard, `Connector_size > 0`, sits below the Customizer's minimum of 4.

`tools/lint_scad.py`, which runs SCA2D, also checks the file on every commit.

**Physical prints.** One print has been fit-tested. The "Solar path light, 24 mm" preset fitted the pole of a solar path light and held there. The two 15 mm presets have not been printed. Nothing here has been load tested.

---

## Troubleshooting

**An assertion fires**
Read it. Each one names the setting and the number that broke, for example `Spike_length (6) is too short. It must be more than Collar_thickness + Spike_base_length = 7.`

**The plug does not fit the tube**
Check that you measured the inside of the tube, because `Connector_size` is the inside size. If the plug is close but tight, see [sizing](#sizing-it-to-your-tube).

**The bottom edge of the plug has a lip**
That is the first layer squashed outward, which slicers call elephant foot. Turn on elephant-foot compensation, or add 0.1 to 0.2 mm to `Fit_clearance`.

**The point snapped**
A `Tip_diameter` under about 1.5 mm is only one or two extrusions wide on a 0.4 mm nozzle. Raise it.

**My slicer wants supports**
No face on this part leans more than 40 degrees. If the slicer still asks, its overhang threshold is stricter than 40 degrees.

**The presets dropdown is empty**
The `.json` is not beside the `.scad`, or the two file names no longer share a stem.

**Nothing prints to the console on Windows**
Run `openscad.com`, not `openscad.exe`. Both are in the install folder, but only the `.com` writes to the terminal.

---

## Contributing

Issues and pull requests are welcome.

If you change geometry, run these commands from `models/ground-stake-print-horizontal/`:

1. Run `python tools/verify.py` before and after the change, and paste both tables into the pull request.
2. Keep it working on OpenSCAD 2021.01, which is what MakerWorld's Parametric Model Maker has run. Running `verify.py` against a 2021.01 binary catches anything newer.
3. If the change is visible, regenerate the images with `python tools/render_images.py` and commit them with the change.
4. Give each new parameter a one-line comment above it, which the Customizer shows as help text. Give it a `[min:step:max]` range with a fractional step unless it is a count. Add a guard with a plain-language message for any value that can break the part.

Fit results and photos are especially welcome, because only one preset has been printed.

---

## License and attribution

This model is a derivative of **["Configurable Spike" by Cobo](https://makerworld.com/en/models/1114311-configurable-spike)**, released on MakerWorld under Creative Commons Attribution-NonCommercial. It came by way of [Customizable Ground Stake (Vertical Print)](../ground-stake-print-vertical/), which shares its parameter names and its sizing. The lying-down geometry is new.

This model is licensed under **[CC BY-NC 4.0](LICENSE)**, the same terms. That covers the model, the presets, the helper scripts in `tools/` and the images in `docs/`.

You may share and adapt it. You must credit the original author and this project, and you may not use it commercially. A suitable credit line for a remix:

> Based on "Customizable Ground Stake (Horizontal Print)" by Prisant Labs (github.com/prisant-labs/3d-printable-models/tree/main/models/ground-stake-print-horizontal), itself derived from "Configurable Spike" by Cobo (makerworld.com/en/models/1114311-configurable-spike). Licensed CC BY-NC 4.0.

If you are unsure whether a platform's rewards program counts as commercial use, check that platform's policy before publishing.

**AI assistance.** Prisant Labs wrote this model with AI assistance (Claude), starting from the vertical print's v5.

---

## Changelog

### v1 (unreleased)

- First published version. A square or round plug, grip rings, a screw hole and a collar, all printing lying on the side with no face past 40 degrees.
- Three saved presets. "Solar path light, 24 mm" has been fit-tested in a real pole.
- `tools/verify.py` and `tools/render_images.py`, and rendered images for this README.
