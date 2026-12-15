# Authoring and filing Agent Builder skills

## Pick the scope

A reusable add-on supplies a capability that can be attached to several existing agents. Give it one decision or workflow, a clear trigger, and a defined output. Avoid embedding whole agent instructions, team settings, private sources, or agent-specific permissions. Tie a proposed companion instruction only to the skill's activation when helpful. People upload a package separately in each agent.

- **New skill.** Use the requested deliverable to choose the smallest workable contract. Bundle scripts, format references, reusable templates, and examples when they make the result repeatable. Give a realistic benchmark and expected output. Use the user's own inputs for requirements and synthetic or approved public content for distributable fixtures.
- **Repackage or improve.** Start from the owning project source or inspect the supplied ZIP read-only. Keep user wording and existing behavior where outside scope. Verify that all relative resource references resolve within the package and that examples exercise both a representative path and the specific issue being addressed.
- **Review only.** Run the package checks and read-only review. Keep findings tied to the exact ZIP and respect the requested scope before taking any filing action.

Copilot skill scripts run with sandbox tools already installed. Check Microsoft Learn when compatibility matters. Prefer local inputs and deterministic scripts. The browser runner and downloaded HTML are separate execution surfaces. Inspect generated HTML and Office output for hidden source fields, metadata, and outbound behavior. Network access or credentials in an agent's other capabilities do not make them available to a skill script.

## Package and test

Place `SKILL.md` at ZIP root. Its YAML frontmatter contains a lowercase hyphenated `name` and a `description` that identifies the outcome and when to use it. Keep the instructions under 20,000 characters. Agent Builder currently documents 50 MB per ZIP, 25 MB per resource, up to three path components in the uploader, including the filename, eight skills per agent and 350 total files across an agent's skills. Count `samples/rules/example.md` as three components. A path such as `examples/demo/rules/example.md` has four and can be rejected. The local builder validates a single ZIP's structure. Use actual attached-skill counts only when known. Review the uploader and module list rather than assuming any locally installed tool exists in Copilot. [Agent Builder upload](https://learn.microsoft.com/en-us/plugins/agent-builder-add-skills) · [Agent-scoped limits and tools](https://learn.microsoft.com/en-us/plugins/declarative-agent-skills)

When practical, keep the editable source in its existing project or create `outputs/copilot-agent-builder/YYYY-MM-DD-<skill-name>/source/<skill-name>/` for a new project-independent add-on. Keep a copy of the verified ZIP and the security review beside the editable source. Do not put scan reports, staging files, or local-only tooling in the distributable ZIP.

## File in the library

Use the local library path supplied by the user. Select an existing directory with a README.md index and one of the category subfolders below. If none exists, keep the reviewed ZIP in staging until the user requests library setup. Store source, review records and private staging outside the library. Never upload or share a file as part of local filing.

| Category | Common uses |
|---|---|
| HTML and UI | Browser dashboards, SharePoint HTML, charts, controls, data exploration |
| Evidence and Maps | Evidence review, ontologies, map and relationship views |
| Interactive Slides | Presentation experiences built as interactive HTML or a bridge into PowerPoint |
| Agent Authoring | Skills development, agent instructions, design, and validation |
| Office and Data | Word, Excel, standard PowerPoint, and data preparation or reconciliation |

After a successful `file`, add a row under the relevant existing section of `README.md` with the name, ZIP link, and one practical use. Avoid duplicate entries. Verify the ZIP and index links.

For a requested replacement, obtain the same passed candidate by filing it to a scratch library with the same category and index marker. Preserve the old ZIP in the release folder outside the shareable library and verify it. Review the old and new paths, then replace only the named library file in place, atomically where possible. Recheck the installed file's digest against the reviewed candidate. An ordinary packaging request where an existing different ZIP happens to share a name is not authorization to replace it.
