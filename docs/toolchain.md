# Toolchain

## OpenSCAD versions

| Version | Role | Notes |
|---|---|---|
| 2021.01 | Compatibility target | Some online customizers run this release. Every published model must render on it. Rendering uses CGAL and is slow. |
| Development snapshot | Daily iteration | The Manifold backend (`--backend=manifold`) renders many times faster. It also adds `--summary-file` and `--export-format param`. |

The default Windows install paths are `C:/Program Files/OpenSCAD/openscad.com` and `C:/Program Files/OpenSCAD (Nightly)/openscad.com`. On Windows, call `openscad.com` rather than `openscad.exe`, because only `openscad.com` sends messages to the console.

For CI, the official `openscad/openscad` Docker image has a `2021.01` tag and dated snapshot tags such as `dev.2026-10-05`. Pin a dated tag, so that a new snapshot cannot change results silently.

## Command-line gotchas

- **String values need quotes inside `-D`.** Write `-D 'Part="Lid only"'`. OpenSCAD parses a `-D` value as an expression, so without the inner quotes a single word becomes an undefined variable and a phrase becomes a syntax error.
- **Booleans must not be quoted.** Write `-D Show_lid=false`. The quoted string `"false"` is a non-empty string, which OpenSCAD treats as true.
- **`-P` and `-D` apply in opposite orders.** OpenSCAD 2021.01 applies a `-P` preset after the `-D` overrides, so the preset wins. The development snapshot does the reverse. Never mix the two in one comparison.
- **`--hardwarnings`** stops at the first warning. Use it in CI, so that a warning fails the build.
- **`--export-format param`** (snapshot only) writes the Customizer's parsed parameters as JSON. It is the way to check the Customizer house style automatically.
- **A clean-solid verdict comes from OpenSCAD's own report.** On 2021.01, look for `Simple: yes`. On the snapshot with Manifold, look for `Status: NoError`. Do not judge 2021.01 STL exports by edge pairing, because they contain zero-area needle triangles that make clean meshes look broken.
- **A missing `import()` file is only a warning.** OpenSCAD prints `Can't open import file`, skips that import, writes the rest of the model and exits 0. The snapshot still reports `Status: NoError`, so a clean verdict does not prove that every import loaded. Use `--hardwarnings`, or fail the calling script on any `WARNING:` line. Both versions behave this way.
- **A relative `import()` path is read from the `.scad` file's folder,** not from the folder OpenSCAD runs in. A script that writes a `.scad` file into a temporary folder must give `import()` absolute paths. Otherwise the import goes missing, with only the warning above. Both versions behave this way.
- **The Windows snapshot may print `Fontconfig error: Cannot load default config file`.** Text still renders, so the line is harmless.

## Linting

- `python tools/lint_scad.py FILE.scad` runs [SCA2D](https://pypi.org/project/sca2d/) and fails on any error or warning. SCA2D reads every branch of a model, so it also catches undefined or unused variables in code that a test render never runs.
- `lint_scad.py` skips any file that includes or uses BOSL2, and prints a line saying so. SCA2D 0.4.0 cannot parse BOSL2's own files, and without BOSL2 installed it reports every BOSL2 module as undefined. A BOSL2 model relies on its own `tools/verify.py` instead.
- [scadfmt](https://pypi.org/project/scadfmt/) can format `.scad` files. It is not enforced, because it removes hand-aligned columns.

## BOSL2

When a model uses BOSL2, record the exact commit the model was tested against, and test against that commit in CI. Install BOSL2 into OpenSCAD's user library folder, so that `include <BOSL2/std.scad>` resolves.
