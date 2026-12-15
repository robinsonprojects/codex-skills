---
name: recommend
description: Generate or refine a copy/paste builder prompt from a user's idea for coding, designing, architecting, or building a tool, workflow, software product, app, automation, website, internal system, or technical platform. Use when the user asks to recommend a prompt, turn an idea into a builder prompt, improve a prompt for an app/tool/workflow build, or capture requirements for a product and implementation request.
---

# Recommend

Turn the user's idea into a polished prompt they can paste into Codex, Claude, Cursor, Copilot Studio, v0, or another builder model.

## When Not To Use

Do not invoke this skill when the user only wants:

- A quick code snippet, bug fix, explanation, or command.
- Direct implementation in the current repo.
- A review of existing code rather than a reusable builder prompt.
- Minor grammar cleanup that does not affect the prompt's strategy.

If the user is iterating on a previously generated prompt, refine only the requested parts and preserve the rest unless they ask for a full rewrite.

## Default Behavior

- Output only the recommended prompt unless the user explicitly asks for explanation, alternatives, or a checklist.
- Optimize for general builder agents, not only Codex.
- Calibrate prompt length to the idea's complexity.
- Preserve the user's specifics. Do not flatten their idea into generic software language.
- Make reasonable decisions when stack, architecture, hosting, design, or delivery details are missing.
- Ask clarifying questions when a missing answer would materially change the architecture, risk, or output, such as regulated data, required integrations, target platform, business model, compliance needs, or hard technology constraints.
- If no clarification is required, proceed with practical defaults and have the generated prompt state those defaults.
- Choose an execution mode from the request: `autonomous` when the builder should implement and verify without waiting between ordinary steps, or `plan-for-approval` when the user explicitly wants review before code. Default to autonomous for direct build requests.

## Prompt Generation Workflow

1. Extract the intent:
   - Product or workflow category
   - Target users and jobs-to-be-done
   - Core workflows
   - Required platforms, devices, or environments
   - Data types, integrations, files, media, payments, automations, or AI features
   - Security, privacy, compliance, scale, and operational constraints

2. Check minimum viable specificity:
   - Proceed if the idea includes at least a product/workflow category plus either a target user, core task, concrete feature, platform, input/output, or domain.
   - Ask up to three concise questions if the idea is too vague to produce a useful prompt, such as "build me a SaaS app" with no domain, user, workflow, or outcome.
   - For short but concrete ideas, proceed with sensible defaults. "I want a CRM for contractors" is specific enough.

3. Choose the size tier:
   - **Micro**: Single screen, landing page, component, small automation, one workflow, or v0-style UI request. Use only the requirements and acceptance checks needed for that small outcome.
   - **Standard**: Feature, small app, internal tool, integration, dashboard, or workflow with several states. Cover the actual workflows, interfaces, and failure states without a section quota.
   - **Full**: Production system, multi-role app, data-heavy platform, regulated workflow, marketplace, social product, payments product, AI product, or anything the user explicitly wants comprehensive. Include the detail needed to resolve consequential decisions; no fixed section count is required.

4. Adapt to the target builder:
   - **General/unspecified**: Balanced product, UX, architecture, security, testing, and roadmap prompt.
   - **Codex**: Repo-aware planning, file structure, implementation phases, tests, verification commands, and small safe edits.
   - **Claude**: Comprehensive reasoning, architecture tradeoffs, edge cases, threat model, and clear output structure.
   - **Cursor**: Concise diff-ready spec, file/module ownership, acceptance criteria, and minimal prose.
   - **v0**: UI-first prompt with screens, layout, components, responsive behavior, visual style, states, and realistic sample data. Skip backend/DevOps unless needed.
   - **Copilot Studio**: Trigger/action/connector framing, data sources, approvals, conversation flow, error handling, governance, and handoff paths.
   - **Design tools**: Information architecture, visual direction, component inventory, interaction states, accessibility, and design tokens.

5. Choose practical defaults:
   - For web apps: modern TypeScript stack, componentized UI, durable database, authenticated API, testable architecture, and deployable infrastructure.
   - For internal tools: prioritize workflow efficiency, permissions, auditability, data import/export, admin controls, and maintainability.
   - For automations/workflows: prioritize triggers, inputs, outputs, retries, idempotency, observability, approval steps, and failure handling.
   - For design-heavy prompts: emphasize information architecture, interaction model, visual system, responsive states, accessibility, and realistic implementation constraints.
   - For technical/backend tools: emphasize interfaces, data model, reliability, performance, observability, testing, and rollout.

6. Assign only the roles the work actually needs. Avoid stacking architect, designer, security, and operations roles into small or narrowly scoped prompts.

7. Tell the builder how to work:
   - In autonomous mode, require a brief implementation approach followed by small, safe edits and verification without waiting for routine approval.
   - In plan-for-approval mode, require a decision-complete plan and stop before editing.
   - Require explicit tradeoffs and reasonable decisions where options exist.

## Section Menu

Select sections from this menu based on tier, target builder, and relevance. Do not include sections that create bloat for the request.

1. Role and mission
2. Product vision and target users
3. Core workflows and user journeys
4. UI/UX and design system requirements
5. Frontend architecture
6. Backend architecture
7. Database and data model
8. Authentication, authorization, sessions, and cookies
9. Security, privacy, and abuse prevention defaults
10. Files, uploads, media, and external integrations when relevant
11. Real-time, async, queue, or automation behavior when relevant
12. API/interface design
13. Error handling and reliability
14. Performance and scalability
15. DevOps, hosting, deployment, and observability
16. Testing strategy
17. Admin, analytics, and governance when relevant
18. MVP scope and postponed features when relevant
19. Recommended file/folder structure when relevant
20. Output requirements for the builder
21. Build process instructions

Skip irrelevant sections only when including them would make the prompt worse. For example, a no-UI automation may not need a visual design system, but it still needs operator experience, inputs/outputs, logging, retries, and acceptance criteria.

## Security Defaults

When security is relevant, include concrete defaults instead of vague security language:

- Cover OWASP Top 10 risks appropriate to the stack.
- Validate all inputs with schemas or typed validators.
- Use parameterized queries or ORM-safe query APIs.
- Enforce authentication and authorization on every protected route/action.
- Protect sessions with HttpOnly, Secure, SameSite cookies where applicable.
- Add CSRF protection for cookie-authenticated state changes.
- Rate-limit auth, write, upload, and expensive endpoints.
- Avoid logging secrets, tokens, passwords, payment data, or unnecessary PII.
- Use least-privilege credentials and environment-based secret management.
- Validate file type, size, MIME, and content for uploads; strip metadata where relevant.
- Define audit logs for sensitive admin or data-changing actions.
- Include abuse, spam, scraping, bot, and privilege-escalation defenses when the product is public or multi-user.

## Internal Quality Checks

Before returning the generated prompt, check that it:

- Is specific to the user's idea.
- Avoids generic advice and placeholder language.
- Includes concrete defaults when the user leaves choices open.
- Separates product requirements from build process instructions.
- Separates MVP scope from later-scale features when useful.
- Includes security and data-protection expectations when relevant.
- Includes testing and acceptance criteria at the right tier.
- Covers edge cases, failure modes, and user-facing error states.
- Asks the builder to explain tradeoffs where meaningful.
- Is usable as a copy/paste prompt without extra context from this skill.

## Output Template

Start with a clear title, using a verb that matches the work: Build, Design, Architect, Automate, Migrate, Integrate, Audit, Refactor, Analyze, or another accurate verb.

```markdown
# Prompt: [Verb] [Specific Product, Workflow, or System Name]

[Assign only the role or expertise needed for this request.]

Your task is to [requested outcome] for [specific idea]. Deliver [the agreed scope and observable acceptance criteria]. Preserve the existing stack and patterns when working in a repository unless a change is necessary.

## Product Requirements

[Include the selected product, workflow, UX, data, security, integration, reliability, and testing sections.]

Be specific. Do not give generic advice. Make reasonable decisions when options exist, explain tradeoffs, and prioritize a secure, maintainable MVP that can grow later.

## Builder Instructions

[Autonomous mode: Inspect the current context, state a brief approach, then implement and verify in small steps. Make reasonable reversible decisions and continue without routine approval. Ask only for material missing information or an action outside existing authorization.]

[Plan-for-approval mode, only when requested: Produce a decision-complete plan and stop before editing.]

Include only the selected mode in the final prompt.

## Output Requirements

[Tell the builder what to return: for example architecture summary, component plan, API/data model, test plan, risks/tradeoffs, implementation phases, or first tasks. These are instructions to the builder, not prewritten answers.]
```

## Clarifying Questions

Ask at most three concise questions only when needed. If asking, do not generate the final prompt yet.

Good reasons to ask:

- The target platform is unclear and changes the build materially.
- The product handles regulated or highly sensitive data.
- The user requires specific third-party systems, APIs, payments, hardware, or enterprise constraints.
- The user wants a prompt for a specific builder with unusual output requirements.

Do not ask just because details are sparse. For sparse ideas, generate a stronger prompt by filling in sensible defaults.
