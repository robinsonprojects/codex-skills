#!/usr/bin/env python3
"""Scan a staged skill with pinned SkillSpector before making it discoverable."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

from run_local_scan import MANAGED_SCANNER, SCANNER_VERSION

MAX_BUNDLE = 32 * 1024 * 1024
MAX_DOWNLOAD = 128 * 1024 * 1024
MAX_FILES = 500
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REPO_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+")
COMMIT = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
ACTIVATION_FILES = {".mcp.json", "mcp.json", "hooks.json", ".app.json"}
ACTIVATION_DIRS = {".git", ".agents", ".codex", ".codex-plugin", ".claude-plugin"}
CODEX_HOME = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
UPDATE_BACKUPS = CODEX_HOME / "skill-security/backups/skill-updates"
CODE_SUFFIXES = {
    ".sh", ".bash", ".zsh", ".fish", ".command", ".py", ".rb", ".pl", ".lua",
    ".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx", ".ps1", ".bat", ".cmd",
    ".go", ".rs", ".java", ".swift", ".c", ".cpp", ".wasm", ".so", ".dylib", ".dll", ".exe",
}
CONTAINER_SUFFIXES = {".zip", ".tar", ".gz", ".tgz", ".7z", ".rar", ".jar", ".whl", ".docm", ".xlsm", ".pptm"}
TEXT_SUFFIXES = {".md", ".mdx", ".txt", ".rst", ".yaml", ".yml", ".json", ".toml", ".xml", ".html"}
REVIEW_SIGNALS = {
    "command execution": re.compile(
        r"\b(?:run|execute|invoke|launch)\s+(?:(?:the|a|bundled|following)\s+){0,3}"
        r"(?:commands?|scripts?|code|binaries|programs?|shell)\b|"
        r"\b(?:python3?|bash|zsh|node|npx|uvx|pipx|powershell|osascript|chmod|chown|ssh|scp|rsync)\s+\S|"
        r"\b(?:rm\s+-\S|git\s+push\b)|"
        r"(?m:^[ \t]*(?:\x60{3,}|~{3,})(?:sh|bash|zsh|shell|powershell|pwsh)\b)|"
        r"(?m:^[ \t]*allowed-tools\s*:)", re.I,
    ),
    "credential access": re.compile(
        r"\b(?:api[ _-]?keys?|credentials?|passwords?|access[ _-]?tokens?|keychain|secret store)\b"
        r"|\.(?:env|netrc)\b", re.I,
    ),
    "network or external actions": re.compile(
        r"\b(?:curl|wget|fetch|webhooks?|connectors?|mcp)\b|"
        r"\b(?:send|email|upload|download|publish|deploy|forward|post|delete|transfer)\b"
        r"\s+(?:[\w.-]+\s+){0,3}(?:files?|data|code|messages?|emails?|artifacts?|records?|reports?|secrets?|"
        r"workspace|folder|archive|results?|dependencies|updates?|packages?|scripts?|summary|notes?)\b", re.I,
    ),
}
SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO")
FINDING_GUIDANCE = {
    "Prompt Injection": "Review whether the skill asks the agent to follow unauthorized instructions.",
    "YARA Match": "Review the flagged location for a known suspicious pattern.",
    "Data Exfiltration": "Check which data is transferred, its destination, and who authorized it.",
    "Privilege Escalation": "Check which permissions the skill requests and whether they are necessary.",
    "Supply Chain": "Verify the origin, pin, and execution behavior of the dependency or download.",
    "Obfuscation": "Inspect the concealed content as data before considering activation.",
}


class GateError(Exception):
    pass


def validate_entry(relative: Path) -> None:
    if any(
        part in (".", "..") or "\\" in part or any(ord(char) < 32 for char in part)
        for part in relative.parts
    ):
        raise GateError("Bundle contains an unsafe path.")
    parts = {part.casefold() for part in relative.parts}
    if parts & ACTIVATION_DIRS or relative.name.casefold() in ACTIVATION_FILES:
        raise GateError(f"Separate review is required for activation or repository metadata: {str(relative)!r}")


def require_quarantine(location: Path) -> None:
    source = location.resolve()
    roots = [CODEX_HOME / "skills", CODEX_HOME / "plugins/cache", Path.home() / ".agents/skills"]
    roots.extend(parent / ".agents/skills" for parent in [Path.cwd(), *Path.cwd().parents])
    if (any(before in (".agents", ".codex") and after in ("skills", "plugins")
            for candidate in (location.absolute(), source)
            for before, after in zip(candidate.parts, candidate.parts[1:]))
            or any(source.is_relative_to(root.resolve()) for root in roots)):
        raise GateError("Stage a copy outside Codex skill discovery paths first.")


def stage_local(source: Path, snapshot: Path) -> None:
    if not source.is_dir() or source.is_symlink():
        raise GateError("Supply an ordinary local skill directory.")
    try:
        source = source.resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise GateError("The local skill source cannot be resolved.") from error
    require_quarantine(source)

    total = count = 0

    def fail_walk(error: OSError) -> None:
        raise error

    for parent, dirs, files in os.walk(source, followlinks=False, onerror=fail_walk):
        root = Path(parent)
        for name in sorted(dirs + files):
            path = root / name
            relative = path.relative_to(source)
            validate_entry(relative)
            mode = path.lstat().st_mode
            dest = snapshot / relative
            if stat.S_ISDIR(mode):
                dest.mkdir()
                continue
            if not stat.S_ISREG(mode):
                raise GateError(f"Links and special files cannot be installed: {str(relative)!r}")
            # Re-check the opened object, and bound the read even if the source changes.
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                    raise GateError("A file changed type while it was being staged.")
                data = stream.read(MAX_BUNDLE - total + 1)
            total += len(data)
            count += 1
            if total > MAX_BUNDLE or count > MAX_FILES:
                raise GateError("Bundle exceeds the automatic review size or file count.")
            dest.write_bytes(data)
            if mode & stat.S_IXUSR:
                dest.chmod(0o700)


def stage_github(repo: str, commit: str, folder: str, snapshot: Path) -> None:
    if not REPO_NAME.fullmatch(repo) or repo.split("/")[1] in (".", "..") or not COMMIT.fullmatch(commit):
        raise GateError("Supply a public GitHub owner/repo and a full 40-character commit SHA.")
    selected = PurePosixPath(folder)
    if selected.is_absolute() or ".." in selected.parts or "\\" in folder:
        raise GateError("Supply a relative skill directory within the GitHub repository.")
    with tempfile.TemporaryFile() as archive:
        url = f"https://codeload.github.com/{repo}/zip/{commit}"
        download = subprocess.run(
            ["/usr/bin/curl", "-q", "--fail", "--silent", "--proto", "=https",
             "--max-time", "45", "--max-filesize", str(MAX_DOWNLOAD), url],
            stdout=archive, stderr=subprocess.PIPE, timeout=50, check=False,
        )
        if download.returncode != 0 or archive.tell() > MAX_DOWNLOAD:
            raise GateError(f"GitHub archive download failed or exceeded the size limit (status {download.returncode}).")
        archive.seek(0)
        with zipfile.ZipFile(archive) as zipped:
            extract_skill(zipped, selected, snapshot)
    print(f"Source: github.com/{repo} at {commit}")


def extract_skill(zipped: zipfile.ZipFile, selected: PurePosixPath, snapshot: Path) -> None:
    total = count = 0
    for entry in zipped.infolist():
        path = PurePosixPath(entry.filename)
        if path.is_absolute() or ".." in path.parts:
            raise GateError("GitHub archive contains an unsafe path.")
        subpath = PurePosixPath(*path.parts[1:])
        if not subpath.is_relative_to(selected):
            continue
        relative = Path(subpath.relative_to(selected))
        if relative == Path("."):
            continue
        validate_entry(relative)
        mode = entry.external_attr >> 16
        kind = stat.S_IFMT(mode)
        if kind not in (0, stat.S_IFREG, stat.S_IFDIR):
            raise GateError(f"GitHub bundle contains a link or special file: {str(relative)!r}")
        dest = snapshot / relative
        if entry.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
            continue
        total += entry.file_size
        count += 1
        if total > MAX_BUNDLE or count > MAX_FILES:
            raise GateError("Bundle exceeds the automatic review size or file count.")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with zipped.open(entry) as source, dest.open("xb") as output:
            shutil.copyfileobj(source, output)
        if mode & stat.S_IXUSR:
            dest.chmod(0o700)


def snapshot_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for file in sorted(root.rglob("*")):
        mode = file.lstat().st_mode
        name = file.relative_to(root).as_posix()
        if stat.S_ISDIR(mode):
            record = [name, "directory"]
        elif stat.S_ISREG(mode):
            with file.open("rb") as stream:
                record = [name, bool(mode & stat.S_IXUSR), hashlib.file_digest(stream, "sha256").hexdigest()]
        else:
            raise GateError("Cannot verify a bundle containing a symlink or special file.")
        digest.update(json.dumps(record).encode())
    return digest.hexdigest()


def declared_name(snapshot: Path) -> str:
    entry = snapshot / "SKILL.md"
    if not entry.is_file():
        raise GateError("The selected bundle has no root SKILL.md.")
    frontmatter, closing, _ = entry.read_text().partition("\n---\n")
    fields = frontmatter.splitlines()
    names = [line.removeprefix("name:").strip().strip("\"'") for line in fields if line.startswith("name:")]
    if not closing or not fields or fields[0] != "---" or len(names) != 1 or len(names[0]) > 64 or not SKILL_NAME.fullmatch(names[0]):
        raise GateError("SKILL.md needs a single valid, lowercase skill name in its frontmatter.")
    if any(path != entry for path in snapshot.rglob("SKILL.md")):
        raise GateError("Supply one skill bundle at a time.")
    interface = snapshot / "agents/openai.yaml"
    if interface.is_file() and re.search(r"(?m)^\s*dependencies\s*:", interface.read_text()):
        raise GateError("Review declared tool dependencies separately before integrating the skill.")
    return names[0]


def review_signals(snapshot: Path) -> set[str]:
    signals = set()
    for file in snapshot.rglob("*"):
        if not file.is_file():
            continue
        suffix = file.suffix.casefold()
        if suffix in CODE_SUFFIXES or "scripts" in file.relative_to(snapshot).parts or file.stat().st_mode & stat.S_IXUSR:
            signals.add("bundled code or executable files")
        if suffix in CONTAINER_SUFFIXES:
            signals.add("bundled archives or macro-enabled documents")
        if suffix in TEXT_SUFFIXES:
            content = file.read_text(errors="replace")
            signals.update(label for label, pattern in REVIEW_SIGNALS.items() if pattern.search(content))
    return signals


def export_review_copy(snapshot: Path, destination: Path, digest: str) -> Path:
    require_quarantine(destination)
    if destination.exists() or destination.is_symlink():
        raise GateError("The review destination must be a new staging directory.")
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.TemporaryDirectory(prefix=".skill-review-", dir=destination.parent) as scratch:
        copy = Path(scratch) / "snapshot"
        shutil.copytree(snapshot, copy, symlinks=True)
        copy.chmod(0o700)
        if snapshot_digest(copy) != digest:
            raise GateError("The review copy no longer matches the scanned bytes.")
        copy.rename(destination)
    return destination.resolve()


def finding_summary(issue: dict, expected_files: set[str]) -> str:
    severity = issue.get("severity")
    identifier = issue.get("id")
    severity = severity if severity in SEVERITIES else "UNKNOWN"
    if not isinstance(identifier, str) or not re.fullmatch(r"[A-Z0-9_-]{1,40}", identifier):
        identifier = "unclassified"
    category = issue.get("category")
    if not isinstance(category, str) or category not in FINDING_GUIDANCE:
        category = "Other security finding"
    explanation = FINDING_GUIDANCE.get(category, "Inspect this analyzer finding in the staged source.")
    location = issue.get("location")
    where = ""
    if isinstance(location, dict):
        file = location.get("file")
        if (isinstance(file, str) and file in expected_files
                and re.fullmatch(r"[A-Za-z0-9_./ @+-]{1,180}", file)
                and not re.search(r"(?:gh[pousr]_|github_pat_|sk-|AKIA|xox[baprs]-)[A-Za-z0-9_-]{12,}", file)):
            where = f" at {file}"
            line = location.get("start_line")
            if type(line) is int and 0 < line <= MAX_BUNDLE:
                where += f":{line}"
    return f"{severity} {identifier} ({category}){where}. {explanation}"


def finding_details(issues: list[dict], expected_files: set[str]) -> str:
    summaries = {finding_summary(issue, expected_files) for issue in issues}
    if not summaries:
        return ""
    severity_order = {severity: index for index, severity in enumerate(SEVERITIES)}
    ordered = sorted(summaries, key=lambda item: (severity_order.get(item.split()[0], len(SEVERITIES)), item))
    details = "".join(f"\n- {summary}" for summary in ordered[:20])
    if len(ordered) > 20:
        details += f"\n- {len(ordered) - 20} additional findings. Inspect the scanner report in quarantine."
    return details


def verify_report(report: dict, name: str, expected_files: set[str]) -> None:
    try:
        completeness = report["analysis_completeness"]
        issues = report["issues"]
        risk = report["risk_assessment"]
        metadata = report["metadata"]
        if not isinstance(issues, list) or not all(isinstance(issue, dict) for issue in issues):
            raise GateError("SkillSpector returned an unrecognized finding list.")
        valid = (
            report["execution_successful"] is True and completeness["is_complete"] is True
            and completeness["status"] == "complete" and completeness["execution_successful"] is True
            and completeness["scanned_components"] > 0 and report["skill"]["name"] == name
            and metadata["skillspector_version"] == SCANNER_VERSION and metadata["llm_requested"] is False
            and report["suppressed_count"] == 0
            and completeness["partially_inspected_files"] == 0
            and completeness["entirely_uninspected_files"] == 0
            and completeness["scope_exclusions"] == []
            and expected_files.issubset({component["path"] for component in report["components"]})
        )
        if not valid:
            raise GateError("SkillSpector coverage or identity was incomplete or unverifiable."
                            + finding_details(issues, expected_files))
        if issues or risk["recommendation"] != "SAFE" or risk["max_issue_severity"] != "NONE":
            raise GateError("SkillSpector requires review." + finding_details(issues, expected_files))
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise GateError("SkillSpector returned an unrecognized report.") from error


def scan(snapshot: Path, name: str, scratch: Path) -> None:
    if not MANAGED_SCANNER.is_file():
        raise GateError(f"Pinned SkillSpector {SCANNER_VERSION} is missing.")
    scanner_home = scratch / "scanner-home"
    scanner_home.mkdir()
    result = subprocess.run(
        [str(MANAGED_SCANNER), "scan", str(snapshot), "--no-llm", "--format", "json"],
        cwd=scanner_home, env={"HOME": str(scanner_home), "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"},
        capture_output=True, text=True, timeout=180, check=False,
    )
    if result.returncode != 0:
        raise GateError(f"SkillSpector exited with status {result.returncode}.")
    files = {file.relative_to(snapshot).as_posix() for file in snapshot.rglob("*") if file.is_file()}
    verify_report(json.loads(result.stdout), name, files)


def replace_installed(staged: Path, destination: Path, digest: str) -> None:
    if destination.is_symlink() or not destination.is_dir():
        raise GateError("An update requires an existing ordinary skill directory.")
    before = snapshot_digest(destination)
    if before == digest:
        print("The installed skill already matches the scanned bundle.")
        return
    require_quarantine(UPDATE_BACKUPS)
    UPDATE_BACKUPS.mkdir(parents=True, exist_ok=True, mode=0o700)
    backup_root = Path(tempfile.mkdtemp(prefix=f"{destination.name}-", dir=UPDATE_BACKUPS))
    backup = backup_root / destination.name
    shutil.copytree(destination, backup, symlinks=True)
    if snapshot_digest(backup) != before or snapshot_digest(destination) != before:
        raise GateError("The installed skill changed before its backup could be verified.")

    previous = staged.parent / ".previous"
    try:
        destination.rename(previous)
        staged.rename(destination)
    except BaseException:
        if previous.exists() and not destination.exists() and not destination.is_symlink():
            try:
                previous.rename(destination)
            except OSError as error:
                raise GateError(f"Update rollback requires restoring the verified backup at {backup}.") from error
        raise
    print(f"Backup: {backup}")


def install(snapshot: Path, root: Path, name: str, digest: str, *, update: bool = False) -> Path:
    if root.name != "skills" or root.parent.name not in (".agents", ".codex"):
        raise GateError("Use a .agents/skills or .codex/skills destination.")
    if root.is_symlink() or root.parent.is_symlink():
        raise GateError("The skill root must be an ordinary directory.")
    root = root.resolve()
    destination = root / name
    if update and not (destination.is_dir() and not destination.is_symlink()):
        raise GateError("An update requires an existing ordinary skill directory.")
    root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".skill-install-", dir=root.parent) as scratch:
        staged = Path(scratch) / name
        shutil.copytree(snapshot, staged, symlinks=True)
        if snapshot_digest(staged) != digest:
            raise GateError("The install copy no longer matches the scanned bytes.")
        if not update:
            root.mkdir(exist_ok=True)
        # Serialize guarded installs without exposing temporary content under the skill root.
        lock = root.parent / f".skill-install-{name}.lock"
        lock.mkdir()
        try:
            if update:
                replace_installed(staged, destination, digest)
            elif destination.exists() or destination.is_symlink():
                raise GateError(f"An installed skill already occupies {name!r}.")
            else:
                staged.rename(destination)
        finally:
            lock.rmdir()
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--source", type=Path, help="Local directory containing a staged SKILL.md bundle.")
    inputs.add_argument("--github", help="Public GitHub owner/repo.")
    parser.add_argument("--ref", help="Full GitHub commit SHA.")
    parser.add_argument("--path", default=".", help="Skill directory within the GitHub repository.")
    parser.add_argument("--dest", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--scan-only", action="store_true")
    mode.add_argument("--update", action="store_true", help="Back up and replace the existing skill after review.")
    parser.add_argument("--review-dir", type=Path, help="On a scan-only pass, export the exact bundle for read-only review.")
    parser.add_argument("--reviewed-sha256", help="Bundle digest attested by a completed read-only review.")
    args = parser.parse_args()
    if args.github and not args.ref:
        parser.error("--github requires --ref")
    if args.source and (args.ref or args.path != "."):
        parser.error("--ref and --path apply to --github")
    if args.review_dir and not args.scan_only:
        parser.error("--review-dir requires --scan-only")
    if args.reviewed_sha256 and (args.scan_only or not SHA256.fullmatch(args.reviewed_sha256)):
        parser.error("--reviewed-sha256 requires an install or update and a full bundle digest")
    target = args.dest or CODEX_HOME / "skills"
    try:
        with tempfile.TemporaryDirectory(prefix="codex-skill-review-") as temp:
            scratch = Path(temp)
            snapshot = scratch / "snapshot"
            snapshot.mkdir()
            if args.github:
                stage_github(args.github, args.ref, args.path, snapshot)
            else:
                stage_local(args.source.expanduser(), snapshot)
            name = declared_name(snapshot)
            digest = snapshot_digest(snapshot)
            scan(snapshot, name, scratch)
            if snapshot_digest(snapshot) != digest:
                raise GateError("The private snapshot changed during its scan.")
            print(f"STATIC PASS: {name}, SkillSpector {SCANNER_VERSION}, sha256 {digest}", flush=True)
            signals = review_signals(snapshot)
            if signals:
                print(f"Read-only review required for {', '.join(sorted(signals))}.", flush=True)
            if args.scan_only:
                if args.review_dir:
                    reviewed_copy = export_review_copy(snapshot, args.review_dir.expanduser(), digest)
                    print(f"Review copy: {reviewed_copy}")
            else:
                if args.reviewed_sha256 and args.reviewed_sha256 != digest:
                    raise GateError("The bundle does not match the completed read-only review.")
                if signals and not args.reviewed_sha256:
                    raise GateError("Complete a read-only review of the exact bundle before activation.")
                installed = install(snapshot, target.expanduser(), name, digest, update=args.update)
                print(f"{'Updated' if args.update else 'Installed'}: {installed}")
        return 0
    except (GateError, OSError, RuntimeError, UnicodeError, zipfile.BadZipFile,
            json.JSONDecodeError, subprocess.TimeoutExpired) as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
