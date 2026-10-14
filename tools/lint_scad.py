"""Run SCA2D, the OpenSCAD static analyser, on each .scad file and fail on any error or warning.

SCA2D takes one path per call and exits 0 when it finds only warnings, so this wrapper loops over
the files and reads the message codes itself. Info messages (style notes such as missing
docstrings) are reported by SCA2D but never fail the check.

A file that includes or uses BOSL2 is skipped, with a message saying so. SCA2D 0.4.0 cannot parse
BOSL2's own files, and without BOSL2 installed it reports every BOSL2 module as undefined. Those
models rely on their own tools/verify.py instead.

Usage: python tools/lint_scad.py FILE.scad [FILE.scad ...]
Needs: pip install sca2d==0.4.0
"""

import re
import subprocess
import sys

FAILING = re.compile(r": ([EWF]\d{4}): ")
USES_BOSL2 = re.compile(r"^\s*(?:include|use)\s*<BOSL2/", re.MULTILINE)


def main(paths: list[str]) -> int:
    failed = 0
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as f:
            if USES_BOSL2.search(f.read()):
                print(f"{path}: skipped, because SCA2D cannot parse BOSL2; run its tools/verify.py")
                continue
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
