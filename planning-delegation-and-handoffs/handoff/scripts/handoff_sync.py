#!/usr/bin/env python3
"""Preview or apply a safe one-way project handoff to a chosen directory."""

from __future__ import annotations

import argparse
import filecmp
import json
import os
import shutil
import stat
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

ENV_TEMPLATES = {".env.example", ".env.sample", ".env.template"}
SENSITIVE_NAMES = {
    ".envrc", ".netrc", ".npmrc", ".pypirc", "credentials.json", "secrets.json",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
}
SENSITIVE_SUFFIXES = {".key", ".pem", ".p12", ".pfx", ".jks", ".keystore"}
SENSITIVE_PATHS = {(".aws", "credentials"), (".docker", "config.json"), (".kube", "config")}


@dataclass(frozen=True)
class Entry:
    kind: str
    size: int = 0
    mtime_ns: int = 0
    target: str | None = None


def classify(path: Path) -> Entry:
    info = path.lstat()
    mode = info.st_mode
    if stat.S_ISLNK(mode):
        return Entry("symlink", mtime_ns=info.st_mtime_ns, target=os.readlink(path))
    if stat.S_ISDIR(mode):
        return Entry("directory", mtime_ns=info.st_mtime_ns)
    if stat.S_ISREG(mode):
        return Entry("file", size=info.st_size, mtime_ns=info.st_mtime_ns)
    return Entry("special", size=info.st_size, mtime_ns=info.st_mtime_ns)


def inventory(root: Path) -> dict[Path, Entry]:
    if not root.exists():
        return {}

    def raise_walk_error(error: OSError) -> None:
        raise error

    result: dict[Path, Entry] = {}
    for current, directories, files in os.walk(root, followlinks=False, onerror=raise_walk_error):
        current_path = Path(current)
        for name in list(directories):
            path = current_path / name
            relative = path.relative_to(root)
            entry = classify(path)
            result[relative] = entry
            if entry.kind != "directory":
                directories.remove(name)
        for name in files:
            path = current_path / name
            result[path.relative_to(root)] = classify(path)
    return result


def same_file(source: Path, destination: Path, left: Entry, right: Entry) -> bool:
    if left.kind != right.kind:
        return False
    if left.kind == "directory":
        return True
    if left.kind == "symlink":
        return left.target == right.target
    if left.kind == "file":
        return left.size == right.size and filecmp.cmp(source, destination, shallow=False)
    return False


def remove_path(path: Path) -> None:
    if path.is_symlink() or not path.is_dir():
        path.unlink()
    else:
        path.rmdir()


def atomic_copy(source: Path, destination: Path, entry: Entry) -> None:
    """Stage before replacement and reject incompatible types."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    if entry.kind not in {"directory", "symlink", "file"}:
        raise ValueError(f"unsupported special file: {source}")
    if entry.kind == "directory" and destination.is_dir() and not destination.is_symlink():
        shutil.copystat(source, destination, follow_symlinks=False)
        return
    tmp = tempfile.mkdtemp(prefix=f".{destination.name}.", dir=destination.parent)
    try:
        staged = Path(tmp) / "replacement"
        if entry.kind == "file":
            shutil.copy2(source, staged, follow_symlinks=False)
            if classify(staged).kind != "file" or not filecmp.cmp(source, staged, shallow=False):
                raise OSError("staged source changed or failed verification")
        elif entry.kind == "symlink":
            staged.symlink_to(entry.target, target_is_directory=source.is_dir())
        else:
            staged.mkdir()
            shutil.copystat(source, staged, follow_symlinks=False)
        if destination.exists() or destination.is_symlink():
            if classify(destination).kind != entry.kind:
                raise OSError(f"destination type conflict: {destination}")
        os.replace(staged, destination)
    finally:
        shutil.rmtree(tmp)


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def likely_sensitive(relative: Path) -> bool:
    parts = tuple(part.casefold() for part in relative.parts)
    name = parts[-1]
    return (
        name in SENSITIVE_NAMES
        or ((name == ".env" or name.startswith(".env.")) and name not in ENV_TEMPLATES)
        or relative.suffix.casefold() in SENSITIVE_SUFFIXES
        or parts[-2:] in SENSITIVE_PATHS
        or ".ssh" in parts
    )


def checked_default_destination(root: Path, project_name: str) -> Path:
    candidate = root / project_name
    destination = candidate.resolve()
    if candidate.is_symlink() or destination.parent != root or (candidate.exists() and not candidate.is_dir()):
        raise ValueError("default destination must be a direct directory under the destination root")
    return destination


def check_destination_parents(destination: Path, relative: Path) -> None:
    if any((destination / parent).is_symlink() for parent in relative.parents):
        raise OSError(f"refusing to follow a destination symlink ancestor: {relative}")


def build_plan(source: Path, destination: Path) -> dict:
    source_items = inventory(source)
    destination_items = inventory(destination)
    copies = []
    conflicts = []
    specials = []
    sensitive = []

    for relative, left in sorted(source_items.items(), key=lambda item: (len(item[0].parts), str(item[0]))):
        if left.kind == "special":
            specials.append(str(relative))
            continue
        if left.kind != "directory" and likely_sensitive(relative):
            sensitive.append(str(relative))
            continue
        right = destination_items.get(relative)
        if right and same_file(source / relative, destination / relative, left, right):
            continue
        reason = "missing" if right is None else ("type-conflict" if right.kind != left.kind else "changed")
        record = {"path": str(relative), "kind": left.kind, "reason": reason}
        copies.append(record)
        if right and (
            right.kind != left.kind
            or (right.kind == "file" and left.kind == "file" and right.mtime_ns > left.mtime_ns)
        ):
            conflicts.append(record)

    destination_only = sorted(str(path) for path in destination_items.keys() - source_items.keys())
    return {
        "source": str(source),
        "destination": str(destination),
        "destination_exists": destination.exists(),
        "copy": copies,
        "destination_only": destination_only,
        "conflicts": conflicts,
        "special_files": specials,
        "sensitive_files": sensitive,
    }


def apply_plan(source: Path, destination: Path, plan: dict, delete: bool) -> None:
    source_items = inventory(source)
    if any(entry.kind != "directory" and likely_sensitive(relative) for relative, entry in source_items.items()):
        raise OSError("refusing to apply while potential credential files are present")
    if destination.is_symlink():
        raise OSError("refusing to apply through a symlink destination")
    destination.mkdir(parents=True, exist_ok=True)
    for item in plan["copy"]:
        relative = Path(item["path"])
        check_destination_parents(destination, relative)
        atomic_copy(source / relative, destination / relative, source_items[relative])
    if delete:
        for raw in sorted(plan["destination_only"], key=lambda value: (len(Path(value).parts), value), reverse=True):
            check_destination_parents(destination, Path(raw))
            path = destination / raw
            if path.exists() or path.is_symlink():
                remove_path(path)
    for relative, entry in sorted(source_items.items(), key=lambda item: len(item[0].parts), reverse=True):
        if entry.kind == "directory":
            check_destination_parents(destination, relative)
            target = destination / relative
            if target.is_dir() and not target.is_symlink():
                shutil.copystat(source / relative, target, follow_symlinks=False)


def print_human(plan: dict, applied: bool, delete: bool) -> None:
    label = "APPLIED" if applied else "PREVIEW"
    print(f"{label}: {plan['source']} -> {plan['destination']}")
    print(
        f"copy={len(plan['copy'])} destination-only={len(plan['destination_only'])} "
        f"conflicts={len(plan['conflicts'])} special={len(plan['special_files'])} "
        f"sensitive={len(plan['sensitive_files'])}"
    )
    for group in ("copy", "conflicts"):
        for item in plan[group][:100]:
            print(f"{group}: {item['path']} ({item['reason']})")
    for path in plan["destination_only"][:100]:
        action = "delete" if delete else "preserve"
        print(f"destination-only: {path} ({action})")
    for path in plan["special_files"][:100]:
        print(f"special: {path} (unsupported)")
    for path in plan["sensitive_files"]:
        print(f"sensitive: {path!r} (potential credential file)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path.cwd())
    destinations = parser.add_mutually_exclusive_group(required=True)
    destinations.add_argument("--destination-root", type=Path, help="Parent for a matching project directory.")
    destinations.add_argument("--destination", type=Path, help="Explicit matching destination folder.")
    parser.add_argument("--apply", action="store_true", help="Apply the previewed changes.")
    parser.add_argument("--delete", action="store_true", help="Delete destination-only entries (exact mirror).")
    parser.add_argument("--force-overwrite-newer", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    source = args.source.expanduser().resolve()
    if source == Path(source.anchor):
        parser.error("refusing to copy a filesystem root")
    try:
        root = None
        target = (args.destination or args.destination_root).expanduser()
        if target.is_symlink() or (target.exists() and not target.is_dir()):
            parser.error("destination must be a directory and cannot be a symlink")
        if args.destination:
            destination = target.resolve()
        else:
            root = target.resolve()
            destination = checked_default_destination(root, source.name)
    except (OSError, RuntimeError, ValueError) as error:
        parser.error(str(error))

    if not source.is_dir():
        parser.error(f"source is not a directory: {source}")
    if root is not None and is_within(source, root):
        parser.error("source is already inside the destination root")
    if source == destination or is_within(destination, source) or is_within(source, destination):
        parser.error("source and destination must not overlap in either direction")
    if args.delete and not args.apply:
        parser.error("--delete requires --apply")

    plan = build_plan(source, destination)
    if not args.json:
        print_human(plan, applied=False, delete=args.delete)

    if plan["special_files"]:
        print("Refusing to continue because the source contains unsupported special files.", file=sys.stderr)
        if args.json:
            print(json.dumps({**plan, "applied": False}, indent=2))
        return 3
    if plan["sensitive_files"]:
        print("Refusing to continue because the source contains potential credential files.", file=sys.stderr)
        if args.json:
            print(json.dumps({**plan, "applied": False}, indent=2))
        return 5
    if args.apply and any(item["reason"] == "type-conflict" for item in plan["conflicts"]):
        print("Resolve incompatible file types separately and preview again.", file=sys.stderr)
        if args.json:
            print(json.dumps({**plan, "applied": False}, indent=2))
        return 4
    if args.apply and plan["conflicts"] and not args.force_overwrite_newer:
        print("Refusing to overwrite newer destination files without --force-overwrite-newer.", file=sys.stderr)
        if args.json:
            print(json.dumps({**plan, "applied": False}, indent=2))
        return 4
    if args.apply:
        if not args.destination:
            try:
                checked_default_destination(root, source.name)
            except (OSError, RuntimeError, ValueError) as error:
                parser.error(str(error))
        apply_plan(source, destination, plan, args.delete)
        if not args.json:
            print_human(plan, applied=True, delete=args.delete)
    if args.json:
        print(json.dumps({**plan, "applied": args.apply}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
