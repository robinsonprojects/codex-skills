---
name: deck-prompt
description: Create a project-local Deck Engine `deck-prompt.md` agent/workflow file from the reusable single-source deck outline workflow that writes only `deckoutlineprompts.md`. Use when the user asks to create, save, generate, install, or refresh a deck prompt, deck-prompt.md, single-source deck outline workflow, Content-to-Deck workflow, or Deck Engine project prompt in the current project.
---

# Deck Prompt

## Overview

Create a `deck-prompt.md` file in the project Codex is currently working in. The file should contain the Deck Engine single-source Content-to-Deck workflow, adapted only when the target project needs different relative paths. The **workflow described by the generated file** should write only `Deck_Projects/[project_name]/deckoutlineprompts.md`; this skill itself necessarily writes `deck-prompt.md`.

## Workflow

1. Treat the current workspace or user-specified project directory as the target project.
2. Read `references/deck-prompt-workflow.md` from this skill.
   - Treat that file as canonical. Before replacing an existing `deck-prompt.md`, compare its workflow structure with the reference and report meaningful drift or user-specific additions.
3. Write a file named `deck-prompt.md` at the target project root unless the user specifies another location.
4. Preserve the source workflow structure and goals:
   - Collect a source URL or raw text.
   - Determine a short snake_case project name.
   - Keep source identity and topic configuration in memory; include provenance in the outline output.
   - Create the `Deck_Projects/[project_name]/` directory.
   - Use fetched or provided source content in memory.
   - Analyze persona, narrative arc, and slide requirements in memory.
   - Generate `deckoutlineprompts.md` under 5000 characters.
   - Do not create `source_content.txt` or `notebookprompt.md`.
5. Keep the generated `deck-prompt.md` project-local. Do not write it inside this skill folder unless the user explicitly asks to update the skill itself.

## Adaptation Rules

- If the target project already has `.agent/skills/content_to_deck/`, keep the workflow paths relative to that structure.
- If the target project uses `.agent/workflows/` or another agent directory layout, adjust only the path references needed for the workflow to be runnable.
- If `deck-prompt.md` already exists, inspect it before overwriting. Preserve user-specific additions unless the user asks for a fresh replacement.
- If required Deck Engine protocol files are absent, still create `deck-prompt.md`, but mention the missing paths in the response.

## Reference

Use `references/deck-prompt-workflow.md` as the canonical source workflow.
