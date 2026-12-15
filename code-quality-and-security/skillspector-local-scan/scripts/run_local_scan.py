#!/usr/bin/env python3
"""Run SkillSpector static analysis against a local directory."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

SCANNER_VERSION = "2.13.6"
MANAGED_SCANNER = (Path.home() / ".codex/skill-security" / f"skillspector-{SCANNER_VERSION}" / "bin/skillspector")

def fail(message: str) -> int:
    print(f"Error: {message}", file=sys.stderr)
    return 2


def find_symlink(root: Path) -> Path | None:
    for path in root.rglob("*"):
        if path.is_symlink():
            return path
    return None


def skillspector_command() -> list[str] | None:
    checkout = os.environ.get("SKILLSPECTOR_CHECKOUT")
    if checkout:
        venv_cli = Path(checkout).expanduser() / ".venv" / "bin" / "skillspector"
        if venv_cli.is_file():
            return [str(venv_cli)]
    if MANAGED_SCANNER.is_file():
        return [str(MANAGED_SCANNER)]
    cli = shutil.which("skillspector")
    if cli:
        return [cli]
    return None


def main() -> int:
    if len(sys.argv) != 2:
        return fail("usage: run_local_scan.py /absolute/path/to/local-skill-directory")

    raw_target = Path(sys.argv[1]).expanduser()
    if not raw_target.is_absolute():
        return fail("target must be an absolute local path")
    if raw_target.is_symlink():
        return fail("refusing a symlink target")
    if not raw_target.is_dir():
        return fail("target must be an existing local directory")

    symlink = find_symlink(raw_target)
    if symlink:
        return fail(f"refusing to scan a directory containing a symlink: {symlink}")

    command = skillspector_command()
    if not command:
        return fail(
            "SkillSpector is not installed. Set SKILLSPECTOR_CHECKOUT to its checkout "
            "with a .venv, or install a skillspector executable on PATH."
        )

    try:
        version = subprocess.run([*command, "--version"], capture_output=True, text=True, check=False, timeout=15)
        if version.returncode != 0 or not version.stdout.strip():
            return fail("SkillSpector executable was found but its version check failed")
        completed = subprocess.run(
            [*command, "scan", str(raw_target.resolve()), "--no-llm"],
            check=False, capture_output=True, text=True, timeout=180,
        )
        if completed.stdout:
            print(completed.stdout, end="")
        if completed.stderr:
            print(completed.stderr, end="", file=sys.stderr)
        if not completed.stdout.strip() and completed.returncode == 0:
            return fail("SkillSpector returned no report; outcome unverified")
        return completed.returncode
    except subprocess.TimeoutExpired:
        return fail("SkillSpector timed out; scan incomplete")
    except OSError as exc:
        return fail(f"SkillSpector could not run: {exc}")



if __name__ == "__main__":
    raise SystemExit(main())
