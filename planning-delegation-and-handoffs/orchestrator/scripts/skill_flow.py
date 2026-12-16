"""The instruction-only skill workflow. Never import or run a candidate."""
import hashlib
import json
from pathlib import Path
import re
import tempfile

GRAPH = Path(__file__).resolve().parents[1] / "workflows/skill-development.json"
FIELDS = {"description", "instructions", "display_name", "short_description", "default_prompt"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def words(value):
    return isinstance(value, str) and bool(value.strip())


def identifier(value):
    return words(value) and len(value) <= 63 and re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", value)


def check_brief(brief):
    require(identifier(brief.get("name")), "Use a lowercase hyphenated skill name")
    cases = brief.get("cases")
    require(isinstance(cases, dict) and cases and all(identifier(k) and words(v)
            for k, v in cases.items()), "Supply named test cases with nonempty inputs")


def render(name, draft):
    def quote(key):
        return json.dumps(draft[key].strip(), ensure_ascii=False)

    instructions = draft["instructions"].strip()
    body = f'---\nname: "{name}"\ndescription: {quote("description")}\n---\n\n{instructions}\n'
    ui = "interface:\n" + "".join(
        f"  {key}: {quote(key)}\n" for key in ("display_name", "short_description", "default_prompt"))
    return {"SKILL.md": body.encode(), "agents/openai.yaml": ui.encode()}


def files_digest(files):
    return hashlib.sha256(json.dumps(
        {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}, sort_keys=True
    ).encode()).hexdigest()


def package(run, name, draft):
    require(identifier(name), "Invalid candidate name")
    files = render(name, draft)
    digest = files_digest(files)
    # Staging and rename make interrupted render attempts idempotent.
    path = run / f"candidate-{digest}" / name
    require(not path.parent.is_symlink(), "Unexpected candidate link")
    if not path.parent.exists():
        with tempfile.TemporaryDirectory(dir=run) as temp:
            stage = Path(temp) / "stage"
            (stage / name / "agents").mkdir(parents=True)
            for rel, content in files.items():
                (stage / name / rel).write_bytes(content)
            stage.rename(path.parent)
    result = {"path": str(path.relative_to(run)), "sha256": digest}
    verify(run, result)
    return result


def verify(run, candidate):
    digest = candidate["sha256"]
    relpath = Path(candidate["path"])
    require(isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest)
            and identifier(relpath.name) and relpath.parts == (f"candidate-{digest}", relpath.name),
            "Invalid candidate path")
    path = run / relpath
    require(not path.parent.is_symlink() and not path.is_symlink() and path.is_dir(),
            "Missing or redirected candidate. Restore the original or start a new run")
    actual = {}
    for item in path.rglob("*"):
        rel = item.relative_to(path).as_posix()
        require(not item.is_symlink(), "Candidate contains a link")
        if rel == "agents" and item.is_dir():
            continue
        require(rel in ("SKILL.md", "agents/openai.yaml") and item.is_file(),
                f"Unexpected candidate resource {rel}")
        actual[rel] = item.read_bytes()
    require(files_digest(actual) == candidate["sha256"],
            "Candidate changed. Restore the original or start a new run")
    return path


def validate(run, candidate, draft):
    path = verify(run, candidate)
    # Only accept the fixed two-file format generated here. Never load code
    # from the candidate, the current project or an installed validator.
    require(files_digest(render(path.name, draft)) == candidate["sha256"],
            "Candidate differs from the submitted draft")
    errors = []
    description = draft["description"].strip()
    if len(description) > 1024 or re.search(r"[<>]", description):
        errors.append("Use a description of at most 1024 characters without angle brackets")
    if any(re.search(r"(?mi)^\s*\[TODO:", draft[field]) for field in FIELDS):
        errors.append("Complete all draft placeholders")
    if any(re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u2028\u2029]", draft[field])
           for field in FIELDS):
        errors.append("Remove control characters and unusual line separators")
    if not 25 <= len(draft["short_description"].strip()) <= 64:
        errors.append("Use 25–64 characters for the UI short description")
    if not re.search(r"\$" + re.escape(path.name) + r"(?![\w-])", draft["default_prompt"]):
        errors.append("Reference $" + path.name + " in the default prompt")
    if re.search(r"\]\((?:\./)?(?:scripts|assets|references)/", draft["instructions"]):
        errors.append("Instruction-only candidates cannot depend on absent local resources")
    verify(run, candidate)
    return errors, {"validator": "Built-in two-file checks", "sha256": candidate["sha256"]}
