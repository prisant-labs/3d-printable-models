"""Verify the pool skimmer basket against the model.

Stage 0 lints the Customizer from the nightly's parameter export (customizer.py) and checks that
the guards stop a bad value on both builds. Stage 1 renders configs A-D with "Basket and
detachable part" on the OpenSCAD 2025.12 nightly (Manifold) and runs the v1.4 checks, plus an
optional regression gate against an earlier version of the file, turned on with --baseline. Stage
2 renders every Part_to_print selection for A-D and checks the single-part rule and the fit-test
coupons. With --reference, every mesh from stages 1 and 2 is also compared with the same-named
mesh in that folder. Stage 3 renders and previews on OpenSCAD 2021.01 (CGAL). Prints one line per
check and exits non-zero if any check fails.

--tolerance applies to --reference. 0 (the default) demands the same triangle count and volume;
a positive value, such as 0.005 for 0.5%, allows that relative volume change per body and demands
the same number of holes through each body instead. --baseline-tolerance does the same for the
--baseline gate and defaults to 0.005, because the v1.5 render speed-up changed the facet count,
so v1.5's triangles can no longer match an older file's exactly.

Usage:
    python -I verify.py [--scad PATH] [--baseline PATH] [--baseline-tolerance FRACTION]
                        [--reference DIR] [--tolerance FRACTION] [--skip-2021] [--keep DIR]

OpenSCAD paths default to the Windows installs and can be overridden with the environment
variables OPENSCAD_NIGHTLY and OPENSCAD_2021.
"""

import argparse
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

import numpy as np
import trimesh

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I leaves the script's folder off sys.path
import customizer  # noqa: E402

DEFAULT_SCAD = HERE.parent / "pool-skimmer-basket.scad"
NIGHTLY = os.environ.get("OPENSCAD_NIGHTLY", "C:/Program Files/OpenSCAD (Nightly)/openscad.com")
OS2021 = os.environ.get("OPENSCAD_2021", "C:/Program Files/OpenSCAD/openscad.com")
PLA_DENSITY = 1.24  # g/cm3

BOTH = "Basket and detachable part"
SINGLE_PARTS = [
    "Basket only",
    "Detachable part only",
    "Fit test - basket seat",
    "Fit test - detachable part",
    "Fit test - skimmer rim",
]
# The size of the first basket that printed and fitted: 185 mm top, 183 mm bottom, 195 mm tall.
TARGET = {"Top_diameter": 185, "Bottom_diameter": 183, "Basket_height": 195}
CONFIGS = {
    "A": {"Detachable_part": "Base"},
    "B": {"Detachable_part": "Rim"},
    "C": {"Detachable_part": "Base", **TARGET},
    "D": {"Detachable_part": "Rim", **TARGET},
}
# v1.4, the regression baseline, predates the customizer tidy-up's parameter names
V14_NAMES = {
    "Top_diameter": "TOP_DIAMETER",
    "Bottom_diameter": "BOTTOM_DIAMETER",
    "Basket_height": "BASKET_HEIGHT",
}

# A bad value stops the render with a message naming the parameter, its value and the limit it
# breaks.
# Each entry is (parameter, bad value, text the message must contain).
GUARD_PROBES = [
    ("Side_hole_width", 0, "Side_hole_width is 0 mm; it must be more than 0 mm."),
    ("Detachable_part", "Lid", 'Detachable_part is "Lid"; it must be one of'),
    ("Fit_clearance", 3, "Fit_clearance is 3 mm; it must be between 0 and 2 mm."),
    ("Side_hole_spacing", 0, "Side_hole_spacing is 0 mm; it must be more than 0 mm"),
    (
        "Coupon_label_depth",
        5,
        "Coupon_label_depth is 5 mm; it must be more than 0 mm and less than",
    ),
    (
        "Circle_facets",
        2.5,
        "Circle_facets is 2.5; it must be 0 (automatic) or a whole number, 3 or more.",
    ),
]

# The README's fit-test procedure prints the detachable-part ring at these clearances
FIT_TEST_CLEARANCES = [0.15, 0.25, 0.35]

results = []  # (config, check, passed, detail)


def record(cfg, check, passed, detail):
    results.append((cfg, check, bool(passed), detail))
    print(f"[{'PASS' if passed else 'FAIL'}] {cfg} {check}: {detail}", flush=True)


def read_params(scad_text):
    """Top-level numeric assignments from the .scad file, e.g. Fit_clearance = 0.25."""
    params = {}
    for m in re.finditer(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(-?[\d.]+)\s*;", scad_text, re.M):
        params[m.group(1)] = float(m.group(2))
    return params


def v14_overrides(overrides):
    """The same configuration in v1.4's parameter names."""
    out = {V14_NAMES[k]: v for k, v in overrides.items() if k in V14_NAMES}
    out["DETACH_BASE"] = 1 if overrides.get("Detachable_part", "Base") == "Base" else 0
    return out


def is_base(overrides):
    return overrides.get("Detachable_part", "Base") == "Base"


def defines(overrides):
    args = []
    for k, v in overrides.items():
        if isinstance(v, bool):
            value = "true" if v else "false"
        elif isinstance(v, str):
            value = f'"{v}"'
        else:
            value = v
        args += ["-D", f"{k}={value}"]
    return args


def run(cmd):
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return p.returncode, p.stdout + p.stderr, time.time() - t0


def warnings_in(log):
    return [line for line in log.splitlines() if re.search(r"WARNING|ERROR", line)]


def render_nightly(scad, overrides, stl):
    code, log, secs = run(
        [NIGHTLY, "--backend=manifold", "-o", str(stl), *defines(overrides), str(scad)]
    )
    status = re.search(r"Status:\s+(\w+)", log)
    ok = code == 0 and status is not None and status.group(1) == "NoError" and not warnings_in(log)
    return ok, log, secs


def bodies_of(stl):
    mesh = trimesh.load(stl, force="mesh")
    return mesh, sorted(mesh.split(only_watertight=False), key=lambda b: -b.volume)


def radii_at(body, z, center):
    sec = body.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return None
    return np.hypot(sec.vertices[:, 0] - center[0], sec.vertices[:, 1] - center[1])


def rmin_at(body, z, center):
    """Smallest distance from the axis to the section's edges, not just its vertices. A faceted
    circle's section is the same polygon however its facets are triangulated, but a triangulation
    can add vertices part-way along an edge, which would move a vertex-only minimum by up to the
    facet sag."""
    sec = body.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return None
    best = math.inf
    for line in sec.discrete:
        a = line[:-1, :2] - center
        d = line[1:, :2] - line[:-1, :2]
        t = np.clip(-(a * d).sum(axis=1) / np.maximum((d * d).sum(axis=1), 1e-12), 0, 1)
        p = a + t[:, None] * d
        best = min(best, float(np.hypot(p[:, 0], p[:, 1]).min()))
    return best


def inner_corner_at(body, z, center):
    """Corner radius of the innermost boundary in the section: the largest vertex radius within
    0.05 mm of that boundary's closest approach. For a faceted circle this is the facet corners'
    radius, which a triangulation cannot move, so it compares like with like against an outer
    surface's largest radius."""
    rr = radii_at(body, z, center)
    return float(rr[rr <= rmin_at(body, z, center) + 0.05].max())


def xy_center(body):
    lo, hi = body.bounds
    return (lo[:2] + hi[:2]) / 2


def numeric(overrides):
    return {k: float(v) for k, v in overrides.items() if not isinstance(v, str)}


def params_for(p, overrides):
    return {**p, **numeric(overrides)}


def genus(body):
    """Holes through a closed body: 1 - Euler characteristic / 2."""
    return int(round(1 - body.euler_number / 2))


# ---------------------------------------------------------------- stage 0: Customizer and guards


def check_customizer(scad, text, workdir):
    params = customizer.export_params(scad, workdir / "customizer.param.json")
    for check, ok, detail in customizer.lint(text, params):
        record("-", check, ok, detail)


def check_guards(scad, builds, workdir):
    for build_name, exe in builds:
        for name, value, want in GUARD_PROBES:
            if build_name == "2021.01" and name != "Side_hole_width":
                # The Side_hole_width guard example runs on both builds; the rest only on the
                # fast nightly.
                continue
            code, log, secs = run(
                [exe, "-o", str(workdir / "guard.stl"), *defines({name: value}), str(scad)]
            )
            stopped = code != 0 and "Assertion" in log
            record(
                "-",
                f"guard {name} ({build_name})",
                stopped and want in log,
                f"{name}={value!r}: stopped={stopped}, message found={want in log}",
            )


# ---------------------------------------------------------------- stage 1: both parts (v1.4 checks)


def check_both_parts(cfg, stl, p, overrides, log):
    q = params_for(p, overrides)
    h = q["Basket_height"]
    bt, rh, c = q["Base_thickness"], q["Rim_height"], q["Fit_clearance"]
    tan_ia = math.tan(math.radians(q["Interface_angle"]))
    detach_base = is_base(overrides)

    mesh, bodies = bodies_of(stl)
    vols = ", ".join(f"{b.volume / 1000:.1f}" for b in bodies)
    ok = len(bodies) == 2 and all(b.is_watertight for b in bodies) and mesh.is_watertight
    record(
        cfg,
        "clean solids",
        ok,
        f"{len(bodies)} bodies, each watertight={all(b.is_watertight for b in bodies)}, "
        f"combined watertight={mesh.is_watertight}; volumes {vols} cm3; "
        f"{len(mesh.faces)} triangles",
    )
    if len(bodies) != 2:
        return
    basket, part = bodies
    bc, pc = xy_center(basket), xy_center(part)

    beside = "NOTE: the detachable" in log
    if float(np.hypot(*(pc - bc))) < 1:
        part_h = bt if detach_base else rh
        gaps = []
        for z in (0.02, part_h - 0.02):
            rb, rp = radii_at(basket, z, bc), radii_at(part, z, pc)
            gaps.append(
                rmin_at(basket, z, bc) - rp.max()
                if detach_base
                else rmin_at(part, z, pc) - rb.max()
            )
        gap = min(gaps)
        record(
            cfg,
            "separable layout",
            gap >= q["Nested_part_min_gap"] - 0.01 and not beside,
            f"nested, measured gap {gap:.2f} mm",
        )
    else:
        clear = part.bounds[0][0] - basket.bounds[1][0]
        record(
            cfg,
            "separable layout",
            beside and clear >= q["Nested_part_min_gap"] - 0.01,
            f"placed beside, {clear:.2f} mm clear of the basket, note echoed={beside}",
        )

    ts = (0.5, 2.0, 3.5) if detach_base else (0.5, 3.0, 5.5)
    diffs, seat_r, part_r = [], [], []
    for t in ts:
        if detach_base:
            s = inner_corner_at(basket, h - bt + t, bc)  # seat corners, measured from its inner end
            r = radii_at(part, t, pc).max()  # base, measured from its wide face
            diffs.append(s - r)
        else:
            s = radii_at(basket, h - rh + t, bc).max()  # flare
            r = inner_corner_at(part, t, pc)  # rim bore corners
            diffs.append(r - s)
        seat_r.append(s)
        part_r.append(r)
    seat_slope = abs(seat_r[-1] - seat_r[0]) / (ts[-1] - ts[0])
    part_slope = abs(part_r[-1] - part_r[0]) / (ts[-1] - ts[0])
    ok = (
        all(abs(d - c) < 0.02 for d in diffs)
        and abs(seat_slope - tan_ia) < 0.01
        and abs(part_slope - tan_ia) < 0.01
    )
    record(
        cfg,
        "seat matches part",
        ok,
        f"gap {', '.join(f'{d:.3f}' for d in diffs)} mm (want {c}); slope seat {seat_slope:.3f}, "
        f"part {part_slope:.3f} (want {tan_ia:.3f})",
    )

    if cfg == "A":
        z = (
            h - (bt + q["Side_hole_row_spacing"] + q["Side_hole_height"] / 2)
            if detach_base
            else bt + q["Side_hole_row_spacing"] + q["Side_hole_height"] / 2
        )
        sec = basket.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        # The row of holes cuts the wall into separate pieces, one closed loop each in the section.
        # A hole is the gap between neighbouring pieces, measured between their outer corners.
        # Measuring between loops, not between any two vertices, keeps a long facet edge from being
        # read as a hole.
        pts = np.vstack([loop[:, :2] - bc for loop in sec.discrete])
        ids = np.concatenate([np.full(len(loop), i) for i, loop in enumerate(sec.discrete)])
        r = np.hypot(pts[:, 0], pts[:, 1])
        keep = r > r.max() - 0.05
        pts, ids = pts[keep], ids[keep]
        order = np.argsort(np.arctan2(pts[:, 1], pts[:, 0]))
        pts, ids = pts[order], ids[order]
        nxt = np.roll(np.arange(len(pts)), -1)
        across = ids != ids[nxt]
        holes = np.linalg.norm(pts[nxt][across] - pts[across], axis=1)
        want = q["Side_hole_width"]
        record(
            cfg,
            "exact holes",
            len(holes) > 0 and float(np.abs(holes - want).max()) < 0.02,
            f"{len(holes)} holes in the row; width min {holes.min():.3f}, "
            f"median {np.median(holes):.3f}, "
            f"max {holes.max():.3f} mm (want {want})",
        )

    # The largest circle, the rim's outer edge, stays within 0.02 mm of a true circle.
    # Its section is a regular polygon; a polygon of n sides and radius R strays
    # R * (1 - cos(180/n)) inside it.
    z_rim = rh / 2 if detach_base else h - rh / 2
    rr = radii_at(basket, z_rim, bc)
    edge = rr[rr > rr.max() - 0.001]
    n_sides, r_max = len(edge), float(rr.max())
    gap = r_max * (1 - math.cos(math.pi / n_sides)) if n_sides >= 3 else math.inf
    record(
        cfg,
        "circle tolerance",
        gap <= 0.02 + 1e-6,
        f"rim edge has {n_sides} facets at radius {r_max:.2f} mm; "
        f"largest gap to a true circle {gap:.4f} mm "
        f"(limit 0.02)",
    )

    if cfg in ("A", "C") and detach_base:
        r = radii_at(part, bt - 0.01, pc)
        r_out = r.max()
        margin = r_out - r[r < r_out - 0.01].max()
        want = q["Base_hole_edge_margin"]
        record(
            cfg,
            "base edge margin",
            margin >= want - 0.02,
            f"{margin:.2f} mm of solid edge on the narrow face (want at least {want})",
        )


def compare_meshes(cfg, check, stl, ref_stl, tolerance):
    """Exact: same triangles and volumes.

    Tolerance: volumes within the fraction, and the same number of holes through each body."""
    mesh, bodies = bodies_of(stl)
    ref_mesh, ref_bodies = bodies_of(ref_stl)
    same_count = len(bodies) == len(ref_bodies)
    pairs = list(zip(bodies, ref_bodies, strict=False))
    if tolerance == 0:
        vol_diffs = [abs(a.volume - b.volume) / 1000 for a, b in pairs]
        ok = same_count and len(mesh.faces) == len(ref_mesh.faces) and max(vol_diffs) < 1e-4
        record(
            cfg,
            check,
            ok,
            f"triangles {len(mesh.faces)} vs {len(ref_mesh.faces)}; largest volume "
            f"difference {max(vol_diffs):.6f} cm3",
        )
    else:
        rel = [abs(a.volume - b.volume) / b.volume for a, b in pairs]
        holes = [(genus(a), genus(b)) for a, b in pairs]
        ok = same_count and max(rel) <= tolerance and all(a == b for a, b in holes)
        record(
            cfg,
            check,
            ok,
            f"largest volume change {max(rel):.4%} (limit {tolerance:.2%}); holes through "
            f"each body {[a for a, _ in holes]} vs {[b for _, b in holes]}; "
            f"triangles {len(mesh.faces)} vs {len(ref_mesh.faces)}",
        )


def check_regression(cfg, stl, baseline_stl, tolerance):
    compare_meshes(cfg, "matches v1.4", stl, baseline_stl, tolerance)


# ---------------------------------------------------------------- stage 2: selector and coupons


def check_selections(cfg, scad, p, overrides, workdir):
    q = params_for(p, overrides)
    h, bt, rh = q["Basket_height"], q["Base_thickness"], q["Rim_height"]
    detach_base = is_base(overrides)
    meshes = {}
    for sel in SINGLE_PARTS:
        stl = workdir / f"{cfg}_{sel.replace(' ', '_')}.stl"
        ok, log, secs = render_nightly(scad, {**overrides, "Part_to_print": sel}, stl)
        if not ok:
            record(cfg, f"one part: {sel}", False, f"render failed: {warnings_in(log)[:2]}")
            continue
        mesh, bodies = bodies_of(stl)
        meshes[sel] = (mesh, bodies)
        record(
            cfg,
            f"one part: {sel}",
            len(bodies) == 1 and mesh.is_watertight,
            f"{len(bodies)} body, watertight={mesh.is_watertight}, "
            f"{mesh.volume / 1000:.1f} cm3, {secs:.1f} s",
        )
    if len(meshes) != len(SINGLE_PARTS):
        return {}
    check_overhangs(cfg, meshes, q["Side_hole_width"])
    basket = meshes["Basket only"][1][0]
    part = meshes["Detachable part only"][1][0]
    seat_c = meshes["Fit test - basket seat"][1][0]
    part_c = meshes["Fit test - detachable part"][1][0]
    rim_c = meshes["Fit test - skimmer rim"][1][0]
    o = np.zeros(2)

    # seat coupon height
    hs = q["Coupon_seat_height"]
    ext = seat_c.bounds[1][2] - seat_c.bounds[0][2]
    record(
        cfg,
        "seat coupon height",
        abs(ext - hs) < 0.01 and abs(seat_c.bounds[0][2]) < 0.01,
        f"{ext:.3f} mm tall from z=0 (want {hs})",
    )

    # seat coupon's seat matches the basket's, at matching heights
    end_h = bt if detach_base else rh
    diffs = []
    for t in (0.5, end_h / 2, end_h - 0.5):
        if detach_base:
            a, b = rmin_at(seat_c, hs - bt + t, o), rmin_at(basket, h - bt + t, o)
        else:
            a, b = radii_at(seat_c, hs - rh + t, o).max(), radii_at(basket, h - rh + t, o).max()
        diffs.append(abs(a - b))
    record(
        cfg,
        "seat coupon matches basket",
        max(diffs) < 0.01,
        f"largest seat radius difference {max(diffs):.4f} mm at three heights",
    )

    # part coupon's fit surface matches the full part's
    diffs = []
    for t in (0.5, 2.0, 3.5) if detach_base else (0.5, 3.0, 5.5):
        if detach_base:
            a, b = radii_at(part_c, t, o).max(), radii_at(part, t, o).max()
        else:
            a, b = rmin_at(part_c, t, o), rmin_at(part, t, o)
        diffs.append(abs(a - b))
    record(
        cfg,
        "part coupon matches part",
        max(diffs) < 0.01,
        f"largest fit-surface radius difference {max(diffs):.4f} mm at three heights",
    )

    # the label is engraved
    stl = workdir / f"{cfg}_part_coupon_nolabel.stl"
    ok, log, _ = render_nightly(
        scad,
        {**overrides, "Part_to_print": "Fit test - detachable part", "Coupon_label": False},
        stl,
    )
    if ok:
        nolabel = trimesh.load(stl, force="mesh").volume
        label_ok = nolabel - part_c.volume > 1.0  # at least 1 mm3 of engraving removed
        _, label_log, _ = run(
            [
                NIGHTLY,
                "--backend=manifold",
                "-o",
                str(workdir / "label.stl"),
                *defines({**overrides, "Part_to_print": "Fit test - detachable part"}),
                str(scad),
            ]
        )
        want = f"{q['Fit_clearance']:g}"
        echoed = f"SUMMARY coupon label: {want} " in label_log
        record(
            cfg,
            "part coupon label",
            label_ok and echoed,
            f'engraving removes {nolabel - part_c.volume:.1f} mm3; label "{want}" echoed={echoed}',
        )
    else:
        record(cfg, "part coupon label", False, "the Coupon_label=false render failed")

    # rim coupon height, and its rim matches the basket's rim end
    hr = q["Coupon_rim_height"]
    ext = rim_c.bounds[1][2] - rim_c.bounds[0][2]
    if detach_base:
        pairs = [(0.5, 0.5), (3.0, 3.0)]  # flange on the bed, then the wall above it
    else:
        pairs = [(hr - 0.5, h - 0.5), (hr - 3.0, h - 3.0)]  # flare at the top
    diffs = []
    for zc, zb in pairs:
        rc, rb = radii_at(rim_c, zc, o), radii_at(basket, zb, o)
        diffs += [abs(rc.max() - rb.max()), abs(rmin_at(rim_c, zc, o) - rmin_at(basket, zb, o))]
    record(
        cfg,
        "rim coupon",
        abs(ext - hr) < 0.01 and max(diffs) < 0.01,
        f"{ext:.3f} mm tall (want {hr}); largest rim radius difference {max(diffs):.4f} mm; "
        f"{int(round(1 - rim_c.euler_number / 2)) - 1} side holes in the band",
    )

    if cfg == "C":
        check_clearance_ladder(cfg, scad, overrides, workdir, detach_base)

    return {
        "basket": basket.volume,
        "part": part.volume,
        "seat": seat_c.volume,
        "part_coupon": part_c.volume,
        "rim": rim_c.volume,
    }


def check_clearance_ladder(cfg, scad, overrides, workdir, detach_base):
    """The README's fit test prints the detachable-part ring at three clearances. Each ring must
    carry its own label, and its fit surface must move by exactly the clearance step."""
    sizes, labels = [], []
    for c in FIT_TEST_CLEARANCES:
        stl = workdir / f"{cfg}_part_coupon_c{c}.stl"
        ok, log, _ = render_nightly(
            scad,
            {**overrides, "Part_to_print": "Fit test - detachable part", "Fit_clearance": c},
            stl,
        )
        if not ok:
            record(cfg, "fit-test clearances", False, f"the Fit_clearance={c} render failed")
            return
        ring = trimesh.load(stl, force="mesh")
        sizes.append(
            radii_at(ring, 0.5, np.zeros(2)).max()
            if detach_base
            else rmin_at(ring, 0.5, np.zeros(2))
        )
        labels.append(f"SUMMARY coupon label: {c:g} " in log)
    steps = [abs(y - x) for x, y in zip(sizes, sizes[1:], strict=False)]
    want = [
        round(y - x, 6) for x, y in zip(FIT_TEST_CLEARANCES, FIT_TEST_CLEARANCES[1:], strict=False)
    ]
    ok = all(labels) and all(abs(st - w) < 0.005 for st, w in zip(steps, want, strict=False))
    record(
        cfg,
        "fit-test clearances",
        ok,
        f"rings at {', '.join(f'{c:g}' for c in FIT_TEST_CLEARANCES)} mm: "
        f"labels echoed {labels}; fit surface "
        f"moves {', '.join(f'{x:.3f}' for x in steps)} mm between them "
        f"(want {', '.join(f'{w:g}' for w in want)})",
    )


def overhang(mesh):
    """Downward faces above the bed.

    Returns the area steeper than 45 degrees from vertical but not flat (mm2), the flat area (mm2),
    the number of flat patches, and the widest flat patch measured across the radius (mm). A
    45-degree face sits exactly on the limit, so the limit carries 0.01 degrees of tolerance. A side
    hole's top is a flat patch exactly Side_hole_width across; a flat patch around the axis, such as
    a rim's underside, counts as infinitely wide."""
    nz = mesh.face_normals[:, 2]
    area = mesh.area_faces
    above_bed = mesh.triangles_center[:, 2] > mesh.bounds[0][2] + 0.01
    flat = above_bed & (nz < -0.9999)
    steep = above_bed & ~flat & (nz < -math.sin(math.radians(45.01)))
    flat_ids = np.nonzero(flat)[0]
    adj = mesh.face_adjacency
    pairs = adj[flat[adj[:, 0]] & flat[adj[:, 1]]]
    patches = (
        trimesh.graph.connected_components(pairs, nodes=flat_ids, min_len=1)
        if len(flat_ids)
        else []
    )
    center = xy_center(mesh)
    widest = 0.0
    for patch in patches:
        pts = mesh.vertices[np.unique(mesh.faces[patch])][:, :2] - center
        mid = pts.mean(axis=0)
        r = float(np.hypot(*mid))
        if r < 1:
            return float(area[steep].sum()), float(area[flat].sum()), len(patches), math.inf
        across = pts[:, 0] * mid[1] / r - pts[:, 1] * mid[0] / r  # distance from the radial line
        widest = max(widest, float(across.max() - across.min()))
    return float(area[steep].sum()), float(area[flat].sum()), len(patches), widest


def check_overhangs(cfg, meshes, hole_width):
    """The support claim in the README: nothing overhangs past 45 degrees, and every flat
    downward face is the top of a side hole, which the printer bridges."""
    parts = []
    ok = True
    for sel, (mesh, _) in meshes.items():
        steep, flat, n, widest = overhang(mesh)
        ok &= steep < 1.0 and widest <= hole_width + 0.05
        parts.append(
            f"{sel}: {steep:.2f} mm2 past 45 degrees, {n} flat patches"
            + (f" up to {widest:.2f} mm across" if n else "")
        )
    record(
        cfg,
        "overhang",
        ok,
        f"want 0 past 45 degrees and flat patches only at hole tops ({hole_width:g} mm "
        f"across): {'; '.join(parts)}",
    )


def check_mass(cfg, vols):
    if not vols:
        return
    lines = []
    ok = True
    for name, ref, limit in (
        ("seat", "basket", 0.10),
        ("part_coupon", "part", 0.40),
        ("rim", "basket", 0.20),
    ):
        share = vols[name] / vols[ref]
        ok &= share <= limit
        lines.append(
            f"{name} {vols[name] / 1000:.1f} cm3 = {vols[name] / 1000 * PLA_DENSITY:.0f} g PLA "
            f"({share:.0%} of the {ref}, limit {limit:.0%})"
        )
    record(cfg, "coupon material", ok, "; ".join(lines))


# ---------------------------------------------------------------- stage 3: OpenSCAD 2021.01


def check_2021(cfg, scad, overrides, workdir, label, render=True):
    tag = label.replace(" ", "_")
    if render:
        stl = workdir / f"{cfg}_{tag}_2021.stl"
        code, out, secs = run([OS2021, "-o", str(stl), *defines(overrides), str(scad)])
        warns = warnings_in(out)
        simple = re.search(r"Simple:\s+(\w+)", out)
        volumes = re.search(r"Volumes:\s+(\d+)", out)
        ok = code == 0 and not warns and simple and simple.group(1) == "yes"
        record(
            cfg,
            f"render 2021.01 ({label})",
            ok,
            f"{secs:.0f} s, Simple: {simple.group(1) if simple else '?'}, "
            f"Volumes: {volumes.group(1) if volumes else '?'}, warnings: {len(warns)}",
        )

    png = workdir / f"{cfg}_{tag}_2021_preview.png"
    code, out, secs = run(
        [OS2021, "--preview", "-o", str(png), "--imgsize=400,400", *defines(overrides), str(scad)]
    )
    elems = re.search(r"Normalized CSG tree has (\d+) elements", out)
    warns = warnings_in(out)
    record(
        cfg,
        f"preview 2021.01 ({label})",
        code == 0 and elems is not None and not warns,
        f"{secs:.0f} s, {elems.group(1) if elems else 'no'} elements, warnings: {len(warns)}",
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scad", type=pathlib.Path, default=DEFAULT_SCAD)
    ap.add_argument(
        "--baseline",
        type=pathlib.Path,
        default=pathlib.Path("none"),
        help="an earlier .scad file whose 'both parts' output must match this one; off by default",
    )
    ap.add_argument(
        "--reference",
        type=pathlib.Path,
        help="folder of meshes kept by an earlier --keep run; every mesh must match its namesake",
    )
    ap.add_argument(
        "--tolerance",
        type=float,
        default=0.0,
        help="for --reference: 0 for an exact match; otherwise the relative volume change per body",
    )
    ap.add_argument(
        "--baseline-tolerance",
        type=float,
        default=0.005,
        help="the same for --baseline; 0 demands an exact match",
    )
    ap.add_argument("--skip-2021", action="store_true")
    ap.add_argument("--keep", type=pathlib.Path, help="keep meshes and previews in this folder")
    args = ap.parse_args()

    scad = args.scad.resolve()
    text = scad.read_text(encoding="utf-8")
    params = read_params(text)
    has_selector = "Part_to_print" in text
    workdir = args.keep or pathlib.Path(tempfile.mkdtemp(prefix="skimmer-verify-"))
    workdir.mkdir(parents=True, exist_ok=True)
    print(f"model: {scad}\nmeshes: {workdir}")
    for cfg, ov in CONFIGS.items():
        size = (
            f"{ov['Top_diameter']} x {ov['Bottom_diameter']} x {ov['Basket_height']} mm"
            if "Top_diameter" in ov
            else "default size"
        )
        print(f"config {cfg}: {size}, detachable {ov['Detachable_part'].lower()}")
    print()

    # stage 0
    check_customizer(scad, text, workdir)
    check_guards(
        scad, [("2025.12", NIGHTLY)] + ([] if args.skip_2021 else [("2021.01", OS2021)]), workdir
    )

    # stage 1
    for cfg, base_overrides in CONFIGS.items():
        overrides = {**base_overrides, "Part_to_print": BOTH}
        stl = workdir / f"{cfg}_both.stl"
        ok, log, secs = render_nightly(scad, overrides, stl)
        status = re.search(r"Status:\s+(\w+)", log)
        record(
            cfg,
            "render 2025.12",
            ok,
            f"{secs:.1f} s, Status: {status.group(1) if status else '?'}, "
            f"warnings: {len(warnings_in(log))}",
        )
        if not ok:
            continue
        check_both_parts(cfg, stl, params, overrides, log)
        if str(args.baseline) != "none":
            base_stl = workdir / f"{cfg}_baseline.stl"
            bok, _, _ = render_nightly(
                args.baseline.resolve(), v14_overrides(base_overrides), base_stl
            )
            if bok:
                check_regression(cfg, stl, base_stl, args.baseline_tolerance)
            else:
                record(cfg, "matches v1.4", False, "the v1.4 baseline render failed")
        if cfg in ("A", "C"):
            png = workdir / f"{cfg}_nightly_preview.png"
            code, out, secs = run(
                [
                    NIGHTLY,
                    "--preview",
                    "-o",
                    str(png),
                    "--imgsize=400,400",
                    *defines(overrides),
                    str(scad),
                ]
            )
            elems = re.search(r"Normalized CSG tree has (\d+) elements", out)
            record(
                cfg,
                "preview 2025.12",
                code == 0 and elems is not None and not warnings_in(out),
                f"{secs:.1f} s, {elems.group(1) if elems else 'no'} elements, "
                f"warnings: {len(warnings_in(out))}",
            )

    # stage 2
    if has_selector:
        code, log, _ = run(
            [NIGHTLY, "--backend=manifold", "-o", str(workdir / "default.stl"), str(scad)]
        )
        default_ok = code == 0 and 'SUMMARY part: Basket only"' in log
        record(
            "-",
            "default selection",
            default_ok,
            f'default render echoes "Basket only"={default_ok}',
        )
        for cfg, base_overrides in CONFIGS.items():
            vols = check_selections(cfg, scad, params, base_overrides, workdir)
            if cfg == "C":
                check_mass(cfg, vols)

    # every mesh against an earlier run's
    if args.reference:
        names = [f"{cfg}_both.stl" for cfg in CONFIGS] + ["default.stl"]
        names += [f"{cfg}_{sel.replace(' ', '_')}.stl" for cfg in CONFIGS for sel in SINGLE_PARTS]
        for name in names:
            mine, ref = workdir / name, args.reference / name
            if mine.exists() and ref.exists():
                compare_meshes(
                    name.split("_")[0] if name != "default.stl" else "-",
                    f"matches reference {name}",
                    mine,
                    ref,
                    args.tolerance,
                )
            else:
                record(
                    "-",
                    f"matches reference {name}",
                    False,
                    f"missing: mine={mine.exists()}, ref={ref.exists()}",
                )

    # stage 3
    if not args.skip_2021:
        for cfg in ("A", "C"):
            check_2021(cfg, scad, {**CONFIGS[cfg], "Part_to_print": BOTH}, workdir, "both parts")
        if has_selector:
            for sel in (
                "Basket only",
                "Detachable part only",
                "Fit test - basket seat",
                "Fit test - detachable part",
                "Fit test - skimmer rim",
            ):
                check_2021("C", scad, {**CONFIGS["C"], "Part_to_print": sel}, workdir, sel)

    failed = [r for r in results if not r[2]]
    print(f"\n{len(results) - len(failed)} of {len(results)} checks passed.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
