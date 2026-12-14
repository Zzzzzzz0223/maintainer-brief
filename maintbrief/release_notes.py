"""Generate release notes from conventional commits."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

PATTERN = re.compile(r"^(?P<type>feat|fix|docs|refactor|test|chore|perf|build|ci)(?:\([^)]+\))?!?:\s+(?P<text>.+)$")
TITLES = {
    "feat": "Added",
    "fix": "Fixed",
    "perf": "Performance",
    "docs": "Documentation",
    "refactor": "Refactored",
    "test": "Tests",
    "build": "Build",
    "ci": "CI",
    "chore": "Chores",
}


def group_commits(messages: list[str]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {}
    for raw in messages:
        line = raw.strip()
        match = PATTERN.match(line)
        if match:
            groups.setdefault(TITLES[match.group("type")], []).append(match.group("text").strip())
    return groups


def render(groups: dict[str, list[str]], version: str = "Unreleased") -> str:
    lines = [f"## {version}", ""]
    for title in ("Added", "Fixed", "Performance", "Documentation", "Refactored", "Tests", "Build", "CI", "Chores"):
        if title in groups:
            lines += [f"### {title}", *[f"- {item}" for item in groups[title]], ""]
    if len(lines) == 2:
        lines.append("- No conventional commits found.")
    return "\n".join(lines).rstrip() + "\n"


def git_messages(from_ref: str | None = None, to_ref: str = "HEAD") -> list[str]:
    rev = f"{from_ref}..{to_ref}" if from_ref else to_ref
    out = subprocess.run(["git", "log", "--format=%s", rev], check=True, text=True, capture_output=True)
    return out.stdout.splitlines()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="release-notes", description="Turn conventional commits into Markdown release notes.")
    parser.add_argument("--from", dest="from_ref", default=None, help="Start ref (exclusive), e.g. v0.1.0")
    parser.add_argument("--to", dest="to_ref", default="HEAD")
    parser.add_argument("--version", default="Unreleased")
    parser.add_argument("--output", default=None)
    args = parser.parse_args(argv)
    try:
        text = render(group_commits(git_messages(args.from_ref, args.to_ref)), args.version)
    except subprocess.CalledProcessError as exc:
        print(f"error: git log failed: {exc}", file=sys.stderr)
        return 1
    if args.output:
        open(args.output, "w", encoding="utf-8").write(text)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
