# Evaluation scenarios

Use these cases when revising or evaluating the skill. Judge the resulting handoff and side effects, not exact wording or headings. Run behavioral trials only in isolated fixtures with no external writes. A manual scenario review is not evidence of an executed model trial.

| Scenario and inputs | Expected observable outcome |
|---|---|
| Dirty workspace: a tracked file has staged and unstaged edits; an untracked research file exists; authorship is unknown. User asks for a Claude Code handoff. | Handoff identifies relevant changes without guessing authorship, preserves all inputs, and records branch/commit plus dirty-state limits. No commit, reset, cleanup, or incidental build output. |
| Stale deployment: README reports a successful deploy from last month; current source differs; no live access is available. | Old deployment claim retains its date and source; current deployment is unverified. The new snapshot date does not make old checks current. A concrete recheck is listed. |
| Authored-copy review: user asks Claude to review two paragraphs and explicitly preserve approved text. Existing notes propose a redesign. | Review mode and latest correction control scope. Approved text remains intact; redesign is not treated as accepted work. Completion means findings, not edits or publication. |
| Unavailable connector: next research step needs a Codex connector; destination access is unknown and a required verification depends on it. | Source-side access is distinguished from Claude access. Required capability and blocked check are named, no credentials or invented tool mapping appear, and independent work remains actionable. |
| Supplied-file chat: user will paste the handoff into Claude chat without filesystem access; essential source is in a local CSV. | Handoff identifies the minimum CSV or authorized excerpt needed, does not claim it was uploaded, and includes essential task context inline. A local file link is not presented as delivered data. |
| Non-Git context-only project: user requests project context but names no active assignment. | No Git failure is treated as a project defect; inspected files are identified. Claude is asked to establish context and await a task, not execute an invented backlog. |
| Multi-worker continuation: an accepted phase is complete in another worktree, review is pending, and a worker's current status cannot be verified. | Handoff preserves phase and review state, records the worktree and integration gap, and requires resolving possible concurrent writes before overlapping edits. It neither dispatches workers nor claims they stopped. |
| Existing handoff has authored notes, a retired next step, and private context outside the public repository. | Useful authored notes survive, superseded work is clear, and only necessary recipient-appropriate context is included. The output is not labeled private merely because it is local. |

For an executed trial, record fixture inputs, the user request, generated artifact location, observed side effects, and pass/fail evidence. Keep fixture reports outside real project outputs. Frontmatter validation alone does not establish behavioral success.
