# Tools

Scripts shared by every model. A script that serves one model lives in that model's own `tools/` folder until a second model needs it.

| Script | Purpose | Needs |
|---|---|---|
| [`lint_scad.py`](lint_scad.py) | Runs SCA2D on each `.scad` file and fails on any error or warning. | `pip install sca2d==0.4.0` |
| [`check_image_metadata.py`](check_image_metadata.py) | Fails when an image carries EXIF metadata, such as location, camera or time. `--strip` removes it. | `pip install pillow` |

The pre-commit hooks in `.pre-commit-config.yaml` run both scripts.

Planned shared tools, extracted from model scripts when a second model needs them:

- **OpenSCAD runner:** finds both OpenSCAD versions, builds correctly quoted `-D` arguments, and reads each version's render report.
- **Mesh checks:** bodies, watertightness, volume, bounding box, cross-section radii, hole count and filament mass.
- **Preset handling:** reads a model's `.json` presets and the Customizer parameter export.
- **Image renderer:** renders README images in one colour from fixed camera positions.
- **Library builder:** generates each preset's folder, notes, images and index, plus release packages.
- **Customizer linter:** checks the parameter export against the house style.
- **Repository checks:** the promotion checklist, the root README model index, and a new-model scaffolder.
