#!/usr/bin/env python3
"""
Regenerate the images in docs/ from the current model.

  docs/hero.png               3/4 view of the "Solar path light, 24 mm" preset
  docs/presets.png            the saved presets, one per row
  docs/gallery/variations.png the presets and two other settings side by side, at one scale
  docs/gallery/sections.png   the plug's cross section, square and round, seen end on
  docs/gallery/retention.png  bare, grip rings, screw hole
  docs/gallery/sizes.png      9, 15 and 30 mm connectors at the same scale

Each variant is rendered to STL first and then photographed as an imported
mesh. That gives every face one colour; rendering the .scad directly tints
any surface cut by a subtraction yellow, which reads as a defect in a picture.

Run it after any change that alters geometry, so the README never shows a part
the .scad no longer makes.

Usage:
  python tools/render_images.py
  python tools/render_images.py --openscad "C:/Program Files/OpenSCAD/openscad.com"

Requires Python 3.10+, Pillow and OpenSCAD.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAD = os.path.join(ROOT, "ground-stake-print-horizontal.scad")
PRESETS = os.path.join(ROOT, "ground-stake-print-horizontal.json")
DOCS = os.path.join(ROOT, "docs")
GALLERY = os.path.join(DOCS, "gallery")
SCHEME = "Tomorrow"
PART = "#d9822b"
BG = (248, 248, 248)
INK = (60, 60, 60)

# Cameras are OpenSCAD --camera values: target x,y,z, rotation x,y,z, distance.
# Rotation x is 0 looking straight down and 90 level. The part lies along +x,
# from the leading end of the plug at x = 0 to the point, with the bed at z = 0.
# Rotation z = -28 puts the plug end nearest, and -90 looks back from the point.
# Each set of images shares one camera and is cropped to one box, so the parts
# in a set stay at a common scale.
ANGLED = (0, 0, 0, 62, 0, -28, 0)  # 3/4 view from above, plug end nearest
PLUG_END = (12, 0, 8, 62, 0, -28, 95)  # the same view, close on the connector
SIDE = (70, 0, 10, 72, 0, -12, 260)  # the whole part, nearly side on
END_ON = (8, 0, 11, 90, 0, -90, 80)  # looking back at a cut face from the point
# Looking along the part from behind the plug, so a long part fits a narrow tile.
ALONG = (75, 0, 0, 58, 0, -62, 800)

# The variations line-up: the three saved presets, then two settings the presets do not cover.
# Each entry is (caption, preset or None, extra settings).
VARIATIONS = [
    ("Square post\n15 mm", "Square post 15 mm", {}),
    ("Round tube\n15 mm, grip rings", "Round tube 15 mm ID", {}),
    ("Solar path light\n24 mm", "Solar path light, 24 mm", {}),
    ("30 mm post\nlonger spike", None, dict(Connector_size=30, Spike_length=160)),
    (
        "Screw hole\nshort spike",
        None,
        dict(
            Connector_shape="circle",
            Screw_hole=3.5,
            Grip_rings=2,
            Connector_depth=18,
            Fit_clearance=0.35,
            Spike_length=60,
        ),
    ),
]


class Renderer:
    def __init__(self, openscad, tmp):
        self.openscad = openscad
        self.tmp = tmp
        self.meshes = {}

    def run(self, args, what):
        proc = subprocess.run([self.openscad] + args, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            sys.exit(f"OpenSCAD failed on {what}:\n{proc.stdout}{proc.stderr}")

    def mesh(self, preset=None, **defines):
        """STL for one configuration, rendered once and reused."""
        key = (preset, tuple(sorted(defines.items())))
        if key not in self.meshes:
            out = os.path.join(self.tmp, f"part{len(self.meshes)}.stl")
            args = ["-o", out]
            if preset:
                args += ["-p", PRESETS, "-P", preset]
            for name, value in defines.items():
                literal = value
                if isinstance(value, bool):
                    literal = "true" if value else "false"
                elif isinstance(value, str):
                    literal = f'"{value}"'
                args += ["-D", f"{name}={literal}"]
            self.run(args + [SCAD], preset or str(defines))
            self.meshes[key] = out
        return self.meshes[key]

    def clip(self, stl, x_max):
        """The same part cut off square at x = x_max, keeping the plug end, as
        a new STL. Cutting in a separate export keeps the cut face the same
        colour as the rest."""
        n = len(os.listdir(self.tmp))
        wrapper = os.path.join(self.tmp, f"cut{n}.scad")
        out = os.path.join(self.tmp, f"cut{n}.stl")
        with open(wrapper, "w", encoding="utf-8") as f:
            f.write(
                f'intersection() {{ import("{stl.replace(os.sep, "/")}"); '
                f"translate([-500, -500, -500]) cube([{500 + x_max}, 1000, 1000]); }}\n"
            )
        self.run(["-o", out, wrapper], stl)
        return out

    def shot(self, stl, size, camera, ortho=False, fit=False):
        """Photograph an STL and return the image."""
        n = len(os.listdir(self.tmp))
        wrapper = os.path.join(self.tmp, f"shot{n}.scad")
        png = os.path.join(self.tmp, f"shot{n}.png")
        with open(wrapper, "w", encoding="utf-8") as f:
            f.write(f'color("{PART}") import("{stl.replace(os.sep, "/")}");\n')
        args = [
            "-o",
            png,
            f"--imgsize={size[0]},{size[1]}",
            f"--camera={','.join(str(c) for c in camera)}",
            f"--colorscheme={SCHEME}",
        ]
        if ortho:
            args.append("--projection=o")
        if fit:
            args += ["--viewall", "--autocenter"]
        self.run(args + [wrapper], stl)
        return Image.open(png).convert("RGB")


def crop_common(images, margin=24):
    """Crop every image to the one box that holds the part in all of them, so
    a set rendered with one camera keeps its common scale."""
    boxes = [ImageChops.difference(im, Image.new("RGB", im.size, BG)).getbbox() for im in images]
    boxes = [b for b in boxes if b]
    w, h = images[0].size
    box = (
        max(min(b[0] for b in boxes) - margin, 0),
        max(min(b[1] for b in boxes) - margin, 0),
        min(max(b[2] for b in boxes) + margin, w),
        min(max(b[3] for b in boxes) + margin, h),
    )
    return [im.crop(box) for im in images]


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


def column(tiles, labels, label_w=300):
    """Stack tiles top to bottom with a caption to the left of each. A part
    lying down is long and low, so rows suit it better than columns."""
    f = font(26)
    w = label_w + max(t.width for t in tiles)
    h = sum(t.height for t in tiles)
    sheet = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(sheet)
    y = 0
    for tile, label in zip(tiles, labels, strict=False):
        sheet.paste(tile, (label_w, y))
        rows = label.split("\n")
        top = y + (tile.height - len(rows) * 32) / 2
        for i, line in enumerate(rows):
            draw.text((30, top + i * 32), line, fill=INK, font=f)
        y += tile.height
    return sheet


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--openscad", default=os.environ.get("OPENSCAD", "openscad"))
    ap.add_argument(
        "--only-variations", action="store_true", help="render gallery/variations.png and stop"
    )
    args = ap.parse_args()
    if shutil.which(args.openscad) is None and not os.path.exists(args.openscad):
        sys.exit(f"OpenSCAD not found at '{args.openscad}'. Pass --openscad or set OPENSCAD.")

    os.makedirs(GALLERY, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="stake-img-")
    r = Renderer(args.openscad, tmp)
    written = []

    def save(img, *path):
        out = os.path.join(DOCS, *path)
        img.save(out)
        written.append(os.path.relpath(out, ROOT).replace(os.sep, "/"))

    try:
        with open(PRESETS, encoding="utf-8") as f:
            presets = list(json.load(f)["parameterSets"].keys())

        # Variations: presets and other settings side by side, lying as they print, at one scale.
        tiles = crop_common(
            [r.shot(r.mesh(p, **d), (420, 1000), ALONG, ortho=True) for _, p, d in VARIATIONS]
        )
        save(strip(tiles, [label for label, _, _ in VARIATIONS]), "gallery", "variations.png")
        if args.only_variations:
            print("wrote\n  " + "\n  ".join(written))
            return

        # Hero: the printed preset, lying as it prints.
        hero = r.shot(r.mesh("Solar path light, 24 mm"), (2400, 1500), ANGLED, fit=True)
        save(crop_common([hero], 40)[0], "hero.png")

        # Presets, whole part, one per row, at one scale.
        tiles = crop_common([r.shot(r.mesh(p), (1600, 1000), SIDE, ortho=True) for p in presets])
        labels = [p.replace(", ", ",\n").replace(" 15 mm", "\n15 mm") for p in presets]
        save(column(tiles, labels), "presets.png")

        # The plug's cross section, cut halfway along the plug and seen end on,
        # so the flat that sits on the bed shows.
        shapes = [("square", "Square post"), ("circle", "Round tube")]
        tiles = crop_common(
            [
                r.shot(
                    r.clip(r.mesh(Connector_shape=s, Connector_size=24, Connector_depth=30), 15),
                    (800, 800),
                    END_ON,
                    ortho=True,
                )
                for s, _ in shapes
            ],
            60,
        )
        # A line along the bottom of both sections marks the print bed.
        for tile in tiles:
            y = tile.height - 60
            ImageDraw.Draw(tile).line([(10, y), (tile.width - 10, y)], fill=INK, width=4)
        save(
            strip(tiles, [f"{label}\ncut through the plug" for _, label in shapes]),
            "gallery",
            "sections.png",
        )

        # Retention hardware on a round connector, plug end only.
        steps = [
            ("Bare\n ", dict()),
            ("Grip rings\n+ 0.3 fit", dict(Grip_rings=2, Fit_clearance=0.3)),
            (
                "Screw hole\n+ rings",
                dict(Screw_hole=3.5, Grip_rings=2, Connector_depth=18, Fit_clearance=0.35),
            ),
        ]
        tiles = crop_common(
            [
                r.shot(
                    r.clip(r.mesh(Connector_shape="circle", **d), d.get("Connector_depth", 15) + 6),
                    (900, 800),
                    PLUG_END,
                )
                for _, d in steps
            ],
            40,
        )
        save(strip(tiles, [label for label, _ in steps]), "gallery", "retention.png")

        # Sizes at one fixed scale, so the difference is real.
        sizes = [9, 15, 30]
        tiles = crop_common(
            [r.shot(r.mesh(Connector_size=s), (1600, 1000), SIDE, ortho=True) for s in sizes]
        )
        save(column(tiles, [f"{s} mm\nconnector" for s in sizes]), "gallery", "sizes.png")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("wrote\n  " + "\n  ".join(written))


if __name__ == "__main__":
    main()
