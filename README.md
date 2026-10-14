# 3D printable models

Parametric OpenSCAD models from Prisant Labs. Each model opens in OpenSCAD's Customizer, so you can change its size and options and export your own STL. Ready-made sizes are attached to each model's releases and listings.

## Models

| Model | What it is | License | OpenSCAD | Listing |
|---|---|---|---|---|
| [Customizable Ground Stake](models/ground-stake/) | A ground stake that plugs into a square post or round tubing and prints without supports | CC BY-NC 4.0 | 2021.01 and later, with BOSL2 | Not listed yet |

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

Each model carries its own `LICENSE`, which governs everything in that model's folder. The [`LICENSE`](LICENSE) at the root is MIT. It covers the shared `docs/`, `tools/` and `templates/` folders and the files at the root of the repository.

## Contributing

Fit reports, fixes and new presets are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md).
