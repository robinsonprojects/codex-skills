# Implementation Rules

Use this reference when implementing the design, choosing libraries, checking dependencies, defining UI states, adding motion, verifying accessibility, or testing in browser.

## Implementation Principle

Build the frontend as a coherent design system, not a collection of generated sections. Prefer existing project patterns and libraries over new abstractions.

## Dependency Checks

Before importing any third-party package:

- Check `package.json`.
- Use existing project libraries where possible.
- Do not install a new UI library if the project already has one.
- Do not mix multiple design systems.
- If a needed package is missing, ask for or run the install step according to the environment's permission rules.

Adapt styling when the brief requires it; preserve established component styling when it already serves the brand and task.

## Design-System Selection

Prefer the existing system. The examples below apply when the project explicitly adopts that system; industry or visual resemblance alone does not justify migrating libraries:

- Microsoft/enterprise app: Fluent UI
- IBM analytics: Carbon
- Google/Material product: Material
- Shopify admin: Polaris
- GitHub-style devtool: Primer
- Public sector UK: GOV.UK Frontend
- Public sector US: USWDS
- Accessible React primitives: Radix
- Owned-component SaaS: shadcn/ui, customized heavily

Keep the primary system coherent; compatible primitives may coexist without an unnecessary migration.

## Tokens and CSS

Define or reuse tokens for:

- Background
- Surface
- Text
- Muted text
- Accent
- Border
- Focus
- Success/warning/danger states
- Spacing
- Radius
- Shadow
- Motion duration/easing

Rules:

- No arbitrary colors outside the token system.
- No arbitrary spacing values when a scale exists.
- No one-off radius values unless documented.
- Use semantic color names instead of presentation names when possible.

## Component Implementation

Prefer components named around domain meaning:

- `ProductWorkflow`
- `UseCaseMatrix`
- `ArtifactPreview`
- `SecuritySummary`
- `ServiceFitMatrix`
- `CaseStudyPreview`

Generic components like `Hero`, `FeatureCards`, and `CTASection` are fine only when their internals are adapted to the actual business context.

## UI States

Do not ship only the happy static state.

Implement as relevant:

- Hover
- Active
- Focus
- Loading
- Empty
- Error
- Disabled
- Selected
- Mobile navigation
- Form validation

Rules:

- Buttons must have clear hierarchy.
- Primary CTA label should be consistent across the page.
- Use consistent labels for the same action, allowing context-specific accessible names.
- Button text must remain legible without clipping; allow wrapping at zoom or with longer translations.
- Forms use labels above inputs.
- No placeholder-as-label.
- Focus states must be visible.

## Motion

Motion should clarify, not decorate.

Use motion for:

- Interaction feedback
- State changes
- Revealing workflow sequence
- Comparing before/after
- Guiding attention once
- Demonstrating product behavior

Avoid:

- Constant floating elements
- Pulsing CTAs
- Bouncing icons
- Shimmering backgrounds
- Scroll effects on every section
- Motion that makes the page feel slower or less trustworthy

Rules:

- Respect `prefers-reduced-motion`.
- Choose no motion, interaction feedback, or selective narrative motion according to the task; expressive design does not require animation.
- Use CSS transitions for simple states.
- Use Motion/GSAP only when the interaction justifies the dependency.
- Do not add an animation library without checking dependencies first.

For component polish or motion cleanup, read [component-motion.md](component-motion.md). For phone viewport, keyboard, safe-area, or touch issues, read [mobile-interactions.md](mobile-interactions.md). Use these details only for the affected work.

## Accessibility

The site must be usable before it is impressive.

Check:

- Text contrast meets WCAG expectations.
- Interactive elements have visible focus states.
- Buttons and links have semantic roles.
- Text does not overlap or overflow on mobile.
- Images have appropriate alt behavior.
- Motion respects reduced-motion preferences.
- Important information is not communicated by color alone.
- Navigation works with keyboard.
- Layout works at mobile, tablet, desktop, and wide desktop.
- Tap targets are usable on mobile.

Accessibility constraints override aesthetic preferences.

## Browser Verification

For implementations, inspect the rendered site in a browser when available. Start the local server as needed. Select representative affected routes and content-driven desktop, mobile, and intermediate widths; record actual sizes tested.

Check relevant behavior:

- Navigation, primary CTA destinations, mobile menus, links, and media loading.
- Keyboard order, visible focus, menu/dialog dismissal, and focus return.
- Zoom and larger text, reflow, long labels, and accidental overflow. Do not clip or shrink content to preserve hero framing.
- Forms: validation, error, loading, success, and failure states where applicable. Distinguish local validation from verified backend delivery; avoid live submissions without task authorization.
- Contrast using available measurement tools, semantic structure, accessible names, image alternatives, and usable controls. Automated checks alone do not prove accessibility conformance; report the scope checked.
- Reduced-motion behavior and essential content visibility when animation is disabled.
- Broken assets, relevant console errors, and introduced loading or layout-shift problems. Optimize large media when implicated; do not claim measured performance without measurements.

For 3D/canvas work, verify that content is nonblank, framed correctly, and interactive when expected. Run project build, lint, or tests appropriate to the change; do not add tests that merely mirror styling values.

For data-driven components, exercise realistic long/short values, missing media or optional fields, zero/one/many items, and important state boundaries through existing fixtures. Preserve access to full identifiers and reachable controls. Use `break-ui` for a dedicated robustness pass when available; keep test selectors and fixtures out of production behavior. For animation stutter, use evidence from the affected interaction and consider `animation-performance` for focused diagnosis rather than assuming a CSS change proves a speedup.

## Completion evidence

Record material checks as passed, failed, not applicable, or not verified. Include tested routes, viewports, and interactions in a concise verification summary. If browser access is unavailable, complete useful static checks and explicitly identify rendered behavior as unverified.

Fix failures within the requested implementation scope. Report remaining failures and unavailable evidence. A code review reports defects without silently implementing changes. Local rendering, a working form UI, and a successful build do not establish deployment, external form delivery, or production configuration.
