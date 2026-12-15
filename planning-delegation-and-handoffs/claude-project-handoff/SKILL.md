---
name: claude-project-handoff
description: Create or refresh a project continuation handoff for Claude Code or Claude chat. Use when asked to hand a project to Claude, prepare Claude context, or write a Claude handoff file; do not use for iCloud project synchronization.
---

# Claude Project Handoff

Create or refresh `CLAUDE_HANDOFF.md` in the selected project's root. Give Claude enough accessible context to resume the user's actual task, preserve accepted decisions, and verify completion. Reviewing or editing this skill does not itself request a project handoff.

## Establish scope and destination

- Use the current project unless the user names another. Read applicable project instructions, README, existing handoffs, relevant private project context, and current working-tree state. Inspect only what is needed for this transfer.
- Record the latest objective, corrections, and task mode: review, plan, implement, or verify. Distinguish explicit user decisions from recommendations and assumptions. A review does not authorize repairs.
- Identify the receiving environment from the request or available evidence: **Claude Code with local access**, **Claude chat with supplied files**, or **unknown**. Do not infer access from a product name alone. If unknown, prepare the common handoff and state what access remains unverified; ask only if the answer materially changes the package.
- For local access, verify source paths and provide a short reading order. For supplied-file use, identify the minimum companion files and whether each is prepared, supplied, or still needed. Paths and Markdown links do not transfer file contents. Include essential context inline when its source will be unavailable.
- Keep temporary task state in the handoff and persistent project rules in their existing instruction files. Explicitly tell Claude to read the handoff; do not assume its filename causes automatic loading. Do not create or modify `CLAUDE.md`, `AGENTS.md`, settings, or skill installations as an incidental part of this task. If automatic instruction loading matters, verify the receiving version and configuration against current documentation instead of hard-coding provider behavior.

## Reconcile evidence and preserve work

Prefer current files and direct observations over older handoffs or memories. A README or prior report is evidence of what was recorded, not proof that its external-status claims remain current.

- Record snapshot date/time with timezone, workspace root, and branch/commit when available. Describe relevant staged, unstaged, and untracked changes. For non-Git projects, say so and identify the inspected files. Do not attribute changes to the user or an agent without evidence; preserve pre-existing changes regardless of authorship.
- Distinguish checks run during handoff preparation from historical results. For consequential checks, include the command, working directory, result, observation date, and revision or relevant dirty-state caveat. Proposed checks belong under suggested verification. Do not relabel old results with the handoff's new date.
- Separate prepared, locally verified, deployed, delivered, and externally confirmed outcomes. Identify what must be rechecked before continuing, especially source-data counts, live deployments, connector access, and active workers. Run only checks useful for preparing the handoff; do not execute a build that rewrites artifacts merely to restate project status.
- Identify canonical inputs and derived outputs. For evidence-heavy work, retain source identifiers, coverage limits, and the distinction between observed facts, extracted or calculated values, allegations, inference, and unknowns.
- Preserve useful context and authored wording when refreshing an existing handoff. Mark superseded status clearly rather than retaining contradictory instructions. Ask only when ambiguous user edits cannot be reconciled safely. Include failed approaches and their causes only when they would prevent repeated work.
- Exclude secrets, credentials, unnecessary personal or workplace details, and bulk conversation history. Do not copy private memory wholesale. Include only task-relevant context appropriate for the intended recipient. Check tracking and ignore status before describing any file as private; a root-level handoff is not inherently private. Flag material omissions and inaccessible evidence without exposing the omitted content.

## Write a concise continuation brief

Lead with the information needed to act. Adapt headings and depth to the project; omit irrelevant sections.

1. **Resume here:** latest objective and mode, next concrete action, observable completion criteria, and a short ordered set of remaining steps. Separate completed work from pending work. Do not invent an active assignment when the user only requests general project context.
2. **Accepted decisions and scope:** preserve consequential decisions and their rationale, approved wording or design references, and conditions that justify revisiting them. Record existing authorization with its exact action, account, destination, and scope where relevant. Do not request the same authorization again, expand it, or imply it overrides the receiving environment's permissions.
3. **Workspace and sources:** snapshot identity, project purpose, key paths, canonical data, relevant changes to preserve, destination access, and the minimum reading or companion-file list.
4. **Working methods to preserve:** carry only the rules from relevant skills or project workflows that affect the next work. State them in plain language, with accessible source references where useful; skill names alone are insufficient. Do not invoke other skills merely to assemble this section.
5. **Evidence and remaining uncertainty:** actual verification, historical results labeled as such, known blockers, failed approaches worth retaining, and facts to recheck.
6. **Opening prompt and return report:** a task-specific prompt plus instructions for reporting changes, actual checks, unresolved issues, and the next restart point.

The objective, constraints, next action, and completion criteria must stand alone without Codex's conversation or memory. Keep detailed evidence in accessible project files and link to it selectively. Prefer relative paths within the project; identify external local paths as environment-dependent. Do not dump the repository tree, every installed skill, full logs, or historical transcripts into the handoff.

## Transfer working methods selectively

Read only the relevant current skill or workflow instructions when their details matter. Examples of what to preserve:

- **Authored sites and writing:** approved copy and examples, audience, existing visual identity, and the boundaries of the requested edit. A new model is not a reason to rewrite accepted material.
- **Interactive exhibits:** the subject being explained, shared state across controls and instruments, meaningful interaction checks, and whether data is live, recorded playback, or simulation.
- **Orchestrated work:** accepted phases, ledger and artifact paths, owned files, worktrees, integration state, remaining independent-review requirements, and last verified worker status. Do not imply workers transferred or stopped; resolve possible concurrent writes before overlapping work. Record execution requirements without dispatching agents during handoff preparation.
- **Research and data:** canonical sources, entity boundaries, row or page provenance, calculation methods, coverage gaps, and required verification.
- **Documentation and transfer:** distinguish public README content, private project context, broader curated context, and any actual file synchronization. Record what synchronization was verified, if any; preparing this document does not perform a sync.

For required tools or skills, distinguish source-side availability from confirmed destination availability, unavailable capability, or unknown access. Preserve outcomes, dependencies, and review requirements without mechanically mapping Codex model names, reasoning settings, tool calls, or authentication into Claude equivalents. Provide an equivalent procedure only when supported; otherwise identify the capability needed and continue independent work where possible. Do not weaken a required check because its tool is unavailable.

## Opening prompt

Adapt this to the actual objective, task mode, accessible files, and next action; replace general references with concrete details where available:

> Read `CLAUDE_HANDOFF.md` and the accessible project instructions it identifies. Reconcile the snapshot with current files before editing. Continue the stated task within its recorded scope, preserving accepted decisions and existing changes. Begin with the next action unless current evidence makes it inappropriate. Ask only about material blockers or missing authorization. Verify against the stated completion criteria and finish with changed files, actual results, unresolved issues, and a clear restart point.

For supplied-file use, name the provided attachments and identify any missing inputs. Do not ask Claude to inspect a local path it cannot access. For context-only handoffs, ask Claude to establish project context and await a task rather than inventing implementation work.

## Verify and deliver

Read the completed handoff for path accuracy, usable reading order, evidence dates, scope consistency, and sensitive content. Check that the next action and completion criteria are concrete, relevant workflow requirements survived, and inaccessible files or tools are identified. Verify what was prepared without claiming that Claude received, loaded, or acted on it.

Report the file path, preparation checks, and material access or evidence limitations. Creating the handoff does not authorize committing, syncing, publishing, emailing, transferring files to another service, or launching Claude. Perform those actions only within separately established authorization.

When revising or evaluating this skill, use [evaluation scenarios](references/evaluation-scenarios.md). Do not load that reference during routine handoff creation.
