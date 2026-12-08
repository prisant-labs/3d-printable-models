# 3D printable models

Parametric OpenSCAD models from Prisant Labs. Each model opens in OpenSCAD's Customizer, so you can change its size and options and export your own STL.

**Status:** there are three models here, and each has a script that renders it and measures the result. Both ground stakes have fitted a real part in a test print. No model has a tagged release or a MakerWorld listing yet, so for now you export your own STL from the `.scad` file. Each model's line below gains a listing link when it goes live.

## Models

Each model below has a short summary here. Its own README, in its folder, is the full guide: parameters, presets, printing advice, how it is verified and where it came from.

### [Customizable Ground Stake (Vertical Print)](models/ground-stake-print-vertical/)

<a href="models/ground-stake-print-vertical/"><img src="models/ground-stake-print-vertical/docs/gallery/variations.png" alt="Six ground stakes standing at the same scale: square post, round tube with grip rings, round tube screwed through, heavy duty with a chisel tip, six spines with an ogive tip, and a 30 mm post with a longer spike" width="720"></a>

A ground stake that plugs into a square post or a round tube, such as the stem of a solar path light, a sign post or PVC pipe. It prints standing up, and in its support-free mode no face overhangs more than 45 degrees, so it needs no supports. Five presets cover common posts and tubes, and every size is a Customizer setting.

**License:** CC BY-NC 4.0 · **OpenSCAD:** 2021.01 and later, with BOSL2 · **Printed:** v5 fitted a solar path light, as an earlier version, v4, did · **Listing:** not listed yet

### [Customizable Ground Stake (Horizontal Print)](models/ground-stake-print-horizontal/)

<a href="models/ground-stake-print-horizontal/"><img src="models/ground-stake-print-horizontal/docs/gallery/variations.png" alt="Five horizontal stakes at the same scale, lying as they print: the three presets, a 30 mm square post with a longer spike, and a round plug with a screw hole and a short spike" width="720"></a>

A ground stake built to print lying on its side, so the spike's length runs along the layers instead of across them. Its section is solid, and a round plug is trimmed flat where it sits on the bed, so no face overhangs more than 40 degrees and it needs no supports. Three presets cover a square post, a round tube and the pole of a solar path light.

**License:** CC BY-NC 4.0 · **OpenSCAD:** 2021.01 and later, no libraries · **Printed:** the "Solar path light, 24 mm" preset fitted a solar path light · **Listing:** not listed yet

### [Pool Skimmer Basket](models/pool-skimmer-basket/)

<a href="models/pool-skimmer-basket/"><img src="models/pool-skimmer-basket/docs/gallery/variations.png" alt="Four skimmer baskets at the same scale: the default size, a wider and shallower basket with larger holes, a taller straight-sided basket with slotted holes, and a smaller basket with a wider rim" width="720"></a>

A replacement basket for an in-ground pool skimmer. The diameters, height, walls, hole pattern and fit are Customizer settings, and one end detaches so that every part prints flat. Three short fit tests check the fits before you print a whole basket.

**License:** CC BY-NC 4.0 · **OpenSCAD:** 2021.01 and later, no libraries · **Printed:** an earlier version, v1.3, is in use in a pool; v1.5 has not been printed · **Listing:** not listed yet

## Related

[Parametric Cable Management Box](https://github.com/prisant-labs/3d-cable-box-parametric-openscad) is a Prisant Labs model that lives in its own repository. It makes a cable box of any size, with openings on any wall, an optional cable-wrapping post and optional Gridfinity interfaces. Its latest release is v2.0.0.

## Using a model

1. Install [OpenSCAD](https://openscad.org/). The models are tested on OpenSCAD 2021.01 and on a recent development snapshot.
2. Open the model's `.scad` file in `models/<model>/`, then open the Customizer with **Window > Customizer**.
3. Pick a preset or change the parameters, then render with **F6** and export an STL with **F7**.

Each model's README covers its parameters, presets, printing advice and how it was verified.

## Repository layout

| Folder | Holds |
|---|---|
| `models/` | One self-contained folder per model: the `.scad` file, its presets, its README, its license, and its images and scripts. |
| `docs/` | Standards and guides that apply to every model. Start with [`docs/standards.md`](docs/standards.md). |
| `tools/` | Scripts shared by every model, such as the OpenSCAD linter wrapper and the image metadata check. |
| `templates/` | Starting points for a new model, such as the README template. |

## Licensing

Each model carries its own `LICENSE`, which governs everything in that model's folder. Every model uses the same license, CC BY-NC 4.0. You may share and adapt a model if you credit it, but you may not use it commercially. The [`LICENSE`](LICENSE) at the root is MIT. It covers the shared `docs/`, `tools/` and `templates/` folders and the files at the root of the repository.

## Contributing

Fit reports, fixes and new presets are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md).
