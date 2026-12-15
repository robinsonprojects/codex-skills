"""Build, scan and file local Microsoft 365 Copilot Agent Builder ZIPs."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import shutil
import stat
from tempfile import NamedTemporaryFile, TemporaryDirectory
import unicodedata
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

from package_security import assess

MAX_PACKAGE = 50_000_000
MAX_MEMBER = 25_000_000
MAX_FILES = 350
CATEGORIES = ("HTML and UI", "Evidence and Maps", "Interactive Slides", "Agent Authoring", "Office and Data")
SUPPORTED = set((
    ".json .xml .yaml .yml .ini .config .utf8 .docx .doc .docm .pdf .txt .rtf .md "
    ".ppt .pptx .ppsm .xlsx .xls .xlsm .csv .tsv .html .htm .png .jpg .jpeg .gif .bmp .log "
    ".py .js .mjs .cjs .ts .mts .sh .bash"
).split())
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HIDDEN_CACHE = {".DS_Store", "__pycache__"}


def fail(message):
    raise ValueError(message)


def validate_path(name):
    parts = name.split("/")
    if (
        len(parts) > 3 or any(not part or part.startswith(".") or part.endswith((".", " ")) for part in parts)
        or re.search(r'[\\:*?"<>|\x00-\x1f\x7f]', name)
        or any(unicodedata.category(character) in {"Cc", "Cf"} for character in name)
        or any(part.casefold() in {"mcp.json", "hooks.json", "agents.md"} for part in parts)
    ):
        fail(f"Unsafe member path or more than three path components including the filename: {name!r}")
    if Path(name).suffix.lower() not in SUPPORTED:
        fail(f"Unsupported Agent Builder file type: {name!r}")


def member_paths(names):
    if not 1 <= len(names) <= MAX_FILES or "SKILL.md" not in names:
        fail("The package needs root SKILL.md and must be within the Agent Builder file limit.")
    seen = {}
    for name in names:
        validate_path(name)
        for prefix in [*reversed(Path(name).parents), Path(name)]:
            spelling = prefix.as_posix()
            key = unicodedata.normalize("NFC", spelling).casefold()
            if key in seen and seen[key] != spelling:
                fail(f"Conflicting member paths: {name!r}")
            seen[key] = spelling
    files = set(names)
    if len(files) != len(names) or any(
        parent.as_posix() in files for name in names for parent in Path(name).parents
    ):
        fail("The archive contains duplicate paths or conflicts between a file and folder.")


def skill_name(directory):
    try:
        import yaml
    except ImportError as error:
        raise ValueError("PyYAML is missing from the local Codex Python environment.") from error

    text = (directory / "SKILL.md").read_text(encoding="utf-8")
    match = re.fullmatch(r"---\s*\n(.*?)\n---[^\S\n]*\n(.*)", text, flags=re.S)
    if not match or not match[2].strip() or len(text) >= 20_000:
        fail("SKILL.md needs YAML frontmatter and instructions under 20,000 characters.")
    # Reject duplicate metadata keys so the two parsers cannot disagree about the identity.
    try:
        document = yaml.compose(match[1], Loader=yaml.SafeLoader)
        meta = yaml.safe_load(match[1])
    except yaml.YAMLError as error:
        raise ValueError("SKILL.md frontmatter is not valid YAML.") from error
    if not isinstance(document, yaml.MappingNode):
        fail("The SKILL.md frontmatter must be a mapping.")
    keys = [key.value for key, _ in document.value if isinstance(key, yaml.ScalarNode)]
    if len(keys) != len(document.value) or len(set(keys)) != len(keys):
        fail("SKILL.md frontmatter has unsupported or duplicate keys.")
    name, description = meta.get("name"), meta.get("description")
    if not isinstance(name, str) or len(name) > 64 or not NAME.fullmatch(name):
        fail("SKILL.md needs a lowercase, hyphenated name of up to 64 characters.")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        fail("SKILL.md needs a description between 1 and 1,024 characters.")
    return name


def snapshot_source(source, destination):
    if source.is_symlink() or not source.is_dir():
        fail("Use an ordinary local source directory or ZIP.")
    files = {}
    for parent, dirs, children in os.walk(source, followlinks=False, onerror=lambda error: fail(str(error))):
        parent = Path(parent)
        for name in [*dirs, *children]:
            path = parent / name
            mode = path.lstat().st_mode
            if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
                fail(f"Source contains a link or special file: {path.relative_to(source)}")
            if not stat.S_ISREG(mode) and name in children:
                fail(f"Source member changed type: {path.relative_to(source)}")
        dirs[:] = sorted(name for name in dirs if name not in HIDDEN_CACHE)
        for name in sorted(set(children) - HIDDEN_CACHE):
            path = parent / name
            files[path.relative_to(source).as_posix()] = path
            if len(files) > MAX_FILES:
                fail("Source has too many files. Choose the specific skill directory.")
    member_paths(list(files))
    for name, source_path in files.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(source_path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_MEMBER:
                fail(f"Source member changed type or exceeds 25 MB: {name!r}")
            data = stream.read(MAX_MEMBER + 1)
        if len(data) > MAX_MEMBER:
            fail(f"Source member exceeds 25 MB: {name!r}")
        target.write_bytes(data)


def make_archive(directory, destination):
    name = skill_name(directory)
    archive = destination / f"{name}.zip"
    with ZipFile(archive, "x", ZIP_DEFLATED) as packaged:
        for path in sorted(directory.rglob("*")):
            if path.is_file():
                entry = ZipInfo(path.relative_to(directory).as_posix(), (1980, 1, 1, 0, 0, 0))
                entry.external_attr = 0o100644 << 16
                packaged.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    return archive


def get_archive(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_PACKAGE:
        fail("Supply a regular ZIP no larger than 50 MB.")
    with path.open("rb") as stream:
        data = stream.read(MAX_PACKAGE + 1)
    if len(data) > MAX_PACKAGE:
        fail("ZIP exceeds 50 MB.")
    return data


def unpack(data, destination):
    with ZipFile(BytesIO(data)) as archive:
        members = archive.infolist()
        if len(members) > MAX_FILES * 4:
            fail("ZIP contains too many entries.")
        files = []
        for member in members:
            mode = stat.S_IFMT(member.external_attr >> 16)
            if mode not in (0, stat.S_IFDIR if member.is_dir() else stat.S_IFREG) or member.flag_bits & 1:
                fail("ZIP contains a link, special file, or encrypted member.")
            if member.filename != member.orig_filename:
                fail("ZIP contains a truncated or ambiguous member name.")
            if not member.is_dir():
                files.append(member)
        names = [file.filename for file in files]
        member_paths(names)
        expected_dirs = {p.as_posix() + "/" for name in names for p in Path(name).parents if p != Path(".")}
        directories = [member.filename for member in members if member.is_dir()]
        if len(set(directories)) != len(directories) or set(directories) - expected_dirs:
            fail("ZIP contains unexpected or duplicate directory entries.")
        for file in files:
            if file.file_size > MAX_MEMBER:
                fail(f"ZIP member exceeds 25 MB: {file.filename!r}")
            target = destination / file.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(file) as stream, target.open("xb") as output:
                shutil.copyfileobj(stream, output)
        return names


def review_archive(data, snapshot):
    names = unpack(data, snapshot)
    name = skill_name(snapshot)
    return {"skill": name, "sha256": sha256(data).hexdigest(), "bytes": len(data),
            "members": names, **assess(snapshot, name, names)}


def stage(args):
    staging = args.staging.resolve()
    if args.library and (staging == args.library.resolve() or args.library.resolve() in staging.parents):
        fail("Stage outside the selected library.")
    if any((folder / "README.md").is_file() and any((folder / cat).is_dir() for cat in CATEGORIES)
           for folder in staging.parents):
        fail("Stage outside a library containing an index and category folders.")
    if any(
        part in {".codex", ".agents"} for part in args.staging.resolve().parts
    ):
        fail("Stage outside the shareable library and Codex skill discovery paths.")
    args.staging.mkdir(mode=0o700)
    with TemporaryDirectory(prefix="copilot-source-") as scratch:
        sandbox = Path(scratch)
        if args.source.suffix.lower() == ".zip" and not args.source.is_dir():
            data = get_archive(args.source)
        else:
            source = sandbox / "source"
            source.mkdir()
            snapshot_source(args.source, source)
            data = get_archive(make_archive(source, sandbox))
    if not data:
        fail("Empty candidate archive.")
    snapshot = staging / "review"
    snapshot.mkdir()
    report = review_archive(data, snapshot)
    (args.staging / f"{report['skill']}.zip").write_bytes(data)
    (args.staging / "scan.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"scan": str(args.staging / "scan.json"), "skill": report["skill"],
                      "sha256": report["sha256"], "blockers": len(report["blockers"]),
                      "review_items": len(report["review_items"])}))
    return 2 if report["blockers"] else 0


def review_attested(path, report):
    conclusions = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(conclusions, dict):
        fail("The read-only review must be a JSON object.")
    if conclusions.get("sha256") != report["sha256"] or conclusions.get("verdict") != "PASS":
        fail("The completed read-only review must pass and match the candidate's SHA-256.")
    if not isinstance(conclusions.get("summary"), str) or not conclusions["summary"].strip():
        fail("The read-only review needs a brief scope and conclusion.")
    items = conclusions.get("resolutions")
    if not isinstance(items, dict) or set(items) != {item["key"] for item in report["review_items"]}:
        fail("The review must account for every scanner finding and coverage item in the exact candidate.")
    if any(not isinstance(reason, str) or not reason.strip() for reason in items.values()):
        fail("Every scanner item needs a specific review conclusion.")


def publish(args):
    data = get_archive(args.archive)
    with TemporaryDirectory(prefix="copilot-file-") as scratch:
        report = review_archive(data, Path(scratch))
    if report["blockers"]:
        fail("Filing blocked. Resolve the scan blockers and stage a new candidate.")
    review_attested(args.review_file, report)
    if args.library.is_symlink() or not args.library.is_dir():
        fail("Select an existing local library directory.")
    if (args.library / "README.md").is_symlink() or not (args.library / "README.md").is_file():
        fail("Select a library containing a regular README.md index.")
    root = args.library.resolve()
    if any(root in item.resolve().parents for item in (args.archive, args.review_file)):
        fail("Keep staging files and review records outside the library.")
    category = args.library / args.category
    if category.is_symlink() or not category.is_dir():
        fail("Select an existing library category.")
    name = f"{report['skill']}.zip"
    destination = category / name
    if any((args.library / other / name).exists() or (args.library / other / name).is_symlink()
           for other in CATEGORIES if other != args.category):
        fail("The library already has a ZIP with this name under a different category.")
    with NamedTemporaryFile(prefix=".copilot-", dir=category) as staged:
        staged.write(data)
        staged.flush()
        os.fsync(staged.fileno())
        try:
            os.link(staged.name, destination)
            status = "filed"
        except FileExistsError:
            if get_archive(destination) != data:
                fail("A different ZIP with this name already exists. Leave it intact and follow the update workflow.")
            status = "already filed"
    if destination.read_bytes() != data:
        fail("Library ZIP differs from the reviewed archive.")
    print(json.dumps({"status": status, "zip": str(destination), "sha256": report["sha256"]}))
    return 0


def main():
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    prep = modes.add_parser("stage")
    prep.add_argument("--source", type=Path, required=True)
    prep.add_argument("--staging", type=Path, required=True)
    prep.add_argument("--library", type=Path, help="Keep staging outside this intended library.")
    prep.set_defaults(run=stage)
    file = modes.add_parser("file")
    file.add_argument("--archive", type=Path, required=True)
    file.add_argument("--review-file", type=Path, required=True)
    file.add_argument("--library", type=Path, required=True)
    file.add_argument("--category", choices=CATEGORIES, required=True)
    file.set_defaults(run=publish)
    args = parser.parse_args()
    try:
        return args.run(args)
    except (OSError, ValueError, BadZipFile, RuntimeError, NotImplementedError) as error:
        parser.exit(2, f"Copilot skill ZIP blocked: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
