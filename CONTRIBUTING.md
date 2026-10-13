# Contributing

Thank you for helping. Three kinds of contribution are most useful:

- **Fit reports.** Did a printed part fit the thing it was made for? Open an issue that names the model, the preset or parameters you used, the printer and material, and whether it fit. Fit reports are how a size becomes "print-tested".
- **Fixes.** A bug in a model, a broken preset, or a wrong number in a README.
- **Presets.** A new ready-made size, with a note on how its dimensions were measured or verified.

## Before you open a pull request

1. Install the checks once: `pip install pre-commit && pre-commit install`. They run on every commit, and CI runs them again.
2. Run the model's own verification script, normally `python models/<model>/tools/verify.py`, and paste its summary into the pull request.
3. Do not commit meshes (`.stl`, `.3mf`). They are generated from the `.scad` file and attached to releases.
4. Follow [`docs/standards.md`](docs/standards.md), which covers naming, the Customizer house style and the verification rules.

## Privacy

Everything committed here becomes public. Before you add a file:

- Strip metadata from photos. Phone photos often record where and when they were taken. `python tools/check_image_metadata.py --strip photo.jpg` removes it, and the pre-commit checks block images that still carry it.
- Do not commit personal paths, such as a home folder, or personal email addresses. The pre-commit checks block the common forms.
- Configure git to use your GitHub no-reply address if you do not want your email in the commit history.
