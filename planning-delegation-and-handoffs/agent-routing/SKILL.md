---
name: agent-routing
description: "Choose and execute a suitable agent workflow for substantial project work: stay in one thread, delegate bounded tasks, or fork an alternative with appropriate context. Use for multi-part implementation, broad investigation, competing approaches, or context-heavy tasks where delegation may help, even when not named. Skip simple edits, quick questions, and work already governed by an explicitly selected orchestration workflow."
---

# Agent Routing

Choose the smallest useful workflow for the current outcome. Keep project judgment, accepted decisions, and integration with the main agent. More agents and more inherited history are options, not measures of quality.

When this skill applies to an execution request, explicitly use subagents for independent, bounded work if the benefit warrants the context preparation, review, and integration effort. This instruction requests delegation only within the existing task and permissions. If the user asks only to assess routing options, plan future work, or create/edit this skill, do not launch workers to carry out the contemplated project. A requested code review or investigation is itself executable work and may use bounded reviewers or investigators. Explicit user limits and higher-priority instructions prevail.

## Assess the actual task

Inspect relevant conversation decisions, project guidance, current files and changes, and existing workers before dispatch. Establish the outcome and checks for completion. Identify which missing context matters; do not scan unrelated projects or assume inherited history contains all project knowledge.

Separate two decisions:

1. **Work arrangement:** one agent, bounded delegated workers, or an alternative conversation branch.
2. **Context arrangement:** inherited available history, a fresh task brief plus source files, or a targeted combination supported by the host.

Inspect the live tool contracts before choosing mechanics. A conversation fork, inherited subagent history, a separate user-facing task, and a Git worktree are different capabilities. Read [host mechanics and sources](references/host-mechanics.md) when dispatching or arranging a fork; refresh official documentation only when a changing product claim or unresolved behavior affects the choice.

## Choose by dependency and verification

| Choice | Prefer when | Reconsider when |
| --- | --- | --- |
| Stay in the main thread | Work is small, tightly coupled, sequential, or mostly depends on decisions still being made here | Independent exploration or verification starts consuming substantial attention/context |
| Fresh-context subagent | A bounded investigation, implementation slice, or independent review can use a precise brief and authoritative files | Important constraints are hard to reconstruct or the brief would omit essential decisions |
| Inherited-context subagent | The assignment depends on nuanced earlier requirements, user corrections, or cross-cutting decisions | History contains substantial irrelevant material, superseded plans, or persuasive reasoning a reviewer should assess independently |
| Alternative conversation fork | Two materially different approaches deserve separate exploration from the same decision point | A focused subagent can answer the uncertainty, or integration/coordination would dominate the benefit |

These are judgment criteria, not benchmark results or a mandatory scoring system. Inheritance does not remove the need for a focused assignment. A fresh reviewer still needs requirements and evidence. An inherited worker may still need to inspect files and retrieve missing facts.

Keep one unresolved decision owner. Use sequential waves when work depends on earlier findings. Prefer deterministic tools for mechanical work. Do not split work solely by job titles, create competing implementations by default, or allocate workers just to fill available slots.

State the choice and its practical reason in one or two sentences before dispatch. Include context mode and any material isolation or capability limit. For substantial/resumable work, keep a small record in an existing project plan or work log: assignment, worker ID, owned paths, base state, dependencies, checks, and acceptance status. Do not create a planning system for a short task.

## Give each worker enough context

Include the following in a compact assignment, even when history is inherited:

- Outcome and the specific question or deliverable it owns.
- Current accepted requirements, corrections, and relevant decisions; mark superseded assumptions.
- Relevant instructions, source paths/links, and the current revision or working state. Point to authoritative project files rather than repeating the whole transcript.
- Owned paths, excluded paths, dependencies, and what it must leave to the main agent.
- Completion checks, permitted tools/actions, and an explicit instruction not to delegate further.
- Return contract: findings or artifact/patch paths, supporting evidence, actual checks and results, uncertainties, and decisions needed from the main agent.

Use existing project requirements/decision files when available. If an important accepted decision exists only in chat, include it in the brief; persist only useful project-local state within the authorized scope. Do not update global memory or impose new project conventions just to route work.

Pass only task-relevant private information. Before inheriting full available history, check whether it would also pass unrelated private context; choose a fresh brief when needed to respect that boundary. A worker receives no additional authority to publish, message others, or change external state.

## Execute and coordinate

Use the smallest useful number of workers within current capacity. Reuse suitable existing workers and avoid duplicate assignments after an uncertain dispatch. Keep the current model/effort defaults unless the user or applicable instructions authorize a choice; inspect supported combinations before overriding them. Do not assume a cheaper model can receive a full-history fork.

Continue useful non-conflicting work while workers run. Give shared-workspace workers disjoint file ownership; keep shared integration files with the main agent. When implementations need conflicting edits, use available isolated checkouts/worktrees, serialize the writes, or have workers return proposals rather than edit. If the user requests actual isolated experiments, use checkouts, authorized independent directory snapshots, or another verified isolation mechanism with the same relevant starting state, including needed uncommitted changes. Verify isolation of relevant runtime data and backing services as well as files. Serialized edits alone do not provide isolation, and proposals do not fulfill an execution request; report a real isolation blocker rather than silently substituting them. Do not silently commit user changes to create a common base.

Treat inherited context as a starting snapshot, not live synchronization. Send later decisions and relevant state changes to affected workers. Resolve stale assumptions before accepting their output. At completion or interruption, identify any worker still running; do not imply it stopped or that monitoring continues after the active turn ends without evidence.

For alternative forks, record the question, common starting point, constraints, completion checks, and how results will return. Do not assume a new conversation has copied the filesystem or that it can report back automatically. Prefer existing coordination tools; if a true fork cannot be created/monitored here, use an inherited-context subagent for a bounded experiment when suitable. Otherwise prepare a concrete fork brief and supported user handoff while continuing independent work. Label the fallback accurately and do not create separate user-owned chats/tasks merely to bypass a tool limit or missing authorization.

## Reintegrate evidence, not just summaries

Inspect returned files, patches, source references, or reproduced behavior before acceptance. Check the combined result where components interact; worker self-report alone is not verification. Resolve conflicting findings against current requirements and evidence rather than counting votes or preferring the worker with more context.

Use a fresh independent reviewer when consequences or interacting changes justify it, supplied with requirements, the actual output, and relevant evidence. Do not require a reviewer for every low-impact edit. If a worker misses the target, clarify the concrete gap once and verify the correction; repeated failure calls for re-scoping or main-agent takeover, not an expanding agent tree.

Report what was actually used (including context mode), what was accepted and integrated, verification performed, and material unresolved limits. Distinguish a proposed fork, a prepared brief, a running branch, and a verified integrated result. Stop routing once the work arrangement is adequate; return attention to completing the user's task.
