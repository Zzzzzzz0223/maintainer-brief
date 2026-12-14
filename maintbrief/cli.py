"""Command line interface for maintbrief."""

from __future__ import annotations

import argparse
import json
import os
import sys

from .core import GitHubClient, GitHubError, collect, render


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="maintbrief", description="Generate a short maintainer report from GitHub.")
    parser.add_argument("--repo", required=True, help="Repository in owner/name form")
    parser.add_argument("--days", type=int, default=30, help="Age threshold in days (default: 30)")
    parser.add_argument("--token", default=None, help="GitHub token; defaults to GITHUB_TOKEN")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    parser.add_argument("--output", default=None, help="Write the report to a file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if "/" not in args.repo:
        print("error: --repo must look like owner/name", file=sys.stderr)
        return 2
    try:
        data = collect(GitHubClient(args.token), args.repo, args.days)
    except GitHubError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    text = json.dumps(data, indent=2) if args.json else render(data)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        print(text, end="" if text.endswith("\n") else "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
