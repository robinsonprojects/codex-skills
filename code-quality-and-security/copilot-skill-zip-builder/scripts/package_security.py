"""Offline security checks for the exact contents of a staged Copilot skill."""
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

VERSION = "2.13.6"
SCANNER = Path.home() / ".codex" / "skill-security" / f"skillspector-{VERSION}" / "bin" / "skillspector"
OFFICE = {".docx", ".pptx", ".xlsx"}
REVIEW_ASSETS = {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".bmp"}
ACTIVE_OR_LEGACY = {".doc", ".docm", ".ppt", ".ppsm", ".xls", ".xlsm"}
SECRET = re.compile(
    rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|\b(?:gh[pousr]_[A-Za-z0-9]{30,}|"
    rb"github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{20,}|"
    rb"sk-proj-[A-Za-z0-9_-]{30,})\b"
)
AUTOMATIC_OFFICE_FIELD = re.compile(
    r"(?:^|[\s{])(?:DDE(?:AUTO)?|INCLUDETEXT|INCLUDEPICTURE|LINK|DATABASE|"
    r"IMPORT|RD)(?:[\s}]+|$)", flags=re.I
)
ACTIVE_FORMULA = re.compile(
    r"\b(?:WEBSERVICE|RTD|IMAGE|IMPORTDATA|IMPORTXML|IMPORTHTML|STOCKHISTORY)\s*\("
    r"|\[[^]]+\][^!]+!|\|[^!]+!", flags=re.I
)


class BrowserResources(HTMLParser):
    """Surface automatic loads in packaged HTML for the release review."""

    def __init__(self, member, items):
        super().__init__()
        self.member = member
        self.items = items

    def handle_starttag(self, tag, attributes):
        resource_attributes = {"src", "srcset", "poster", "ping", "formaction"}
        if tag == "link":
            resource_attributes.add("href")
        if tag == "object":
            resource_attributes.add("data")
        if tag == "form":
            resource_attributes.add("action")
        for name, value in attributes:
            if (name in resource_attributes and value
                and re.search(r"(?:^|[\s,])(?:https?:)?//", value, re.I)):
                add_item(self.items, "browser_review", "external_resource", self.member, self.getpos()[0])


def add_item(items, kind, code, path, line=None, severity=None):
    # Raw analyzer prose and snippets may contain secrets or candidate instructions.
    item = {"kind": kind, "code": code, "file": path, "line": line, "severity": severity}
    key = sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()[:16]
    items[key] = {"key": key, **item}


def scan_result(snapshot, name, names, blockers, items):
    try:
        with TemporaryDirectory(prefix="copilot-scan-home-") as home:
            result = subprocess.run(
                [str(SCANNER), "scan", str(snapshot), "--no-llm", "--format", "json"],
                cwd=home, env={"HOME": home, "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"},
                capture_output=True, check=False, timeout=180,
            )
        # Exit 1 can represent a completed scan whose risk threshold was exceeded.
        # Preserve the findings and still make the release decision from the report.
        if result.returncode not in (0, 1):
            raise ValueError("Scanner did not complete.")
        raw = json.loads(result.stdout)
        coverage = raw["analysis_completeness"]
        metadata = raw["metadata"]
        if not (
            raw["execution_successful"] is True and coverage["execution_successful"] is True
            and coverage["scanned_components"] > 0 and raw["skill"]["name"] == name
            and metadata["skillspector_version"] == VERSION and metadata["llm_requested"] is False
            and raw["suppressed_count"] == 0
            and set(names).issubset({component["path"] for component in raw["components"]})
        ):
            raise ValueError("Scanner identity or file coverage did not match the package.")
        for finding in raw["issues"]:
            code = finding["id"]
            severity = finding["severity"]
            location = finding.get("location") or {}
            if not re.fullmatch(r"[A-Z0-9_-]{1,40}", code) or severity not in {
                "CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"
            }:
                raise ValueError("Unrecognized scanner finding.")
            path, line = location.get("file"), location.get("start_line")
            if path and path.split("!/", 1)[0] not in names:
                raise ValueError("Unverified finding location.")
            if severity in {"CRITICAL", "HIGH"}:
                blockers.append(f"SkillSpector {severity} {code} at {path!r}, line {line}.")
            else:
                add_item(items, "scanner_finding", code, path, line, severity)
        exclusions = coverage["scope_exclusions"]
        for excluded in exclusions:
            path = excluded.get("path")
            # A text analyzer cannot read a raster image. A manual pass can
            # inspect the image and its metadata without pretending it was text-scanned.
            if (excluded.get("fatal") is False and excluded.get("reason_code") == "binary_content"
                and path and path.split("!/", 1)[0] in names
                and Path(path).suffix.lower() in REVIEW_ASSETS):
                add_item(items, "coverage_gap", "binary_content", path)
            else:
                blockers.append(f"Unresolved scanner coverage exclusion at {path!r}.")
        if (
            coverage["is_complete"] is not True or coverage["status"] != "complete"
            or coverage["partially_inspected_files"] != 0 or coverage["entirely_uninspected_files"] != 0
            or coverage.get("ledger_exceptions")
        ):
            blockers.append("SkillSpector reported incomplete inspection.")
        risk = raw["risk_assessment"]
        if risk["recommendation"] not in {"SAFE", "CAUTION"}:
            blockers.append("SkillSpector did not return a releasable recommendation.")
        return {"version": VERSION, "score": risk["score"], "recommendation": risk["recommendation"],
                "components": coverage["scanned_components"]}
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, AttributeError, KeyError):
        blockers.append(f"SkillSpector {VERSION} was unavailable, failed, or returned unverifiable results.")
        return None


def office_xml(archive, part):
    data = archive.read(part)
    if SECRET.search(data):
        raise ValueError("Possible credential material in an Office part.")
    if re.search(rb"<!\s*(?:DOCTYPE|ENTITY)\b", data, re.I):
        raise ValueError("Office XML declares document types or entities.")
    return ElementTree.fromstring(data)


def inspect_office(data, extension, nested=False):
    with ZipFile(BytesIO(data)) as archive:
        parts = archive.infolist()
        names = {part.filename for part in parts}
        if "[Content_Types].xml" not in names or len(parts) != len(names):
            raise ValueError("Invalid Office file or duplicate internal entries.")
        if len(parts) > 4000 or sum(part.file_size for part in parts) > 125_000_000:
            raise ValueError("Office expansion exceeds the local inspection budget.")
        for part in parts:
            name = part.filename.lower()
            if part.flag_bits & 1 or name.startswith(("/", "\\")) or ".." in name.split("/"):
                raise ValueError("Encrypted or unsafe Office member.")
            if any(marker in name for marker in (
                "vbaproject", "/activex/", "externallinks/", "connections.xml", "/querytables/",
                "/webextensions/", "/macrosheets/", "/customui/",
            )):
                raise ValueError("Office file contains active components or linked data.")
            if "/embeddings/" in name:
                if extension == ".pptx" and name.endswith(".xlsx") and not nested:
                    inspect_office(archive.read(part), ".xlsx", nested=True)
                    continue
                raise ValueError("Office file contains an embedded object that needs separate review.")
            if not name.endswith((".xml", ".rels")):
                continue
            root = office_xml(archive, part)
            if name.endswith(".rels"):
                for relation in root:
                    if relation.get("TargetMode", "").casefold() != "external":
                        continue
                    link = urlsplit(relation.get("Target", ""))
                    passive = (link.scheme in {"https", "http"} and link.hostname
                               and not link.username and not link.password) or (
                                   link.scheme == "mailto" and link.path
                               )
                    if not relation.get("Type", "").endswith("/hyperlink") or not passive:
                        raise ValueError("Office file contains a linked external resource.")
            field = []
            for element in root.iter():
                local = element.tag.rsplit("}", 1)[-1]
                attributes = {key.rsplit("}", 1)[-1]: value for key, value in element.attrib.items()}
                if local == "fldSimple" and AUTOMATIC_OFFICE_FIELD.search(attributes.get("instr", "")):
                    raise ValueError("Office file contains an auto-updating external field.")
                if local == "instrText":
                    field.append(element.text or "")
                if local == "fldChar" and attributes.get("fldCharType") in {"begin", "end", "separate"}:
                    if AUTOMATIC_OFFICE_FIELD.search("".join(field)):
                        raise ValueError("Office file contains an auto-updating external field.")
                    field.clear()
                if local == "f" and ACTIVE_FORMULA.search(element.text or ""):
                    raise ValueError("Workbook contains a formula that can access external data.")
            if AUTOMATIC_OFFICE_FIELD.search("".join(field)):
                raise ValueError("Office file contains an auto-updating external field.")


def assess(snapshot, name, names):
    blockers = []
    items = {}
    for member in names:
        path = snapshot / member
        suffix = path.suffix.lower()
        if suffix in ACTIVE_OR_LEGACY:
            blockers.append(f"{member!r} uses a legacy or macro-capable format. Provide a passive equivalent.")
            continue
        data = path.read_bytes()
        if SECRET.search(data):
            blockers.append(f"Possible credential material in {member!r}. Inspect it without repeating values.")
        if suffix in OFFICE:
            try:
                inspect_office(data, suffix)
            except (OSError, ValueError, BadZipFile, ElementTree.ParseError, RuntimeError) as error:
                blockers.append(f"Office inspection blocked for {member!r}. {error}")
            add_item(items, "asset_review", "office_content", member)
        elif suffix in REVIEW_ASSETS:
            add_item(items, "asset_review", "visual_content", member)
        elif b"\x00" in data or not utf8(data):
            blockers.append(f"Text resource {member!r} is not inspectable UTF-8.")
        elif suffix in {".html", ".htm"}:
            parser = BrowserResources(member, items)
            try:
                parser.feed(data.decode("utf-8"))
                parser.close()
            except (AssertionError, ValueError):
                blockers.append(f"HTML resource {member!r} could not be parsed.")
    scanner = scan_result(snapshot, name, names, blockers, items) if not blockers else None
    return {"scanner": scanner, "blockers": blockers, "review_items": list(items.values())}


def utf8(data):
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False
