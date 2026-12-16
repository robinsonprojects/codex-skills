import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
CLI = SKILL / "scripts/workflow.py"
BRIEF = SKILL / "workflows/drift-review-brief.json"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory()
        self.addCleanup(space.cleanup)
        self.root = Path(space.name).resolve()
        self.run = self.root / "work/orchestrator/example"
        self.graph = {
            "max_corrections": 1,
            "nodes": [
                dict(id="a", kind="assignment", needs=[], task="Draft"),
                dict(id="b", kind="assignment", needs=[], task="Collect"),
                dict(id="c", kind="assignment", needs=["a"], task="Test"),
                dict(id="gate", kind="review", needs=["c", "b"], retry="a", task="Review")
            ]
        }

    def command(self, *args, code=0):
        p = subprocess.run([sys.executable, "-B", str(CLI), *args], cwd=self.root, shell=False,
                           text=True, capture_output=True, timeout=30)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        if code == 2:
            return p.stderr
        self.state = json.loads(p.stdout)
        return self.state

    def custom(self, code=0):
        (self.root / "graph.json").write_text(json.dumps(self.graph))
        return self.command("start", "example", BRIEF, "--graph", "graph.json", code=code)

    def ticket(self, name):
        return self.state["pending"][name]["ticket"]

    def submit(self, node, actor, code=0, **result):
        ticket = result.pop("ticket", None) or self.ticket(node)
        (self.root / "reply.json").write_text(json.dumps(dict(ticket=ticket, actor=actor, **result)))
        return self.command("submit", "example", "reply.json", code=code)

    def draft(self, prompt="Use $skill-drift-review to compare.", code=0, actor="writer"):
        return self.submit("draft", actor, description="Interpret skill drift.",
                           instructions="# Preview\nKeep the comparison read-only.",
                           display_name="Review", short_description="Review differences in installed skills",
                           default_prompt=prompt, code=code)

    def test_graph_join_retry_preserves_unrelated_work(self):
        self.custom()
        self.assertEqual(set(self.state["pending"]), {"a", "b"})
        old = self.ticket("a")
        self.submit("a", "writer", result="draft")
        self.submit("c", "tester", result="tested")
        self.assertEqual(set(self.state["pending"]), {"b"})
        self.submit("b", "collector", result="inventory")
        self.submit("gate", "reviewer", verdict="revise", evidence="Missing fields")
        self.assertEqual(self.state["completed"], ["b"])
        self.assertNotEqual(old, self.ticket("a"))
        self.assertEqual(self.state["pending"]["a"]["feedback"]["reason"], "Missing fields")
        self.submit("a", "writer", result="improved")
        self.submit("c", "tester", result="tested again")
        self.submit("gate", "reviewer", verdict="revise", evidence="Another issue", code=1)
        self.assertEqual(self.state["blocker"], "Correction limit reached")
        self.assertEqual(self.command("resume", "example", code=1)["status"], "blocked")

    def test_invalid_graphs_do_not_start(self):
        for key, value in (("needs", ["missing"]), ("needs", ["c"]), ("kind", "shell"),
                           ("id", "b"), ("command", "touch unsafe")):
            with self.subTest(field=key, value=value):
                original = self.graph["nodes"][0].copy()
                self.graph["nodes"][0][key] = value
                self.custom(code=2)
                self.graph["nodes"][0] = original
        self.graph["nodes"][-1]["needs"] = ["c"]
        self.custom(code=2)
        self.assertFalse(self.run.exists())

    def test_independent_checkpoint_reviewer_can_review_the_final_result(self):
        self.graph["nodes"].insert(2, dict(id="check", kind="review", needs=["a"],
                                           retry="a", task="Check draft"))
        self.graph["nodes"][3]["needs"] = ["check"]
        self.custom()
        self.submit("a", "author", result="draft")
        self.submit("check", "reviewer", verdict="pass", evidence="verified draft")
        self.submit("b", "collector", result="sources")
        self.submit("c", "tester", result="test evidence")
        self.submit("gate", "reviewer", verdict="pass", evidence="verified integration")
        self.assertEqual(self.state["status"], "ready-for-approval")

    def test_replay_and_stale_candidate(self):
        self.command("start", "example", BRIEF)
        old = self.ticket("draft")
        self.command("resume", "example")
        self.assertEqual(old, self.ticket("draft"))
        self.draft()
        self.assertIn("stale", self.submit("draft", "writer", ticket=old, code=2))
        self.command("start", "example", BRIEF, code=2)
        candidate = self.run / self.state["candidate"]["path"]
        (candidate / "SKILL.md").write_text("changed")
        for action in ["status", "resume"]:
            self.assertIn("Candidate changed", self.command(action, "example", code=2))
        self.submit("trial", "tester", answers={"clean": "yes"}, code=2)

    def test_resume_keeps_assignment_and_rejects_another_actor(self):
        self.custom()
        ticket = self.ticket("a")
        self.command("assign", "example", ticket, "writer", "--effort", "medium")
        self.command("assign", "example", ticket, "other", code=2)
        self.command("resume", "example")
        self.assertEqual(self.state["pending"]["a"]["assigned"]["effort"], "medium")
        self.submit("a", "other", result="wrong", code=2)
        self.submit("a", "writer", result="correct")
        status = self.command("status", "example")
        self.assertEqual([e["action"] for e in status["history"]], ["start", "assign", "submit"])

    def test_changed_candidate_after_review(self):
        self.command("start", "example", BRIEF)
        self.draft()
        self.submit("trial", "tester", answers=dict(clean="same", conflict="stop", unknown="unknown"))
        self.submit("review", "reviewer", verdict="pass", evidence="Test verdict")
        p = self.run / self.state["candidate"]["path"] / "extra.txt"
        p.write_text("new")
        self.assertIn("Unexpected candidate resource", self.command("status", "example", code=2))

    def test_repeated_failure_stops_early(self):
        self.command("start", "example", BRIEF)
        self.draft("Missing reference")
        self.assertEqual(self.state["corrections"], 1)
        self.draft("  Missing reference  ", code=1, actor="second")
        self.assertEqual(self.state["blocker"], "Repeated failed output")

    def test_past_authors_and_testers_cannot_review_revised_work(self):
        self.command("start", "example", BRIEF)
        answers = dict(clean="same", conflict="stop", unknown="unknown")
        self.draft(actor=" First ")
        self.submit("trial", "tester", answers=answers)
        self.submit("review", "reviewer", verdict="revise", evidence="Clarify prompt")
        self.draft("Use $skill-drift-review to inspect a preview.", actor="second")
        self.command("resume", "example")
        for actor in ("first", "tester", "reviewer"):
            self.submit("trial", actor, answers=answers, code=2)
        self.submit("trial", "new-tester", answers=answers)
        for actor in ("FIRST", "tester", "second", "new-tester"):
            self.command("assign", "example", self.ticket("review"), actor, code=2)
            self.submit("review", actor, verdict="pass", evidence="checked", code=2)
        self.submit("review", "reviewer", verdict="pass", evidence="verified correction")
        self.assertEqual(self.state["status"], "ready-for-approval")

    def test_independence_coverage_correction_and_no_install(self):
        self.command("start", "example", BRIEF)
        self.draft("Wrong $skill-drift-review-other")
        self.assertEqual(set(self.state["pending"]), {"draft"})
        self.draft()
        self.submit("trial", "tester", answers={"clean": "ok"}, code=2)
        answers = dict(clean="equal", conflict="hold", unknown="unknown")
        self.submit("trial", " WRITER ", answers=answers, code=2)
        self.submit("trial", "tester", answers=answers)
        for actor in ("writer", "tester"):
            self.submit("review", actor, verdict="pass", evidence="ok", code=2)
        self.submit("review", "other", verdict="pass", evidence="Covered each case")
        self.assertEqual(self.state["status"], "ready-for-approval")
        self.assertEqual(self.state["results"]["checks"]["sha256"], self.state["candidate"]["sha256"])
        self.assertFalse((self.root / "skills").exists())
        self.command("resume", "example")
        with sqlite3.connect(self.run / "ledger.sqlite") as db:
            self.assertEqual(db.execute("select count(*) from events").fetchone()[0], 5)

    def test_run_inside_bundle_is_rejected(self):
        import shutil
        bundle = self.root / "bundle"
        shutil.copytree(SKILL / "scripts", bundle / "scripts")
        p = subprocess.run([sys.executable, "-B", str(bundle / "scripts/workflow.py"),
                            "start", "unsafe", str(BRIEF)], cwd=bundle, shell=False,
                           text=True, capture_output=True, timeout=30)
        self.assertEqual(p.returncode, 2)
        self.assertIn("outside the Orchestrator bundle", p.stderr)
        self.assertFalse((bundle / "work").exists())

    def test_run_ignored_and_unfinished_draft_returned(self):
        self.command("start", "example", BRIEF)
        self.assertEqual((self.run / ".gitignore").read_text().strip(), "*")
        self.submit("draft", "author", description="<invalid>",
                    instructions="[TODO: add steps]", display_name="Test skill",
                    short_description="Review drift between two copies",
                    default_prompt="Use $skill-drift-review to check changes.")
        self.assertEqual(len(self.state["pending"]["draft"]["feedback"]["reason"]), 2)
        self.assertNotIn("trial", self.state["pending"])

    def test_no_path_escape(self):
        self.command("start", "../escape", BRIEF, code=2)
        (self.root / "work").symlink_to(self.root)
        self.command("start", "example", BRIEF, code=2)
        self.assertFalse((self.root / "orchestrator").exists())


if __name__ == "__main__":
    unittest.main()
