#!/usr/bin/env python3
"""Validate Conventional Commit messages and pull request titles."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PATTERN = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(\([a-z0-9._-]+\))?!?: .+"
)


def check(message: str) -> bool:
    subject = message.strip().splitlines()[0] if message.strip() else ""
    return bool(PATTERN.match(subject))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title")
    parser.add_argument("--range")
    parser.add_argument("--message-file")
    args = parser.parse_args()
    failures: list[str] = []

    if args.title is not None and not check(args.title):
        failures.append(f"PR title is not a Conventional Commit: {args.title}")

    if args.message_file:
        text = Path(args.message_file).read_text(encoding="utf-8")
        if not check(text):
            failures.append(f"Commit message is not a Conventional Commit: {text.splitlines()[0]}")

    if args.range:
        log = subprocess.check_output(
            ["git", "log", "--format=%s", args.range],
            text=True,
        )
        for subject in log.splitlines():
            # GitHub checks out a synthetic merge commit for pull requests.
            if not subject or subject.startswith("Merge "):
                continue
            if not check(subject):
                failures.append(f"Commit is not a Conventional Commit: {subject}")

    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
