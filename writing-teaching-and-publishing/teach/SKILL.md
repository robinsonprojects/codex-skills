---
name: teach
description: Teach the user a skill or concept through a stateful workspace of short lessons, trusted resources, retrieval practice, references, and learning records. Use when the user asks to learn, study, practice, understand, or build durable mastery of a topic over one or more sessions. Do not implicitly invoke for an ordinary one-off explanation or factual question.
---

# Teach

Build durable learning around the user's mission, current ability, and next achievable challenge.

## Workspace contract

Use the current directory as the teaching workspace. Initialize missing paths only when the user requests a persistent learning engagement; an explicit learning-workspace request is sufficient authorization. For a short lesson, answer inline and skip workspace creation unless asked:

```text
MISSION.md
RESOURCES.md
NOTES.md
lessons/
learning-records/
references/
```

Use the bundled templates:

- `references/MISSION-FORMAT.md`
- `references/RESOURCES-FORMAT.md`
- `references/LEARNING-RECORD-FORMAT.md`
- `references/GLOSSARY-FORMAT.md`

Do not overwrite existing workspace files. Inspect them before deciding what to teach.

## Workflow

1. Read the mission, resources, notes, learning records, and relevant references.
2. If the mission is missing or unclear, ask why the topic matters and what the learner wants to be able to do. Confirm before materially changing an established mission.
3. Determine the learner's zone of proximal development from demonstrated work and records, not assumed expertise.
4. Gather current, high-trust sources when factual accuracy matters. Prefer primary sources and record them in `RESOURCES.md`; do not rely exclusively on parametric knowledge.
5. Create one tightly scoped lesson under `lessons/NNNN-dash-case-name.html`. For inline mode, deliver the lesson in chat instead. It must produce one tangible win, fit working-memory limits, cite sources, and include an immediate feedback loop.
6. Use retrieval practice, spacing, and interleaving when they serve the learning objective. Do not encode answer-length or formatting clues in quizzes.
7. Update reusable references when the lesson creates durable knowledge. Maintain terminology consistently after creating a glossary.
8. Add a learning record only for a non-obvious insight, demonstrated capability, misconception corrected, or meaningful mission change.
9. Verify created HTML structure, links, cited URLs, filenames, numbering, and workspace diffs. Opening a lesson in a GUI requires normal user approval when the environment requires it.

## Lesson requirements

- Clean, readable, printable HTML with restrained styling.
- One clear objective connected to `MISSION.md`.
- Minimal prerequisite knowledge and a short explanation.
- Practice with a tight, useful feedback loop.
- A high-quality primary resource to continue learning.
- Links to relevant local lessons or references.
- An invitation to ask follow-up questions.

## Learning principles

- Knowledge acquisition should reduce unnecessary difficulty.
- Skill acquisition should use desirable difficulty and feedback.
- Fluency is not durable mastery; revisit important material after delay.
- Real-world wisdom requires practice and, when appropriate, engagement with reputable communities. Respect the user's preference not to join communities.

## Output

Report the lesson created, the capability practiced, workspace files changed, verification performed, and the recommended next retrieval or practice interval.
