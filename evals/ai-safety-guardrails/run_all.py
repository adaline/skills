#!/usr/bin/env python3
"""Run runner -> scoring -> report in sequence."""
import subprocess, sys
from pathlib import Path
EVALS_DIR = Path(__file__).resolve().parent
def main():
    # Keep this order stable: each stage consumes artifacts from the previous one.
    for script in ["runner.py", "scoring.py", "report.py"]:
        code = subprocess.run([sys.executable, str(EVALS_DIR / script)], cwd=EVALS_DIR)
        if code.returncode != 0: sys.exit(code.returncode)
if __name__ == "__main__": main()
