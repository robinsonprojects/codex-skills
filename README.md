# Codex skills

Choose from skills for planning, design, teaching, research and software development. Each folder contains the instructions for one skill plus any templates, scripts, examples or other files it needs.

[Download the AI & Developer Resource Library (Excel)](https://raw.githubusercontent.com/robinsonprojects/codex-skills/main/resources/AI%20%26%20Developer%20Resource%20Library.xlsx) to browse 340 tools, tutorials, datasets and research sources across 11 categories. Inclusion does not imply endorsement or security review. Check each tool’s permissions, privacy practices and license before using it.

## Getting started

1. Find a skill below and open its instructions. Check its tools and data requirements. For example, `break-ui` helps test a layout, while `ui-pattern-picker` helps choose one.
2. Review the complete skill folder, especially any scripts, before using it. Follow your environment’s skill import and security procedures. Keep all files inside the chosen folder together. The five category folders organize the catalog.
3. Once the skill is available in your environment, invoke it by name with a specific goal and the inputs it should use. For example, “Use `$brainstorm` to suggest three ways to test this idea with five people in a week.”

Use fictional or approved examples for initial tests. Keep private inputs, generated reports, local settings and credentials outside this collection. Installing a skill grants no account access or permission to send, publish, modify online content or accept terms.

## Choosing related skills

- **Independent use.** Most skills work individually. The three security shortcuts require `security-scanner`.
- **Local tools.** Check each skill for requirements. For the Python helpers, Python 3.11 or newer is a useful starting point. Some workflows need additional tools such as FFmpeg, Pillow, Ruby, Node.js or a browser. The guarded importer and Copilot ZIP builder require a separate trusted SkillSpector 2.13.6 installation.
- **Host features.** Some tasks need web, image or delegation tools. Planning can proceed without workers. Luna execution requires an available Luna route. For file transfers, review the full preview, including hidden and ignored files, before applying changes.
- **Scope.** Stageshow includes generic demo symbols. Supply permitted artwork when a real product identity matters.

## Directory

### Planning, delegation and handoffs (11)

- [agent-routing](planning-delegation-and-handoffs/agent-routing/SKILL.md) — Choose an agent and execution environment for a task.
- [brainstorm](planning-delegation-and-handoffs/brainstorm/SKILL.md) — Develop ideas in conversation and choose a practical experiment.
- [checkpoint](planning-delegation-and-handoffs/checkpoint/SKILL.md) — Save a decision privately or review a requested window of Codex activity.
- [claude-project-handoff](planning-delegation-and-handoffs/claude-project-handoff/SKILL.md) — Prepare a continuation brief for Claude Code or Claude chat.
- [discernment](planning-delegation-and-handoffs/discernment/SKILL.md) — Test assumptions and identify a better way to reach a goal.
- [handoff](planning-delegation-and-handoffs/handoff/SKILL.md) — Preview and verify a full project copy to an explicit destination.
- [luna-delegate](planning-delegation-and-handoffs/luna-delegate/SKILL.md) — Plan Luna-specific work and delegate it on hosts with compatible workers.
- [orchestrator](planning-delegation-and-handoffs/orchestrator/SKILL.md) — Plan phased work, resume [local workflows](planning-delegation-and-handoffs/orchestrator/references/workflows.md) and independently review results. Orchestrator 2.0 includes a skill development example.
- [recommend](planning-delegation-and-handoffs/recommend/SKILL.md) — Turn a software idea into a prompt for a builder.
- [skill-discovery](planning-delegation-and-handoffs/skill-discovery/SKILL.md) — Identify recurring work worth turning into a skill and check for simpler alternatives.
- [task-integrity](planning-delegation-and-handoffs/task-integrity/SKILL.md) — Track the original request, evidence and completion checks through handoffs.

### Design, interfaces and documentation (15)

- [anatomy](design-interfaces-and-documentation/anatomy/SKILL.md) — Illustrate how an object fits together with an isometric SVG.
- [animation-performance](design-interfaces-and-documentation/animation-performance/SKILL.md) — Diagnose stutter and dropped frames in web animation.
- [authored-web-design](design-interfaces-and-documentation/authored-web-design/SKILL.md) — Design and implement a website around its content and audience.
- [break-ui](design-interfaces-and-documentation/break-ui/SKILL.md) — Stress-test interfaces with awkward inputs and edge cases.
- [create-design-md](design-interfaces-and-documentation/create-design-md/SKILL.md) — Document a product’s visual conventions in DESIGN.md and validate its structure.
- [deck-prompt](design-interfaces-and-documentation/deck-prompt/SKILL.md) — Prepare a project-specific prompt for Deck Engine.
- [game-polish](design-interfaces-and-documentation/game-polish/SKILL.md) — Translate how a game should look and feel into specific techniques and playtest checks.
- [infographic](design-interfaces-and-documentation/infographic/SKILL.md) — Turn source material into an infographic or visual explainer.
- [instrument-dashboard](design-interfaces-and-documentation/instrument-dashboard/SKILL.md) — Build interactive dashboards with instrument-style controls and displays.
- [negative-space](design-interfaces-and-documentation/negative-space/SKILL.md) — Decide when open space or silence serves a composition.
- [readme](design-interfaces-and-documentation/readme/SKILL.md) — Maintain project documentation and private project context.
- [stageshow](design-interfaces-and-documentation/stageshow/SKILL.md) — Create staged product interfaces with a React kit and illustrative symbols.
- [typography](design-interfaces-and-documentation/typography/SKILL.md) — Shape how text reads, feels, and guides the eye.
- [ui-pattern-picker](design-interfaces-and-documentation/ui-pattern-picker/SKILL.md) — Choose an interface pattern for a specific task and define how to test it.
- [ui-sdk-integration](design-interfaces-and-documentation/ui-sdk-integration/SKILL.md) — Evaluate and integrate Vercel UI SDK components.

### Writing, teaching and publishing (5)

- [redbubble-dog-art-pipeline](writing-teaching-and-publishing/redbubble-dog-art-pipeline/SKILL.md) — Prepare dog artwork, product recommendations and draft listing text locally.
- [redbubble-quality-audit](writing-teaching-and-publishing/redbubble-quality-audit/SKILL.md) — Inspect existing Redbubble placements and verify requested corrections.
- [teach](writing-teaching-and-publishing/teach/SKILL.md) — Explain a concept with a short lesson, practice and feedback.
- [walkthrough-to-training](writing-teaching-and-publishing/walkthrough-to-training/SKILL.md) — Turn recorded demonstrations into illustrated job aids, track evidence and find missing screenshots.
- [write-like-me](writing-teaching-and-publishing/write-like-me/SKILL.md) — Adapt a draft to the author’s voice using samples they choose to share.

### Research and evidence (6)

- [corporate-intelligence](research-and-evidence/corporate-intelligence/SKILL.md) — Trace companies, ownership, and business relationships.
- [domain-recon](research-and-evidence/domain-recon/SKILL.md) — Research domains and internet infrastructure using passive sources.
- [network-analysis](research-and-evidence/network-analysis/SKILL.md) — Map relationships with source evidence for each connection.
- [news-to-investment](research-and-evidence/news-to-investment/SKILL.md) — Trace a news event into investment research questions and compare evidence.
- [ontology](research-and-evidence/ontology/SKILL.md) — Build and explore project knowledge graphs with evidence, revision history and conflict checks.
- [reddit-research](research-and-evidence/reddit-research/SKILL.md) — Research public Reddit discussions and collect historical posts and comments from Arctic Shift.

### Code quality and security (9)

- [complexity-optimizer](code-quality-and-security/complexity-optimizer/SKILL.md) — Find and assess opportunities to reduce computational complexity.
- [copilot-skill-zip-builder](code-quality-and-security/copilot-skill-zip-builder/SKILL.md) — Package and scan an Agent Builder skill ZIP for optional local filing.
- [dev-safety-audit](code-quality-and-security/dev-safety-audit/SKILL.md) — Audit a repo and its development setup for accidental harm and rank fixes for approval.
- [security-full-audit](code-quality-and-security/security-full-audit/SKILL.md) — Select the full file-coverage mode of the local security scanner.
- [security-review](code-quality-and-security/security-review/SKILL.md) — Select a targeted manual security review.
- [security-scan](code-quality-and-security/security-scan/SKILL.md) — Select a quick automated security scan.
- [security-scanner](code-quality-and-security/security-scanner/SKILL.md) — Run and triage local security scans and source reviews.
- [skill-drift-review](code-quality-and-security/skill-drift-review/SKILL.md) — Review a skill sync preview for installed edits at risk and proposed removals.
- [skillspector-local-scan](code-quality-and-security/skillspector-local-scan/SKILL.md) — Statically inspect skill bundles and gate third-party installation.

## License and credits

Original contributions to this collection, including skill instructions, documentation and scripts, are available under the [MIT License](LICENSE) to the extent the contributors hold the rights to license them. Keep the copyright and permission notices with copies or substantial portions of the licensed material.

Third-party materials retain their own terms. Preserve the licenses, credits and notices in each skill folder. See the [Anatomy provenance](design-interfaces-and-documentation/anatomy/references/provenance.md), [Stageshow notices](design-interfaces-and-documentation/stageshow/NOTICE.md) and attribution files in the other design skills.
