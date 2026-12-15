---
name: luna-delegate
description: Plan and execute phased project work using Luna implementation subagents first, necessary Luna task teams, execution reviews, and an independent final reviewer. Higher models are allowed only for justified review assignments. Use when the user invokes this skill or asks to offload work to additional Luna tasks.
---

# Luna Delegate

Use this workflow for explicitly requested Luna implementation. The current chat coordinates. Keep its settings unchanged. Before dispatch, verify the host supports subagents and exposes an authorized Luna route with the required tools. Only create separate chats when explicitly requested.

**Portable planning mode.** For a plan, a host without delegation or an unavailable Luna route, provide a dependency-ordered plan with ownership, acceptance checks and a review handoff. Do not launch workers, claim completed reviews or silently substitute another implementation model. If execution was requested, identify the blocked step and complete independently authorized preparation. Only the user’s execution request can authorize dispatch.

## Review and choose the work

Read the current conversation, applicable project instructions, README, relevant files, and working-tree state. Identify the actual project root, unfinished objective, user changes, dependencies, and acceptance criteria. Inspect existing related tasks and any previous delegation ledger before creating duplicates.

Choose the smallest number of independent, worthwhile assignments. Zero implementation workers is valid; independent final review still applies during execution. Six is an example, not a default or a cap. Weigh useful parallel progress against context preparation, review cost, dependencies, shared-file contention, and account limits. Group tiny related items; stage dependent work in waves. Do not equate the in-task agent slot limit with separate-task concurrency or promise all tasks will run simultaneously.

Retain ambiguous requirements, architecture decisions, tightly coupled edits, high-stakes judgments, and final integration in the coordinating task. Good candidates include bounded extraction, source gathering, inventories, focused implementation with clear interfaces, test investigation, and drafts with explicit acceptance criteria. These are routing heuristics, not guarantees of model performance.

Briefly state the count, assignments, reasoning levels, and output locations, then proceed when delegation is authorized. If zero implementation workers is useful, continue locally and retain the final-review gate.

## Plan and execute

An execution invocation of this skill means plan first, then carry the authorized work through implementation, review, correction, and final acceptance. Do not stop after creating a plan or dispatching workers. Support these modes:

- **Plan only:** Inspect the project and present or save the plan without dispatching workers, including reviewers, or implementing changes.
- **Execute the plan:** Load the existing plan and latest user decisions, reconcile saved statuses with actual files and workers, and resume unfinished work without repeating accepted phases.
- **Delegate / plan and execute:** Create the phased plan, then proceed through authorized work without a redundant approval gate.

Before dispatch, create a project-specific phase table listing phase ID, objective, deliverables and output paths, dependencies, worker type, assigned model and effort, reviewer model and effort, completion checks, and status. Keep the current coordinator and distinguish suggested settings from observed settings. Worker settings remain individually selected. Include an independent final-review phase for the integrated result.

Choose phases from the actual work, not a mandatory sequence or worker count. Independent phases can proceed concurrently; dependent phases wait for prerequisite implementation and review checks. A trivial job can combine its execution checkpoint and final review into one independent review.

For substantial or resumable work, maintain `master-plan.md` beside the root-owned run ledger under `<project-root>/work/luna-delegate/<run-id>/`, or reuse established project planning files. Track phase ownership and child manifests, actual dispatched settings, findings, fixes, and remaining work. Record reasons for material plan changes. A passed review of a sample does not establish complete research coverage: retain requested versus searched coverage and label unfinished scope partial or blocked unless the user accepts a narrower objective.

## Choose a supported delegation route

Use in-chat subagents for concrete, bounded work that can run independently while the coordinator makes useful progress. Inspect the live agent limit and existing agents before dispatch. A four-slot environment permits the coordinator plus three concurrent subagents; this is an example, not a hard-coded limit. Reuse workers or stage assignments in waves when appropriate. Do not assume an idle or interrupted agent frees a slot.

Use a separate Luna task when an assignment needs an isolated worktree, its own substantial conversation and handoff, or continued independent execution that the current subagent lifecycle cannot support. If limited subagent capacity would materially obstruct useful independent work and waves are unsuitable, a separate task may be justified; do not create tasks merely to fill an arbitrary worker count or evade an enforced limit. State the concrete reason for each separate task. Respect the task tool's requirement for explicit user intent to create tasks; invocation of this execution workflow includes that intent for necessary tasks, but assessment-only and automatic discovery do not.

## Allow bounded nested delegation and additional task teams

Workers may spawn additional Luna subagents when a concrete part of their assignment benefits from independent parallel work and they can continue useful work themselves. This skill explicitly authorizes such nested delegation during execution. Descendants inherit the Luna-only model restriction, scope, file ownership rules, and verification requirements. They do not inherit permission to broaden the project or perform additional external actions.

When more useful independent work needs capacity than the current agent tree can support, create a separate Luna task to own a bounded workstream and spawn its own Luna subagents if that task's environment exposes the capability. Workers may create such tasks within the creation allowance assigned by their parent. The root may also create them directly. This is an authorized multi-task work arrangement, not a promise of additional concurrency: inspect limits in each environment, respect account and platform restrictions, and never assume a new task guarantees fresh slots or bypasses an enforced limit. Prefer reusing workers or waves when those are sufficient.

Before dispatch, the root chooses a finite run-level allowance for new tasks, total worker creations, and delegation depth based on the actual work. There is no fixed team size or mandatory hierarchy. Partition that allowance among parents; descendants receive only a slice of their parent's remaining allowance. Count supervisors as workers and replacements as new creations. Parents must not independently grant overlapping portions of the same quota. The root may revise allowances when newly discovered work within scope justifies it, recording the reason without asking the user again unless a user-imposed limit or authorization boundary would change.

Each parent owns monitoring and acceptance of its direct children. Before spawning, specify the child's bounded outcome, disjoint edit paths, model/effort, acceptance checks, allowed further delegation, and remaining quota. After spawning, report actual child IDs, parent IDs, task hosts, assigned paths, and statuses upward. Keep child manifests in parent-owned files; only the root updates the central ledger. Do not let multiple parents assign the same deliverable or control the same worker.

New separate-task prompts must explicitly request creation of their assigned Luna subagents when useful, include this delegation protocol, and provide all relevant project context. A new task does not inherit this conversation or this skill automatically. If it cannot create agents, it should execute its bounded assignment itself or report the capability limit rather than silently switch models or create more tasks without allowance.

Use the appropriate communication tools for each boundary. Subagent IDs are not task IDs. The root monitors separate task owners with task tools; those task owners monitor their own subagents. Do not assume cross-task access to a different agent tree. A parent must review and integrate its children's results before reporting its own assignment complete, and must report any unfinished descendants. On cancellation or reassignment, propagate the instruction down the hierarchy and verify writing has stopped before overlapping replacement work.

The root remains responsible for the whole result, including work created by descendants. Reconcile every child manifest and pending task setup before final completion. Preserve created-task IDs and expose the required task links/directives at the level where tasks are created. No parent may finish merely after dispatching its children or leave their status untracked.

## Calibrate Luna

Check live model identifiers and reasoning controls. Inherit verified Luna settings or select an explicitly available Luna route. Verify permissions and tool access independently for each worker.

Use available host actions for each step. Tool names below are examples. Omit unsupported effort fields and record the host default.

Match effort to the work and use only supported levels.

| Effort | Suitable starting point |
| --- | --- |
| low | Explicit extraction, formatting, inventories, simple mechanical changes |
| medium | Bounded implementation, source comparison, drafting, routine tests |
| high | Localized debugging or synthesis with several interacting constraints |
| xhigh or max | A justified difficult but still bounded assignment; consider keeping it here instead |

Higher effort does not fix missing evidence, ambiguous scope, missing access, or an unsuitable assignment. If progress stalls, diagnose the cause; narrow the assignment, provide evidence, or increase supported effort for a follow-up. After one unsuccessful corrective follow-up, reassess the assignment and available Luna routes before retrying. Do not substitute another model for implementation. Higher-model review is permitted only under the review protocol. Further delegation follows the bounded expansion rules above.

## Assign folders and context

In-chat subagents share the current workspace; give them exclusive paths and do not create a worktree by assumption. For user-requested separate chats, call `list_projects` before selecting a saved project. Use its actual project ID and Git status. Default Git projects to worktrees and non-Git projects to local, following the current tool contract. Honor an explicit request to work directly in the saved project.

A worktree is a different directory: record both the execution location and the final destination in the original project. Workers save edits in their assigned worktree; the coordinator reviews and brings accepted changes into the original project. If work depends on uncommitted current files, supply a permitted snapshot or explicit context instead of assuming the default worktree contains them. Use a particular starting state only when user-authorized under the tool contract.

For shared local execution, give each worker exclusive files or a subfolder such as `<project-root>/work/luna-delegate/<run-id>/<assignment>/`. Use established project output conventions for final artifacts. Let only the coordinator edit shared integration files. Never direct several tasks to overwrite the same file or modify a shared Git index concurrently.

If the user requests a separate chat and the current folder is not a saved project, a projectless task may be used with explicit absolute input and output paths. Verify it can access them. If access is unavailable, preserve outputs in its accessible workspace and report the needed transfer; do not claim they are already in the project.

Each worker needs a self-contained assignment. Separate tasks do not inherit this conversation, and model-overridden subagents must receive enough explicit context for their limited or empty history. Include:

- The overall objective and this task's bounded outcome.
- Relevant decisions, exact inputs, applicable instructions, and dependency versions or snapshots.
- Allowed edit paths, excluded shared files, execution location, and final destination.
- Acceptance criteria and meaningful validation commands or source requirements.
- A requirement to save artifacts and return absolute paths, checks performed, unresolved issues, and any worktree or patch information needed for integration.
- A direction to report blockers and avoid inventing facts, plus the worker's explicit subdelegation allowance, remaining creation quota, depth allowance, owned paths, and parent reporting channel. Convey only external-action authorization actually granted for this assignment.

## Required execution reviewers and independent final review

Assign an independent reviewer to completed implementation tasks or coherent batches before dependent phases accept the outputs. Review stable artifacts while unrelated implementation continues. Reuse independent reviewers for related batches and record exactly which outputs each review covers. Reviewers count toward the run's creation allowance and live capacity; reserve capacity or use waves instead of overcommitting the team.

Require an independent final reviewer of the combined deliverable before declaring completion. Reviewer independence means a distinct agent that did not author or materially fix the artifacts being reviewed. The same model may implement and review through separate agents. A parent that edited or integrated implementation does not satisfy independence by reviewing its own work. An earlier checkpoint reviewer may perform the final review if still independent, but must inspect the final integrated revision.

Use this review routing as an adjustable starting point:

| Scope | Reviewer | Effort |
| --- | --- | --- |
| Narrow format, completeness, schema, or mechanical checks | Luna | low or medium |
| Bounded substantive checks and routine integrated outputs | Luna | high or max when justified |
| Visual or browser review and bounded implementation concerns beyond a reliable Luna check | Authorized visual reviewer, review-only | medium or high |
| Complex integrated behavior, consequential conclusions, ambiguous evidence, or repeated unresolved review failures | Authorized integration reviewer, review-only | high, adjusted to the supported settings and need |

Prefer Luna when it can reliably evaluate the acceptance criteria. For narrow low-impact work, Luna may be the final reviewer; for complex or consequential work, select a permitted stronger reviewer as justified above. The root records why a higher model is needed and its actual model/effort. Do not assume more reasoning compensates for inadequate evidence or makes Luna equivalent to a stronger reviewer. Honor any later explicit all-Luna restriction and report unresolved review limitations instead of silently switching models.

Only the root may dispatch higher-model reviewers or explicitly assign a specific such review to a parent. Ordinary nested delegation remains Luna-only. Higher-model reviewers may inspect files, execute safe checks, and save findings, but must not implement fixes, create descendants, or take over project coordination. Return corrections to Luna implementers. This prevents the review exception from turning into unrestricted mixed-model execution.

Use supported subagent tools for bounded reviews while useful coordinator work continues. A substantial independent review may use a separate task when justified and explicitly requested as a separate chat. For these review-only calls, use the authorized reviewer selected for the assignment. Inspect live schemas for supported model IDs and effort values, and preserve the required limited/empty history when overriding subagent settings. Do not silently substitute an unavailable reviewer model.

Provide objective, user constraints, acceptance criteria, exact artifact revision or snapshot, source inputs, and validation evidence. Require independent artifact inspection and findings with severity, file/line or source references, reproduction evidence where applicable, and limitations. Do not supply a desired verdict. Reviewers write only their own reports; one assigned controller routes corrections to the implementer.

Record reviewer ID, parent ID, actual model/effort, reviewed revision or file hashes, scope, verdict, findings, disposition, and recheck results. Material findings require correction and independent re-review. A pass applies only to the inspected version; later changes require focused re-review of affected areas, not automatic reuse of the old verdict.

The final reviewer checks the whole master plan, combined behavior, interfaces, regressions, source accuracy, coverage limits, output locations, and unresolved findings. Review prepared artifacts before any authorized deployment and inspect runtime evidence afterward when that is part of the objective. Review does not itself authorize publication or external actions.

If no independent reviewer can run, complete unaffected preparation and mark review pending; coordinator self-review is not a substitute. Record any explicit user waiver. Do not declare full completion while material findings, unreviewed required outputs, or unfinished descendants remain. Report minor deferred findings and their rationale. The root retains final acceptance responsibility and reports the final reviewer, reviewed version, verdict, and validation limits.

## Dispatch, follow, and integrate

For subagents inheriting verified Luna settings, omit model and effort overrides. When selecting a supported Luna override, call `spawn_agent` with the supported model and effort fields and `fork_turns="none"` or another context mode the tool explicitly supports for overrides. Use `send_message` for running-worker corrections, `followup_task` for idle workers, and agent status/messages plus bounded `wait_agent` calls to follow progress. If changing subagent effort in place is unsupported, collect its work and stop overlapping writes before a Luna replacement. A coordinator may take over a Luna-locked implementation assignment only when it is running on verified Luna settings, or when the user expressly relaxes the model requirement.

For necessary separate chats explicitly requested by the user, use `create_thread` with the explicit Luna model and chosen `thinking` level. Record dispatch results in a coordinator-owned ledger under `<project-root>/work/luna-delegate/<run-id>/`, or an existing equivalent. Track worker type, task title or agent name, ID, parent ID, remaining delegation allowance, host when applicable, model/effort, owned paths, dependency, final destination, status, and verification. Preserve pending client IDs as pending; resolve an actual thread ID before tools requiring it. After ambiguous creation results, inspect existing tasks before retrying.

Emit the app-required created-task directives only for successful separate-task creations in the final response. Keep queued setup distinct from running or completed work.

Continue useful coordination work. For separate tasks, explicitly follow dispatches with `wait_threads`, batching within its current limit and retaining cursors. Use bounded waits that allow progress updates. Read task details when an actionable result or blocker needs investigation. Use `send_message_to_thread` for corrections and supported effort changes; keep the requested model. Reuse relevant existing tasks rather than creating duplicates.

Inspect saved files and evidence yourself. A worker's completion message is not verification. Resolve conflicts without overwriting user changes, integrate accepted results, and run appropriate combined checks. The objective is completed project work, not merely successful dispatch.

If the user stops coordination or a blocker prevents completion, leave the ledger with exact states, paths, and the next action. Do not imply monitoring continues after the active turn ends unless a user-authorized automation actually exists. Do not automatically archive user-owned tasks.

Report the integrated result, validation, file locations, and any outstanding tasks or limits. Distinguish created, saved, reviewed, integrated, and externally confirmed outcomes.
