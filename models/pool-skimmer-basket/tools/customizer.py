"""Export and lint the pool skimmer basket's Customizer parameters against the house style.

OpenSCAD 2025.12's `--export-format param` writes the parsed Customizer as JSON: one entry per
visible parameter, with its tab ("group"), help text ("caption"), initial value, range and
dropdown options. Parameters under /* [Hidden] */ are left out. lint() compares that export
with the house style in docs/standards.md section 4 and with the .scad source itself.

verify.py runs lint() as its first stage. check_readme.py's README check uses export_params().

Usage on its own:
    python -I customizer.py [SCAD]
"""

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_SCAD = HERE.parent / "pool-skimmer-basket.scad"
NIGHTLY = os.environ.get("OPENSCAD_NIGHTLY", "C:/Program Files/OpenSCAD (Nightly)/openscad.com")

TAB_ORDER = [
    "Part",
    "Basket size",
    "Walls and rim",
    "Side holes",
    "Base holes",
    "Fit",
    "Fit test",
    "Clips (experimental)",
    "Quality",
]
COUNTS = {"Clip_pairs", "Circle_facets"}  # whole-number parameters, which keep an integer step
DROPDOWNS = {"Detachable_part": ["Base", "Rim"]}
CHECKBOXES = {"Coupon_label"}

SENTENCE = re.compile(r"^[A-Z][a-z0-9]*(_[a-z0-9]+)*$")
UPPER = re.compile(r"^[A-Z][A-Z0-9_]*$")
TOP_ASSIGN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=", re.M)


def export_params(scad, out=None):
    """Run the nightly's param export and return its list of parameters."""
    out = pathlib.Path(out or tempfile.mkstemp(suffix=".param.json")[1])
    p = subprocess.run(
        [NIGHTLY, "--export-format", "param", "-o", str(out), str(scad)],
        capture_output=True,
        text=True,
        check=False,
    )
    if p.returncode != 0:
        raise RuntimeError(f"param export failed: {p.stderr[-500:]}")
    return json.loads(out.read_text(encoding="utf-8"))["parameters"]


def source_names(scad_text):
    """Top-level assignment names before and after the /* [Hidden] */ marker."""
    head, sep, tail = scad_text.partition("/* [Hidden] */")
    if not sep:
        return [m.group(1) for m in TOP_ASSIGN.finditer(head)], []
    # stop at the first function or module: the Customizer reads nothing after it
    tail = re.split(r"^(?:function|module)\s", tail, maxsplit=1, flags=re.M)[0]
    return [m.group(1) for m in TOP_ASSIGN.finditer(head)], [
        m.group(1) for m in TOP_ASSIGN.finditer(tail)
    ]


def derived_names(scad_text):
    """Every top-level assignment after the Hidden marker, to the end of the file."""
    tail = scad_text.partition("/* [Hidden] */")[2]
    return [m.group(1) for m in TOP_ASSIGN.finditer(tail)]


def is_whole(x):
    return float(x) == int(float(x))


def lint(scad_text, params):
    """Return a list of (check, passed, detail) for each Customizer house-style rule."""
    out = []
    visible, _ = source_names(scad_text)
    hidden = derived_names(scad_text)
    names = [p["name"] for p in params]

    groups = []
    for p in params:
        if p["group"] not in groups:
            groups.append(p["group"])
    stray = [n for n, p in zip(names, params, strict=False) if p["group"] not in TAB_ORDER]
    out.append(
        (
            "tabs in order",
            groups == TAB_ORDER and not stray,
            f"tabs {groups}; parameters outside the named tabs: {stray or 'none'}",
        )
    )

    bad = [n for n in names if not SENTENCE.match(n)]
    out.append(
        (
            "Sentence_case names",
            not bad,
            f"{len(names)} visible; not Sentence_case: {bad or 'none'}",
        )
    )

    bad_hidden = [n for n in hidden if not UPPER.match(n)]
    upper_visible = [n for n in visible if UPPER.match(n) and not SENTENCE.match(n)]
    out.append(
        (
            "Hidden is UPPER_SNAKE",
            not bad_hidden and not upper_visible,
            f"{len(hidden)} hidden; not UPPER_SNAKE: {bad_hidden or 'none'}; "
            f"UPPER_SNAKE above Hidden: {upper_visible or 'none'}",
        )
    )

    no_help = [p["name"] for p in params if not p.get("caption", "").strip()]
    multi = [p["name"] for p in params if "\n" in p.get("caption", "")]
    out.append(
        (
            "help text",
            not no_help and not multi,
            f"missing: {no_help or 'none'}; more than one line: {multi or 'none'}",
        )
    )

    no_range, wrong_step = [], []
    for p in params:
        if p["type"] != "number" or "options" in p:
            continue
        if not all(k in p for k in ("min", "max", "step")):
            no_range.append(p["name"])
            continue
        whole_step = is_whole(p["step"])
        if (p["name"] in COUNTS) != whole_step:
            wrong_step.append(f"{p['name']} step {p['step']}")
        if not p["min"] <= p["initial"] <= p["max"]:
            wrong_step.append(f"{p['name']} default {p['initial']} outside {p['min']}..{p['max']}")
    out.append(
        (
            "ranges",
            not no_range and not wrong_step,
            f"no range: {no_range or 'none'}; wrong step or default: {wrong_step or 'none'}",
        )
    )

    problems = []
    by_name = {p["name"]: p for p in params}
    for name, values in DROPDOWNS.items():
        got = [o["value"] for o in by_name.get(name, {}).get("options", [])]
        if got != values:
            problems.append(f"{name} options {got} (want {values})")
    for name in CHECKBOXES:
        if by_name.get(name, {}).get("type") != "boolean":
            problems.append(f"{name} is not a checkbox")
    for p in params:  # a 0/1 number is an on/off flag that should be a checkbox
        if (
            p["type"] == "number"
            and p.get("min") == 0
            and p.get("max") == 1
            and is_whole(p.get("step", 0.5))
        ):
            problems.append(f"{p['name']} is a 0/1 number")
    out.append(
        (
            "dropdown and checkboxes",
            not problems,
            "; ".join(problems)
            or f"Detachable_part options {DROPDOWNS['Detachable_part']}; "
            f"{sorted(CHECKBOXES)} are checkboxes",
        )
    )

    missing = sorted(set(visible) - set(names))
    extra = sorted(set(names) - set(visible))
    out.append(
        (
            "export matches the source",
            not missing and not extra,
            f"{len(names)} exported, {len(visible)} above Hidden; missing: {missing or 'none'}; "
            f"extra: {extra or 'none'}",
        )
    )
    return out


def main():
    scad = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SCAD).resolve()
    results = lint(scad.read_text(encoding="utf-8"), export_params(scad))
    for check, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {check}: {detail}")
    sys.exit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == "__main__":
    main()
