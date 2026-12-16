#!/usr/bin/env python3
"""Run dependency graphs locally. Agent work crosses a typed, resumable handoff."""
import argparse
from graphlib import TopologicalSorter
import hashlib
import json
from pathlib import Path
import secrets
import sqlite3
import sys

sys.dont_write_bytecode = True
import skill_flow as skill
from skill_flow import require, words, identifier


def encode(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False)


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    require(isinstance(data, dict), "Expected a JSON object")
    return data


def plan(graph, builtin):
    nodes = {}
    require(set(graph) <= {"nodes", "max_corrections"}, "Unexpected graph fields")
    limit = graph.get("max_corrections", 3)
    require(type(limit) is int and 0 <= limit <= 3, "Set max_corrections between 0 and 3")
    require(isinstance(graph.get("nodes"), list) and 1 <= len(graph["nodes"]) <= 64,
            "Supply 1–64 nodes")
    kinds = {"assignment", "review"}
    if builtin:
        kinds.update({"author", "package", "validate", "trial"})
    for node in graph["nodes"]:
        require(isinstance(node, dict) and set(node) <= {"id", "kind", "needs", "task", "retry"},
                "Unexpected node fields")
        key = node.get("id")
        require(identifier(key) and key not in nodes, "Invalid or duplicate node ID")
        kind = node.get("kind")
        require(kind in kinds, f"Unsupported node kind {kind}")
        needs = node.get("needs")
        require(isinstance(needs, list) and all(identifier(n) for n in needs)
                and len(needs) == len(set(needs)), f"Invalid dependencies on {key}")
        if kind not in {"package", "validate"}:
            require(words(node.get("task")), f"Missing task on {key}")
        nodes[key] = node

    deps = {key: node["needs"] for key, node in nodes.items()}
    require(all(k in nodes for parents in deps.values() for k in parents), "Unknown dependency")
    order = list(TopologicalSorter(deps).static_order())
    ancestors = {}
    for key in order:
        ancestors[key] = set(deps[key])
        for parent in deps[key]:
            ancestors[key].update(ancestors[parent])
        node = nodes[key]
        if node["kind"] in {"review", "validate"}:
            target = node.get("retry")
            require(target in ancestors[key] and nodes[target]["kind"] in {"assignment", "author"},
                    f"{key} must retry an upstream worker")
        else:
            require("retry" not in node, "Only checks and reviews may request corrections")
    final = order[-1]
    require(nodes[final]["kind"] == "review" and ancestors[final] == set(nodes) - {final},
            "A final review must cover every branch")
    return nodes, order, ancestors


def start(brief, graph, builtin):
    require(words(brief.get("objective")), "Supply an objective")
    criteria = brief.get("criteria")
    require(isinstance(criteria, list) and criteria and all(map(words, criteria)),
            "Supply acceptance criteria")
    if builtin:
        skill.check_brief(brief)
    plan(graph, builtin)
    return dict(brief=brief, graph=graph, builtin=builtin, done={}, pending={}, contributors={},
                corrections=0, failures=[], feedback={}, status="running")


def request(state, node, ancestors):
    key, kind = node["id"], node["kind"]
    brief = state["brief"]
    expected = {"assignment": ["result"], "author": sorted(skill.FIELDS),
                "trial": ["answers"], "review": ["verdict", "evidence"]}[kind]
    job = dict(ticket=secrets.token_hex(16), node=key, role=kind, task=node["task"],
               brief=brief, required=["ticket", "actor", *expected],
               feedback=state["feedback"].get(key), inputs={})
    if kind == "trial":
        job["brief"] = {"cases": brief["cases"]}
        job["inputs"]["candidate"] = state["done"]["candidate"]
    else:
        for dep in sorted(ancestors[key] if kind == "review" else node["needs"]):
            job["inputs"][dep] = state["done"][dep]
    return job


def correct(state, node, ancestors, reason):
    key, target = node["id"], node["retry"]
    done = state["done"]
    previous = done[target]
    # Ignore worker identity and ticket when detecting unchanged failed work.
    content = done["candidate"]["sha256"] if state["builtin"] else previous["result"].strip()
    signature = hashlib.sha256(encode([key, content]).encode()).hexdigest()
    repeated = any(f["signature"] == signature for f in state["failures"])
    state["failures"].append(dict(node=key, signature=signature, reason=reason))
    if repeated or state["corrections"] >= state["graph"].get("max_corrections", 3):
        state["status"] = "blocked"
        state["blocker"] = "Repeated failed output" if repeated else "Correction limit reached"
        state["pending"].clear()
        return
    state["corrections"] += 1
    state["feedback"][target] = {"from": key, "reason": reason, "previous": previous}
    for other, upstream in ancestors.items():
        if other == target or target in upstream:
            done.pop(other, None)
            state["pending"].pop(other, None)


def job_for(state, ticket, actor, ancestors):
    job = next((j for j in state["pending"].values() if j["ticket"] == ticket), None)
    require(job is not None, "Unknown, stale or already used ticket")
    require(words(actor), "Supply the real actor ID")
    actor = actor.strip().casefold()
    if "assigned" in job:
        require(job["assigned"]["actor"].strip().casefold() == actor, "Ticket already assigned")
    if job["role"] in {"trial", "review"}:
        # A corrected draft may retain work from any earlier author. Keep that
        # history even after invalidating the affected nodes and their tickets.
        excluded = {node["id"] for node in state["graph"]["nodes"]
                    if node["id"] in ancestors[job["node"]] and node["kind"] != "review"}
        if job["role"] == "trial":
            excluded.update(state["contributors"])  # Fresh, blind trial each round.
        require(all(actor not in state["contributors"].get(key, []) for key in excluded),
                "Use an independent actor")
    return job


def accept(state, nodes, ancestors, reply):
    job = job_for(state, reply.get("ticket"), reply.get("actor"), ancestors)
    key, kind = job["node"], job["role"]
    require(set(reply) == set(job["required"]), f"Expected only {job['required']}")
    require(all(words(v) for k, v in reply.items() if k != "answers"), "Empty response field")
    if kind == "trial":
        answers = reply["answers"]
        require(isinstance(answers, dict) and set(answers) == set(state["brief"]["cases"])
                and all(map(words, answers.values())), "Answer every trial case by ID")
    if kind == "review":
        require(reply["verdict"] in {"pass", "revise"}, "Expected pass or revise")
    del state["pending"][key]
    state["contributors"].setdefault(key, []).append(reply["actor"].strip().casefold())
    state["done"][key] = {k: v for k, v in reply.items() if k != "ticket"}
    if kind == "review" and reply["verdict"] == "revise":
        correct(state, nodes[key], ancestors, reply["evidence"])


def advance(run, state, reply=None):
    nodes, order, ancestors = plan(state["graph"], state["builtin"])
    done = state["done"]
    pending = state["pending"]
    if state["builtin"] and "candidate" in done:
        skill.verify(run, done["candidate"])
    if reply is not None:
        accept(state, nodes, ancestors, reply)
    while state["status"] != "blocked":
        for key in order:
            node = nodes[key]
            if key in done or key in pending or not set(node["needs"]) <= done.keys():
                continue
            if node["kind"] == "package":
                done[key] = skill.package(run, state["brief"]["name"], done["draft"])
            elif node["kind"] == "validate":
                errors, result = skill.validate(run, done["candidate"], done["draft"])
                if errors:
                    correct(state, node, ancestors, errors)
                    break
                done[key] = result
            else:
                pending[key] = request(state, node, ancestors)
        else:
            state["status"] = "waiting" if pending else "ready-for-approval"
            return


def engine_version():
    sources = [Path(__file__), Path(skill.__file__), skill.GRAPH]
    return hashlib.sha256(b"\0".join(p.read_bytes() for p in sources)).hexdigest()


def execute(args):
    run = Path("work/orchestrator") / args.run
    require(identifier(args.run), "Use a short lowercase hyphenated run ID")
    require(run.resolve() == Path.cwd() / run, "Run path must not traverse links")
    bundle = Path(__file__).resolve().parents[1]
    require(not run.resolve().is_relative_to(bundle) and not bundle.is_relative_to(run.resolve()),
            "Run outside the Orchestrator bundle")
    require(not any(p.name in (".codex", ".agents", "skills") for p in run.resolve().parents),
            "Run in a project outside skill discovery")
    if args.action == "start":
        builtin = not args.graph
        state = start(read(args.brief), read(args.graph or skill.GRAPH), builtin)
        state["engine"] = engine_version()
        run.mkdir(mode=0o700, parents=True, exist_ok=False)
        (run / ".gitignore").write_text("*\n", encoding="utf-8")
    db = run / "ledger.sqlite"
    require(not db.is_symlink() and (args.action == "start" or db.is_file()), "Missing or linked ledger")
    with sqlite3.connect(db, timeout=10) as conn:
        conn.execute("BEGIN IMMEDIATE")
        if args.action == "start":
            conn.execute("CREATE TABLE events (seq INTEGER PRIMARY KEY, time DEFAULT CURRENT_TIMESTAMP, "
                         "action TEXT, reply TEXT, snapshot TEXT)")
        else:
            row = conn.execute("SELECT snapshot FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            require(row, "Empty run ledger")
            state = json.loads(row[0])
            if args.action != "status":
                require(state["engine"] == engine_version(), "Engine changed. Inspect status and start a fresh run")
        reply = read(args.reply) if args.action == "submit" else None
        if args.action == "status":
            if state["builtin"] and "candidate" in state["done"]:
                skill.verify(run, state["done"]["candidate"])
        else:
            before = encode(state)
            if args.action == "assign":
                _, _, ancestors = plan(state["graph"], state["builtin"])
                job = job_for(state, args.ticket, args.actor, ancestors)
                require("assigned" not in job, "Already assigned. Check status before dispatch")
                reply = dict(actor=args.actor, model=args.model, effort=args.effort)
                job["assigned"] = reply
                advance(run, state)
            else:
                advance(run, state, reply)
            if before != encode(state) or args.action == "start":
                conn.execute("INSERT INTO events (action, reply, snapshot) VALUES (?, ?, ?)",
                             (args.action, encode(reply), encode(state)))
        summary = dict(run=str(run), status=state["status"], corrections=state["corrections"],
                       completed=list(state["done"]), pending=state["pending"])
        if state["status"] == "blocked":
            summary.update(blocker=state["blocker"], failure=state["failures"][-1])
        if state["builtin"]:
            summary["candidate"] = state["done"].get("candidate")
        if args.action == "status" or state["status"] == "ready-for-approval":
            summary["results"] = state["done"]
            summary["failures"] = state["failures"]
        if args.action == "status":
            summary["engine_matches"] = state["engine"] == engine_version()
            summary["brief"] = state["brief"]
            summary["history"] = [
                {"seq": seq, "utc": stamp, "action": action, "actor": (json.loads(data) or {}).get("actor")}
                for seq, stamp, action, data in conn.execute("SELECT seq,time,action,reply FROM events ORDER BY seq")
            ]
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("start", "assign", "submit", "resume", "status"):
        cmd = commands.add_parser(action)
        cmd.add_argument("run")
        if action == "start":
            cmd.add_argument("brief", type=Path)
            cmd.add_argument("--graph", type=Path, help="Custom assignment/review graph")
        if action == "submit":
            cmd.add_argument("reply", type=Path)
        if action == "assign":
            cmd.add_argument("ticket")
            cmd.add_argument("actor")
            cmd.add_argument("--model", default="unknown")
            cmd.add_argument("--effort", default="unknown")
    try:
        summary = execute(parser.parse_args())
    except (ValueError, OSError, RuntimeError, sqlite3.Error, TypeError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if summary["status"] == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())
