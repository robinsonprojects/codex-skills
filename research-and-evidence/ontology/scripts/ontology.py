"""Project-local knowledge graphs. Only build and update append revisions."""
import argparse
import collections
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
import unicodedata

STATES = "verified corroborated inferred hypothesized disputed rejected".split()
GROUPS = ("entities", "relationships")
ID = re.compile(r"[a-z0-9][a-z0-9_.-]{0,99}")
TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "graph.html"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def dump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2)


def normal(name):
    return " ".join(unicodedata.normalize("NFKC", name).casefold().split())


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def local(root, name):
    require(not Path(name).is_absolute(), "Use project-relative source paths")
    p = (root / name).resolve()
    require(p.is_relative_to(root) and not p.is_relative_to(root / "ontology"),
            "Source outside project or generated output: " + name)
    return p


def strings(record, keys):
    require(isinstance(record, dict), "Expected object")
    for key in keys.split():
        require(isinstance(record.get(key), str) and record[key].strip(),
                "Missing or empty " + key)


def validate(data, root, fresh=()):
    hashes = {}
    for group in GROUPS:
        for key, r in data[group].items():
            strings(r, "id")
            require(ID.fullmatch(key) and key == r["id"], "Invalid ID " + key)
            fields = {"id", "evidence", "review", "question"}
            if group == "entities":
                strings(r, "name type definition")
                fields.update("name type definition aliases".split())
                aliases = r.get("aliases", [])
                require(isinstance(aliases, list) and all(isinstance(a, str) and a.strip()
                        for a in aliases), "Bad aliases " + key)
            else:
                strings(r, "subject predicate object status reason scope")
                fields.update("subject predicate object status reason scope exclusive".split())
                require(all(r[k] in data["entities"] for k in ("subject", "object")),
                        "Unknown endpoint " + key)
                require(r["status"] in STATES, "Invalid status " + key)
                require(type(r.get("exclusive", False)) is bool, "exclusive must be boolean")
            require(not set(r) - fields, "Unexpected field on " + key + str(set(r)-fields))
            if "question" in r:
                strings(r, "question")
            if "review" in r:
                strings(r["review"], "by date decision note")
                require(r["review"]["decision"] in ("approved", "declined"), "Bad decision")
                datetime.date.fromisoformat(r["review"]["date"])
            ev = r.get("evidence")
            require(isinstance(ev, list) and ev, "Missing evidence " + key)
            for e in ev:
                strings(e, "source locator date excerpt origin")
                datetime.date.fromisoformat(e["date"])
                src = e["source"]
                if src.startswith("https://"):
                    continue
                p = local(root, src)
                if (group, key) in fresh:
                    if src not in hashes:
                        hashes[src] = digest(p)
                    require(e.get("sha256", hashes[src]) == hashes[src], "Stale evidence " + src)
                    e["sha256"] = hashes[src]
                require(re.fullmatch("[0-9a-f]{64}", e.get("sha256", "")), "Bad fingerprint")
            if r.get("status") == "corroborated":
                require(len({normal(e["origin"]) for e in ev}) >= 2, "Need independent origins")


def history(db):
    data = {g: {} for g in GROUPS}
    log = []
    for rev, at, group, key, raw in db.execute("SELECT * FROM revisions ORDER BY rev"):
        record = json.loads(raw)
        data[group][key] = record
        log.append(dict(rev=rev, at=at, group=group, record=record))
    return data, log


def apply(db, root, batch, mode):
    require(isinstance(batch, dict) and set(batch) <= set(GROUPS), "Invalid batch keys")
    db.execute("BEGIN IMMEDIATE")
    data, log = history(db)
    require(mode != "build" or not log, "Existing graph. Use update")
    changes = {}
    for group, rows in batch.items():
        require(isinstance(rows, list), "Expected record list")
        for row in rows:
            strings(row, "id")
            key = row["id"]
            require((group, key) not in changes, "Duplicate ID " + key)
            changes[group, key] = data[group].get(key)
            data[group][key] = row
    require(changes, "Empty batch")
    validate(data, root, changes)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for (group, key), old in changes.items():
        new = data[group][key]
        if new == old:
            continue
        if old:
            immutable = ("type",) if group == "entities" else ("subject", "predicate", "object", "scope")
            require(all(old[k] == new[k] for k in immutable), "Use a new ID for " + key)
            require("review" not in old or old["review"] != new.get("review"),
                    "Remove stale review or record a fresh decision for " + key)
        db.execute("INSERT INTO revisions(at,kind,id,record) VALUES(?,?,?,?)",
                   (now, group, key, dump(new)))
    db.commit()
    return len(history(db)[1]) - len(log)


def index(data):
    names = collections.defaultdict(set)
    for key, r in data["entities"].items():
        for a in [r["name"], *r.get("aliases", [])]:
            names[normal(a)].add(key)
    return {n: sorted(ids) for n, ids in names.items()}


def accepted(r):
    return (r["status"] in ("verified", "corroborated")
            and r.get("review", {}).get("decision") != "declined")


def analyze(data, root):
    conflicts = [dict(alias=k, ids=v) for k, v in index(data).items() if len(v)>1]
    gaps, audit, links, buckets, checked = [], [], set(), collections.defaultdict(list), {}
    for group in GROUPS:
        for key, r in data[group].items():
            label = group + "/" + key
            if r.get("question"):
                gaps.append(label + " — " + r["question"])
            for e in r["evidence"]:
                s = e["source"]
                if s.startswith("https://"):
                    audit.append(label + " — remote source unchecked: " + s)
                    continue
                if s not in checked:
                    try:
                        checked[s] = digest(local(root, s))
                    except OSError:
                        checked[s] = None
                if checked[s] != e["sha256"]:
                    audit.append(label + " — missing or changed: " + s)
            if group == "relationships":
                if accepted(r):
                    links.update([r["subject"], r["object"]])
                elif r["status"] != "rejected":
                    gaps.append(label + " — check " + r["status"] + " claim and review decision")
                if r["status"] == "disputed":
                    conflicts.append(dict(disputed=key))
                if r["status"] != "rejected" and r.get("review", {}).get("decision") != "declined":
                    buckets[r["subject"], normal(r["predicate"]), normal(r["scope"])].append(r)
    for rows in buckets.values():
        if any(r.get("exclusive") for r in rows) and len({r["object"] for r in rows})>1:
            conflicts.append(dict(competing=[r["id"] for r in rows]))
    gaps.extend("No supported links for " + k for k in sorted(set(data["entities"])-links))
    return dict(conflicts=conflicts, gaps=gaps, source_checks=audit)


def explore(data, args):
    names = index(data)
    def resolve(q):
        if q in data["entities"]:
            return q
        ids = names.get(normal(q), [])
        require(len(ids)==1, "Unknown or ambiguous name: " + q + " " + str(ids))
        return ids[0]
    start = resolve(args.items[0])
    edges = collections.defaultdict(list)
    for r in data["relationships"].values():
        if accepted(r) or (args.include_uncertain and r["status"] != "rejected"
                           and r.get("review", {}).get("decision") != "declined"):
            a, b = r["subject"], r["object"]
            edges[a].append((b, r))
            if b != a:
                edges[b].append((a, r))
    if args.mode == "explore":
        return dict(entity=data["entities"][start], links=[r for _, r in edges[start]])
    end = resolve(args.items[1])
    queue = collections.deque([start])
    prev = {start: None}
    while queue:
        here = queue.popleft()
        if here == end:
            path = []
            while here != start:
                before, edge = prev[here]
                path.append(dict(traverse_from=before, traverse_to=here, claim=edge))
                here = before
            return dict(found=True, path=path[::-1])
        for other, edge in edges[here]:
            if other not in prev:
                prev[other] = here, edge
                queue.append(other)
    return dict(found=False)


def write(folder, name, text):
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=folder, delete=False) as f:
        f.write(text + "\n")
    os.replace(f.name, folder / name)


def export(folder, data, log, report):
    payload = {g: list(rows.values()) for g, rows in data.items()}
    files = dict(payload, aliases=index(data), conflicts=report["conflicts"],
                 definitions={k:r["definition"] for k,r in data["entities"].items()},
                 evidence={g:{k:r["evidence"] for k,r in rows.items()} for g,rows in data.items()},
                 history=log, audit=report, snapshot=payload)
    for name, obj in files.items():
        write(folder, name+".json", dump(obj))
    schema = dict(version=1, statuses=STATES, types=sorted({e["type"] for e in payload["entities"]}),
                  predicates=sorted({e["predicate"] for e in payload["relationships"]}))
    write(folder, "schema.yaml", dump(schema))
    write(folder, "open-questions.md", "# Open questions\n\n" + "\n".join("- "+s for s in report["gaps"]))
    write(folder, "change-history.md", "# Revisions\n\n" + "\n".join(
        f"- {x['rev']} · {x['at']} · {x['group']}/{x['record']['id']}" for x in log))
    safe = dump(dict(payload, **report)).replace("<", r"\u003c")
    write(folder, "knowledge-graph.html", TEMPLATE.read_text(encoding="utf8").replace("__DATA__", safe))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--include-uncertain", action="store_true")
    counts = dict(build=1, update=1, explore=1, connect=2, challenge=0, gaps=0,
                  audit=0, compare=1, export=0, visualize=0)
    parser.add_argument("mode", choices=counts)
    parser.add_argument("items", nargs="*")
    args = parser.parse_args()
    mode = args.mode
    require(len(args.items)==counts[mode], f"{mode} requires {counts[mode]} arguments")
    root = args.project.resolve(strict=True)
    folder = root / "ontology"
    path = folder / "ontology.db"
    require(not folder.is_symlink() and not path.is_symlink(), "Refusing symlink destination")
    if mode == "build":
        require(not folder.exists() or not any(folder.iterdir()) or path.is_file(),
                "Choose an empty ontology folder")
        folder.mkdir(exist_ok=True, mode=0o700)
    else:
        require(path.is_file(), "Build this project first")
    with sqlite3.connect(path) as db:
        if mode == "build" and not db.execute("SELECT name FROM sqlite_master").fetchall():
            db.execute("CREATE TABLE revisions(rev INTEGER PRIMARY KEY, at TEXT, kind TEXT, id TEXT, record TEXT)")
        result = {}
        if mode in ("build", "update"):
            result["changes"] = apply(db, root, json.loads(Path(args.items[0]).read_text()), mode)
        data, log = history(db)
        require(log, "Empty graph")
        validate(data, root)
        if mode in ("connect","explore"):
            answer = explore(data, args)
            report = analyze(data, root)
            answer["source_checks"] = report["source_checks"]
            answer["conflicts"] = report["conflicts"]
            return answer
        if mode == "compare":
            other = json.loads(Path(args.items[0]).read_text())
            diff = {}
            for g in GROUPS:
                old = {r["id"]: r for r in other[g]}
                new = data[g]
                diff[g] = dict(added=sorted(new.keys()-old.keys()), removed=sorted(old.keys()-new.keys()),
                               changed=sorted(k for k in new.keys() & old.keys() if new[k]!=old[k]))
            return diff
        report = analyze(data, root)
        if mode == "audit":
            require(db.execute("PRAGMA integrity_check").fetchall()==[("ok",)], "SQLite integrity failure")
            return report
        if mode in ("challenge","gaps"):
            return report["gaps"] if mode=="gaps" else report
        export(folder, data, log, report)
        return dict(result, revisions=len(log), graph=str(folder/"knowledge-graph.html"),
                    **{k:len(v) for k,v in {**data,**report}.items()})


if __name__ == "__main__":
    try:
        print(dump(main()))
    except (ValueError, OSError, sqlite3.Error, KeyError, TypeError) as exc:
        raise SystemExit(str(exc))
