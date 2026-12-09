"""Check the pool skimmer basket's README against the model.

  the sections appear in the repository's order
  the replacement part numbers appear, marked unverified
  the parameter table matches the Customizer export exactly; --write-table regenerates it
  every number outside the excluded sections appears in a verify.py log, and verify.py is named
  the changelog has an entry for every version from v1.1 to v1.5

The parameter table sits between <!-- parameters:start --> and <!-- parameters:end -->. It is
generated from OpenSCAD 2025.12's --export-format param output, so it cannot drift from the file.

Usage:
    python -I check_readme.py --verify-log LOG [LOG ...] [--readme PATH] [--scad PATH]
                              [--write-table]
"""

import argparse
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I leaves the script's folder off sys.path
import customizer  # noqa: E402

DEFAULT_README = HERE.parent / "README.md"
SECTIONS = [
    "What it makes",
    "Gallery",
    "Quick start",
    "Requirements",
    "Presets",
    "Parameters",
    "Printing",
    "Design notes",
    "How it is verified",
    "Troubleshooting",
    "Contributing",
    "License and attribution",
    "Changelog",
]
PART_NUMBERS = ["R38013A", "V38-135", "V38-136"]
VERSIONS = ["v1.1", "v1.2", "v1.3", "v1.4", "v1.5"]
# Sections whose numbers are not measurements: the parameter table (checked separately, by its
# own exact match against the Customizer export), commands, tool versions, licensing and the
# version history.
NO_NUMBER_CHECK = {
    "Quick start",
    "Requirements",
    "Parameters",
    "Contributing",
    "License and attribution",
    "Changelog",
}
START, END = "<!-- parameters:start -->", "<!-- parameters:end -->"


def fmt(v):
    if isinstance(v, bool):
        return "on" if v else "off"
    if isinstance(v, (int, float)):
        return f"{v:g}"
    return f'"{v}"'


def parameter_table(params):
    """Markdown for the Parameters section: one table per Customizer tab, in tab order."""
    out = []
    for tab in customizer.TAB_ORDER:
        rows = [p for p in params if p["group"] == tab]
        if not rows:
            continue
        out += [
            f"### {tab}",
            "",
            "| Parameter | Default | Range | What it does |",
            "|---|---|---|---|",
        ]
        for p in rows:
            if "options" in p:
                rng = " / ".join(f'"{o["value"]}"' for o in p["options"])
            elif p["type"] == "boolean":
                rng = "checkbox"
            elif "min" in p:
                rng = f"{p['min']:g} to {p['max']:g}, step {p['step']:g}"
            else:
                rng = "-"
            out.append(
                f"| `{p['name']}` | {fmt(p['initial'])} | {rng} | {p.get('caption', '').strip()} |"
            )
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def sections(text):
    """Map each ## heading to its body, in order."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]


def numbers_in(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)  # code blocks
    text = re.sub(r"`[^`]*`", " ", text)  # inline code
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)  # images
    text = re.sub(r"\]\([^)]*\)", "]", text)  # link targets
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", text)  # dates
    text = re.sub(r"\bv\d+(\.\d+)*\b", " ", text)  # versions
    text = re.sub(r"\b(2021\.01|2025\.12)\b", " ", text)  # OpenSCAD releases
    text = re.sub(r"^\s*\d+\.\s", " ", text, flags=re.M)  # numbered-list markers
    for pn in PART_NUMBERS:
        text = text.replace(pn, " ")
    return re.findall(r"(?<![\w.])\d+(?:[.,]\d+)*(?![\w])", text)


def log_numbers(log):
    found = set()
    for tok in re.findall(r"\d+(?:[.,]\d+)*", log):
        found.add(tok)
        found.add(tok.replace(",", ""))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readme", type=pathlib.Path, default=DEFAULT_README)
    ap.add_argument("--scad", type=pathlib.Path, default=customizer.DEFAULT_SCAD)
    ap.add_argument(
        "--verify-log",
        type=pathlib.Path,
        nargs="+",
        required=True,
        help="one or more saved verify.py outputs",
    )
    ap.add_argument("--write-table", action="store_true")
    args = ap.parse_args()

    text = args.readme.read_text(encoding="utf-8")
    table = parameter_table(customizer.export_params(args.scad.resolve()))
    if args.write_table:
        if START not in text or END not in text:
            sys.exit(f"{args.readme} has no {START} ... {END} block")
        head, rest = text.split(START, 1)
        text = head + START + "\n\n" + table + "\n" + END + rest.split(END, 1)[1]
        args.readme.write_text(text, encoding="utf-8")
        print("parameter table rewritten")

    results = []
    found = [name for name, _ in sections(text)]
    want_in_order = [s for s in found if s in SECTIONS]
    results.append(
        (
            "sections in order",
            want_in_order == SECTIONS,
            f"found {found}" if want_in_order != SECTIONS else f"{len(SECTIONS)} sections in order",
        )
    )

    missing = [pn for pn in PART_NUMBERS if pn not in text]
    marked = bool(re.search(r"unverified", text, re.I))
    results.append(
        (
            "part numbers marked unverified",
            not missing and marked,
            f"missing: {missing or 'none'}; 'unverified' present: {marked}",
        )
    )

    block = text.split(START, 1)[1].split(END, 1)[0].strip() if START in text else ""
    results.append(
        (
            "parameter table matches the export",
            block == table.strip(),
            "identical" if block == table.strip() else "differs; run with --write-table",
        )
    )

    log = log_numbers("\n".join(f.read_text(encoding="utf-8") for f in args.verify_log))
    unsourced = []
    for name, body in sections(text):
        if name in NO_NUMBER_CHECK:
            continue
        unsourced += [
            f"{n} ({name})"
            for n in numbers_in(body)
            if n not in log and n.replace(",", "") not in log
        ]
    names_verify = "verify.py" in text
    results.append(
        (
            "numbers come from verify.py",
            not unsourced and names_verify,
            f"verify.py named: {names_verify}; numbers not in the log: {unsourced or 'none'}",
        )
    )

    log_part = dict(sections(text)).get("Changelog", "")
    absent = [v for v in VERSIONS if not re.search(rf"^### {re.escape(v)}\b", log_part, re.M)]
    results.append(
        ("changelog covers v1.1 to v1.5", not absent, f"missing entries: {absent or 'none'}")
    )

    for check, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {check}: {detail}")
    sys.exit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == "__main__":
    main()
