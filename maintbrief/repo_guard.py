"""Repository hygiene checks for open-source maintainers."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED = {
    "README.md": "project overview and usage",
    "LICENSE": "an explicit license",
    "CONTRIBUTING.md": "how to contribute",
    "SECURITY.md": "how to report vulnerabilities",
}
SECTIONS = ("install", "use", "license")
RECOMMENDED = (".github/workflows", "tests")


def check_repository(root: str | Path) -> list[dict]:
    base = Path(root)
    checks = []
    for name, why in REQUIRED.items():
        path = base / name
        checks.append({"check": name, "ok": path.is_file(), "detail": why})
    readme = (base / "README.md").read_text(encoding="utf-8").lower() if (base / "README.md").is_file() else ""
    for section in SECTIONS:
        checks.append({"check": f"README:{section}", "ok": section in readme, "detail": f"README explains {section}"})
    for name in RECOMMENDED:
        checks.append({"check": name, "ok": (base / name).exists(), "detail": f"recommended: {name}"})
    return checks


def render(checks: list[dict]) -> str:
    lines = ["# Repository checkup", ""]
    for item in checks:
        lines.append(f"- [{'x' if item['ok'] else ' '}] {item['check']}: {item['detail']}")
    failed = sum(not item["ok"] for item in checks)
    lines += ["", f"{len(checks) - failed}/{len(checks)} checks passed."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="repo-guard", description="Check open-source repository hygiene.")
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    checks = check_repository(args.path)
    print(json.dumps(checks, indent=2) if args.json else render(checks), end="")
    return 0 if all(item["ok"] for item in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
