#!/usr/bin/env python3
"""
Regenerate the README images from the current model.

  hero.png                  the basket the right way up, default size, detachable base
  gallery/variations.png    four baskets from different settings, at one scale
  gallery/modes.png         both parts as they print: detachable base, then detachable rim
  gallery/fit-tests.png     the three fit-test sections as they print

Each part is rendered to STL first and then photographed as an imported mesh. That gives every
face one colour; rendering the .scad directly tints any surface cut by a subtraction, which reads
as a defect in a picture. Follows ground-stake-print-vertical's tools/render_images.py.

The images go to docs/ beside the README. Run this after any change that alters geometry, so the
README never shows a part the .scad no longer makes.

Usage:
  python -I tools/render_images.py
  python -I tools/render_images.py --openscad "C:/Program Files/OpenSCAD/openscad.com"

Requires Python 3.10+, Pillow and OpenSCAD. A recent development snapshot is much faster.
"""

import argparse
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCAD = ROOT / "pool-skimmer-basket.scad"
DOCS = ROOT / "docs"
NIGHTLY = "C:/Program Files/OpenSCAD (Nightly)/openscad.com"
SCHEME = "Tomorrow"
PART = "#d9822b"
BG = (248, 248, 248)
INK = (60, 60, 60)

# Cameras are OpenSCAD --camera values: translate x,y,z, rotate x,y,z, distance. Rotate x is 0
# looking straight down and 90 looking level. The distance is ignored when --viewall fits the part
# to the frame.
THREE_QUARTER = (0, 0, 0, 58, 0, 30, 500)
FLAT = (0, 0, 0, 42, 0, 30, 500)  # steeper, for the flat fit-test rings

# The variations line-up. These are examples of what the Customizer can make, not sizes of real
# skimmers, so each label names the settings it changes. Every basket is shot with the same
# orthographic camera at a fixed distance, so their relative sizes are true.
VARIATIONS = [
    ("Default settings\n ", {}),
    (
        "Wider and shallower\nlarger side holes",
        dict(
            Top_diameter=240,
            Bottom_diameter=210,
            Basket_height=80,
            Side_hole_width=4,
            Side_hole_height=4,
            Side_hole_spacing=8,
            Side_hole_row_spacing=8,
        ),
    ),
    (
        "Straight sides, taller\nslotted side holes",
        dict(
            Top_diameter=150,
            Bottom_diameter=150,
            Basket_height=180,
            Side_hole_width=2,
            Side_hole_height=10,
            Side_hole_row_spacing=14,
        ),
    ),
    (
        "Smaller basket\nwider rim",
        dict(Top_diameter=120, Bottom_diameter=95, Basket_height=90, Rim_width=20),
    ),
]
VARIATION_TILE = (420, 520)  # trimmed top and bottom after rendering
VARIATION_CAMERA = (0, 0, 0, 62, 0, 30, 1200)


class Renderer:
    def __init__(self, openscad, tmp):
        self.openscad = openscad
        self.tmp = pathlib.Path(tmp)
        self.meshes = {}

    def run(self, args, what):
        proc = subprocess.run(
            [self.openscad] + [str(a) for a in args], capture_output=True, text=True, check=False
        )
        if proc.returncode != 0:
            sys.exit(f"OpenSCAD failed on {what}:\n{proc.stdout}{proc.stderr}")

    def mesh(self, **defines):
        """STL for one configuration, rendered once and reused."""
        key = tuple(sorted(defines.items()))
        if key not in self.meshes:
            out = self.tmp / f"part{len(self.meshes)}.stl"
            args = ["-o", out]
            for name, raw in defines.items():
                value = raw
                if isinstance(raw, bool):
                    value = "true" if raw else "false"
                elif isinstance(raw, str):
                    value = f'"{raw}"'
                args += ["-D", f"{name}={value}"]
            self.run(args + [SCAD], str(defines))
            self.meshes[key] = out
        return self.meshes[key]

    def assembly(self, placements):
        """One STL from (stl, [x, y, z]) pairs, each part moved by its offset.

        The parts are merged here in Python rather than by importing several STLs into one
        OpenSCAD run: the nightly sometimes returns the wrong file for a second import(), which
        drew a second basket where the base belonged. The parts do not overlap, so no union is
        needed for a picture.
        """
        facets = []
        for stl, (dx, dy, dz) in placements:
            for tri in read_stl(stl):
                facets.append([(x + dx, y + dy, z + dz) for x, y, z in tri])
        out = self.tmp / f"assembly{len(list(self.tmp.iterdir()))}.stl"
        write_stl(out, facets)
        return out

    def shot(self, stl, size, camera, flip=False, fit=True):
        """Photograph an STL and return the image.

        fit=True scales each part to fill its frame. fit=False keeps the camera distance and uses
        an orthographic view, so parts shot with the same camera appear at one common scale.
        """
        n = len(list(self.tmp.iterdir()))
        wrapper = self.tmp / f"shot{n}.scad"
        png = self.tmp / f"shot{n}.png"
        placed = f'import("{stl.as_posix()}")'
        if flip:  # turn a part printed upside down the right way up
            placed = f"rotate([180, 0, 0]) {placed}"
        wrapper.write_text(f'color("{PART}") {placed};\n', encoding="utf-8")
        args = [
            "-o",
            png,
            f"--imgsize={size[0]},{size[1]}",
            f"--camera={','.join(str(c) for c in camera)}",
            f"--colorscheme={SCHEME}",
            "--autocenter",
        ]
        args += ["--viewall"] if fit else ["--projection=o"]
        self.run(args + [wrapper], stl)
        return Image.open(png).convert("RGB")


def read_stl(path):
    """The triangles of an ASCII or binary STL, as lists of three (x, y, z) vertices."""
    data = path.read_bytes()
    if data[:5] == b"solid" and b"facet" in data[:512]:
        verts = [
            tuple(float(v) for v in line.split()[1:4])
            for line in data.decode("ascii").splitlines()
            if line.strip().startswith("vertex")
        ]
        return [verts[i : i + 3] for i in range(0, len(verts), 3)]
    count = struct.unpack_from("<I", data, 80)[0]
    tris = []
    for i in range(count):
        v = struct.unpack_from("<9f", data, 84 + i * 50 + 12)
        tris.append([v[0:3], v[3:6], v[6:9]])
    return tris


def write_stl(path, tris):
    """Write triangles as a binary STL. Normals are left zero; OpenSCAD recomputes them."""
    with open(path, "wb") as f:
        f.write(b"\0" * 80 + struct.pack("<I", len(tris)))
        for tri in tris:
            f.write(struct.pack("<12fH", 0, 0, 0, *tri[0], *tri[1], *tri[2], 0))


def setting(name, overrides):
    """A Customizer setting: the override if given, else the default read from the .scad."""
    if name in overrides:
        return overrides[name]
    m = re.search(rf"^{name}\s*=\s*([-\d.]+)\s*;", SCAD.read_text(encoding="utf-8"), re.M)
    if m is None:
        sys.exit(f"no numeric default for {name} in {SCAD.name}")
    return float(m.group(1))


def font(size):
    for name in ("arial.ttf", "DejaVuSans.ttf", "Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def strip(tiles, labels, pad=20):
    """Lay tiles out left to right with a caption under each."""
    f = font(26)
    lines = max(len(label.split("\n")) for label in labels)
    label_h = 12 + lines * 32
    w = sum(t.width for t in tiles)
    h = max(t.height for t in tiles) + label_h + pad
    sheet = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(sheet)
    x = 0
    for tile, label in zip(tiles, labels, strict=False):
        sheet.paste(tile, (x, 0))
        for i, line in enumerate(label.split("\n")):
            tw = draw.textlength(line, font=f)
            draw.text((x + (tile.width - tw) / 2, tile.height + 6 + i * 32), line, fill=INK, font=f)
        x += tile.width
    return sheet


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--openscad", default=os.environ.get("OPENSCAD", NIGHTLY))
    ap.add_argument("--out", type=pathlib.Path, default=DOCS)
    ap.add_argument(
        "--only-variations", action="store_true", help="render gallery/variations.png and stop"
    )
    args = ap.parse_args()
    if shutil.which(args.openscad) is None and not os.path.exists(args.openscad):
        sys.exit(f"OpenSCAD not found at '{args.openscad}'. Pass --openscad or set OPENSCAD.")

    (args.out / "gallery").mkdir(parents=True, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="skimmer-img-")
    r = Renderer(args.openscad, tmp)
    written = []

    def save(img, *path):
        out = args.out.joinpath(*path)
        img.save(out)
        written.append(out.relative_to(args.out.parent).as_posix())

    try:
        # Variations: one basket per entry in VARIATIONS, all at one scale, so the sizes are real.
        # Each basket is shown assembled, with its detachable base sitting in its seat, because
        # the basket alone has an open bottom.
        tiles = []
        for _, d in VARIATIONS:
            seat_z = setting("Basket_height", d) - setting("Base_thickness", d)
            assembled = r.assembly(
                [
                    (r.mesh(Part_to_print="Basket only", **d), (0, 0, 0)),
                    (r.mesh(Part_to_print="Detachable part only", **d), (0, 0, seat_z)),
                ]
            )
            tiles.append(r.shot(assembled, VARIATION_TILE, VARIATION_CAMERA, flip=True, fit=False))
        # Trim every tile to the same rows, the union of what any tile shows, so the scale holds.
        boxes = [ImageChops.difference(t, Image.new("RGB", t.size, BG)).getbbox() for t in tiles]
        top = max(min(b[1] for b in boxes) - 30, 0)
        bottom = min(max(b[3] for b in boxes) + 30, VARIATION_TILE[1])
        tiles = [t.crop((0, top, t.width, bottom)) for t in tiles]
        save(strip(tiles, [label for label, _ in VARIATIONS]), "gallery", "variations.png")
        if args.only_variations:
            print("wrote\n  " + "\n  ".join(written))
            return

        # Hero: the basket as it sits in the skimmer, rim up, seat for the base at the bottom.
        save(
            r.shot(r.mesh(Part_to_print="Basket only"), (1200, 900), THREE_QUARTER, flip=True),
            "hero.png",
        )

        # Both parts as they print, in each mode.
        tiles = [
            r.shot(
                r.mesh(Part_to_print="Basket and detachable part", Detachable_part=m),
                (600, 560),
                THREE_QUARTER,
            )
            for m in ("Base", "Rim")
        ]
        save(
            strip(
                tiles,
                [
                    "Detachable base\nbasket upside down, base nested",
                    "Detachable rim\nbasket upright, rim around it",
                ],
            ),
            "gallery",
            "modes.png",
        )

        # The three fit tests, each as it prints.
        tests = [
            ("Fit test - basket seat", "Basket seat"),
            ("Fit test - detachable part", "Detachable part\nlabelled with its clearance"),
            ("Fit test - skimmer rim", "Skimmer rim"),
        ]
        tiles = [r.shot(r.mesh(Part_to_print=sel), (480, 400), FLAT) for sel, _ in tests]
        labels = [label if "\n" in label else label + "\n " for _, label in tests]
        save(strip(tiles, labels), "gallery", "fit-tests.png")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("wrote\n  " + "\n  ".join(written))


if __name__ == "__main__":
    main()
