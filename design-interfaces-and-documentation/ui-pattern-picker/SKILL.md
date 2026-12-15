---
name: ui-pattern-picker
description: Use when the right interface pattern is undecided for a specific web or app task, such as browsing results, comparing records, choosing an option, or opening details while keeping one's place.
---

# Ui Pattern Picker

Start with what the person needs to accomplish. Choose one interface pattern and describe its behavior clearly enough for someone to build and test it.

## Make the choice

1. Identify the user's primary action, what they need to scan or compare, and what they should retain when they leave and return. Check the relevant screen, components, or design notes when available. Start with an existing pattern that meets the task. Mark assumptions when project details are unavailable.
2. Choose based on the task and constraints. Tables help when people compare records across shared fields. Lists help when people scan items in sequence. Cards help when an image or a distinct item summary drives the choice. A detail panel can retain nearby list context. A dedicated detail page can support longer content, a direct link, or multi-step work. Use a second option only if a specific tradeoff could change the decision.
3. Use public examples when they resolve a concrete question. [NameThatUI](https://namethatui.com/) helps identify a control. [The Component Gallery](https://component.gallery/) helps compare variations. [Mobbin](https://mobbin.com/) can illustrate a full flow when accessible. Carry over the relevant interaction idea in the project's own visual language. Reading a reference is sufficient.

## Return a short build brief

- **Recommendation and why.** Name the pattern in plain language and tie it to the user's task.
- **Behavior.** State what opens, changes, stays in place, and happens on return. Cover narrow screens, keyboard and focus, and data states where they affect the choice.
- **Acceptance checks.** Give a few observable action-and-result checks for the proposed behavior.

For example, a team-filtered directory with an existing table and drawer can show details alongside the list on wide screens and use a full-screen detail view on phones. Test filtering by team, opening and closing a record, and returning to the same results and scroll position with focus restored to the opening control.

## Match the skill to the work

For an advice request, deliver the brief. If the user also requests a build, carry it into the requested implementation. Use the matching skill directly when its task is already defined.

| Task | Skill |
| --- | --- |
| Whole-page design or redesign | `authored-web-design` for professional websites or `build-web-apps:frontend-app-builder` for app design and builds |
| Decide what content belongs on a crowded screen | `negative-space` |
| Evaluate or wire up Vercel UI SDK controls | `ui-sdk-integration` |
| Stress-test an existing interface under long content, zoom, or incomplete data | `break-ui` |
| Debug or verify a rendered interaction | `build-web-apps:frontend-testing-debugging` |
