"""Pin the exact wheels intended for both local distribution and PyPI."""

import argparse
import runpy
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/tenon/scripts"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheelhouse", type=Path, help="directory with both wheels and SHA256SUMS")
    args = parser.parse_args()
    bootstrap = runpy.run_path(str(SCRIPT / "bootstrap.py"))
    checks = bootstrap["manifest"](args.wheelhouse / "SHA256SUMS")
    lines = []
    for name in bootstrap["WHEELS"].values():
        if name not in checks:
            parser.error(f"Missing SHA-256 for {name}")
        bootstrap["check_wheel"](args.wheelhouse, name, checks[name])
        lines.append(f"{checks[name]}  {name}\n")
    (SCRIPT / "SHA256SUMS").write_text("".join(lines), encoding="ascii")


if __name__ == "__main__":
    main()
