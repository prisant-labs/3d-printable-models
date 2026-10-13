"""Run SCA2D, the OpenSCAD static analyser, on each .scad file and fail on any error or warning.

SCA2D takes one path per call and exits 0 when it finds only warnings, so this wrapper loops over
the files and reads the message codes itself. Info messages (style notes such as missing
docstrings) are reported by SCA2D but never fail the check.

Usage: python tools/lint_scad.py FILE.scad [FILE.scad ...]
Needs: pip install sca2d==0.4.0
"""

import re
import subprocess
import sys

FAILING = re.compile(r": ([EWF]\d{4}): ")


def main(paths: list[str]) -> int:
    failed = 0
    for path in paths:
        result = subprocess.run(
            [sys.executable, "-m", "sca2d", path], capture_output=True, text=True, check=False
        )
        output = result.stdout + result.stderr
        problems = [line for line in output.splitlines() if FAILING.search(line)]
        if result.returncode != 0 or problems:
            failed += 1
            print("\n".join(problems) if problems else output.strip())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
