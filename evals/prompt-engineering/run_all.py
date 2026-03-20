#!/usr/bin/env python3
"""Run runner -> scoring -> report in sequence."""
import subprocess
import sys
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent


def main():
    # Keep this order stable: each stage consumes artifacts from the previous one.
    for script in ["runner.py", "scoring.py", "report.py"]:
        p = EVALS_DIR / script
        code = subprocess.run([sys.executable, str(p)], cwd=EVALS_DIR)
        if code.returncode != 0:
            sys.exit(code.returncode)


if __name__ == "__main__":
    main()
