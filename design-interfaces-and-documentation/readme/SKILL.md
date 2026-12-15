---
name: readme
description: Refresh public project documentation and durable private project context. Use when asked to update a README, public changelog, project context, decisions, preferences within the project, recent-change summary, or durable lessons about a repository.
---

# Readme

Maintain public documentation separately from private model context.

## Default files

- `README.md`: public overview, setup, usage, status, and contributor guidance.
- `CHANGELOG.md`: public release/change history when the project uses one.
- `.codex/context/project.md`: private goals, architecture, priorities, constraints, and pitfalls.
- `.codex/context/decisions.md`: private decisions with rationale and tradeoffs.
- `.codex/context/preferences.md`: explicit or strongly evidenced durable user preferences.
- `.codex/context/worklog.md`: private dated experiments, fixes, regressions, and lessons that do not belong in a public changelog.

## Workflow

1. Read existing public docs and `.codex/context/` files. Inspect repository structure, status, diffs, recent commits, and remote when available.
2. Before creating private context, check `.gitignore`, `git ls-files .codex`, and repository policy files. Ensure `.codex/context/` is ignored.
3. If any private context path is already tracked, do not write sensitive content or attempt to untrack it without explicit approval. Report the tracked-path limitation and continue safe documentation or non-sensitive work in other authorized paths; do not block unrelated work.
4. Update `README.md` conservatively for a human arriving cold. Do not place model memory, personal preferences, secrets, or internal reasoning in it.
5. Update a public `CHANGELOG.md` only when the project already uses one or the user requests public change history. Put private experiments and lessons in `.codex/context/worklog.md`.
6. Update private context with durable facts only. Preserve history, date decisions, mark uncertainty, and avoid duplicating the same fact across files.
7. Never store credentials, secrets, unnecessary personal data, raw chats, or sensitive business material.
8. Verify ignored/untracked status, inspect diffs, validate links/commands where practical, and summarize public versus private changes separately.

## Safety invariant

`.gitignore` does not protect files already tracked. Never describe a file as private until `git ls-files` confirms it is untracked and ignore checks confirm its path is excluded.

## Context routing

This skill maintains repository documentation and project context. Use checkpoint for explicitly requested global curated context. Corrections to Codex-generated memories follow the environment's supported memory mechanism; never edit generated memory files as a README task. Do not create every default context file for a narrow documentation change.

When an authorized update includes durable design preferences, read [design-preferences.md](references/design-preferences.md). Retain attributable user choices and their actual reasons at the narrowest useful scope; reuse existing context rather than adding a competing preference system.
