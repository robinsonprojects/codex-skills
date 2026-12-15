# Host mechanics and source notes

Documentation checked 2026-11-06. The live host's tool schema and higher-priority instructions control execution; do not transplant parameter names or availability into another client without checking them.

## Discovery and permission to delegate

Codex initially sees skill names/descriptions and loads a selected SKILL.md. It can select a skill implicitly from a matching description. `agents/openai.yaml` supports `policy.allow_implicit_invocation` (default true). Eligibility does not guarantee selection or provide a background watcher. A large skill catalog can shorten or omit descriptions. Do not edit global configuration or AGENTS.md to force selection without a request to do so.

Official guidance says Codex can delegate after a direct request or an applicable project/skill instruction. This skill explicitly requests bounded delegation when its execution criteria are met. It does not authorize carrying out a contemplated project when the user only asks about routing options, planning, or authoring a skill. A requested review or investigation is executable work. The skill cannot override a prohibition or grant external-action permission.

Sources:
- [Build skills: selection, discovery, and invocation policy](https://learn.chatgpt.com/docs/build-skills)
- [Subagents: triggering and coordination](https://learn.chatgpt.com/docs/agent-configuration/subagents)

## Inherited context versus a fresh brief

In the authoring host, `collaboration.spawn_agent` exposes `fork_turns: "all" | "none"`; omitted/`"all"` inherits surrounding history and the parent's model/effort. That host forbids model/effort overrides on full-history forks. `"none"` requires a self-contained brief and permits supported overrides when authorized. These are host-observed tool contracts, not a promise about every Codex client. If the live schema differs, follow it; never send a guessed parameter.

Inherited history means context available to the parent at that point. It does not establish access to every historical message, restore material lost through earlier summarization, copy hidden reasoning, or include files the parent never inspected. Fresh-context workers can inspect authorized source files directly. Both modes need current requirements and a specific assignment.

## Conversation forks and filesystem isolation

The documented app-server `thread/fork` copies stored thread history to a new thread. CLI `/fork` creates a separate chat and may offer a checkout choice. Neither documentation establishes that an arbitrary tool-enabled assistant can invoke that UI command, monitor the branch, or merge results automatically. Use a native fork only when the current host actually exposes a suitable authorized control. Do not build an app-server integration, launch an interactive CLI, or manipulate chat storage merely to simulate a missing tool.

Shared-workspace subagents may see each other's file edits immediately while their conversation contexts remain separate. Worktrees isolate files, not project understanding. A worktree based on a commit may omit uncommitted changes. Inspect the starting state and arrange the needed authorized inputs before assigning work; do not assume a chat fork implies a worktree or a worktree is a complete current project snapshot.

Sources:
- [App-server: thread/fork](https://learn.chatgpt.com/docs/app-server#api-overview)
- [CLI: fork the current chat](https://learn.chatgpt.com/docs/developer-commands#fork-the-current-chat-with-fork)
- [Subagents: parallel work and coordination limits](https://learn.chatgpt.com/docs/agent-configuration/subagents)
