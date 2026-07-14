"""Run the statistical reproduction and rebuild all figures."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def run(script: Path, *args: str) -> None:
    subprocess.run([sys.executable, str(script), *args], cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Use one cross-fitted split instead of the full 100-split analysis.",
    )
    args = parser.parse_args()
    splits = "1" if args.quick else "100"

    run(ROOT / "code" / "analysis" / "reproduce_results.py", "--splits", splits)
    run(ROOT / "code" / "figures" / "figure_1.py")
    run(ROOT / "code" / "figures" / "figure_2.py")
    run(ROOT / "code" / "figures" / "supplementary_figures.py")

    print("Reproduction complete.")


if __name__ == "__main__":
    main()
