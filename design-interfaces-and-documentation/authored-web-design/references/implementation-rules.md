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
- Use consistent labels for the same action, allowing context-specific accessible names.
- Button text must remain legible without clipping; allow wrapping at zoom or with longer translations.
- Keep visible labels above inputs. A placeholder cannot replace a label.
- Associate field errors with their inputs and explain the correction. On validation failure, guide focus to an error summary or the first invalid field. Announce status changes, retain safe entries for retry, and confirm only what the service acknowledged.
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
- Apply the dependency checks above before adding motion tools. Use Motion/GSAP only when the interaction justifies the dependency.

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
- Keyboard users can bypass repeated navigation. Sticky headers and bottom bars leave focused controls and anchor destinations visible.
- Layout works at mobile, tablet, desktop, and wide desktop.
- Tap targets are usable on mobile.

Accessibility constraints override aesthetic preferences.

## Browser Verification

For implementations and rendered audits, inspect the site in a browser when available. Start the local server as needed. Select representative affected routes and content-driven desktop, mobile, and intermediate widths; record actual sizes tested. For responsive changes, probe both sides of the affected breakpoint and a narrow width such as 320 CSS pixels.

Check relevant behavior:

- Navigation, primary CTA destinations, mobile menus, and links. Follow a selection through to its summary and back. Check that the filter, scroll position and keyboard focus return to the same item or a sensible neighbor if it disappeared. Provide a keyboard and tap alternative for dragging.
- On public pages in scope, check document language, title, description, icon, and intended share preview against approved content. Use a confirmed public URL for canonical and share links. Keep preview domains and private images out of public metadata.
- Keyboard order, visible focus, menu/dialog dismissal, and focus return.
- Combine the narrow layout with larger browser text. Check long names, accented characters, prices, button labels and menu overlap. Test zoom and reflow. Do not clip or shrink content to preserve hero framing.
- Forms: validation, error, loading, success, and failure states where applicable. Distinguish local validation from verified backend delivery; avoid live submissions without task authorization.
- Contrast using available measurement tools, semantic structure, accessible names, image alternatives, and usable controls. Automated checks alone do not prove accessibility conformance; report the scope checked.
- For changing backgrounds or animated controls, check label contrast midway through the transition and on reversal. Verify that reduced motion leaves the result visible and usable.
- Check broken assets, font loading, console errors, and layout shifts. Reserve media space, compare served image dimensions with the rendered size and pixel density, and defer offscreen media while keeping the main visual available promptly. Report only measured performance.

For 3D/canvas work, verify framing and interaction. Check the fallback with rendering unavailable so a blank canvas cannot hide the subject or block the task. Run project build, lint, or tests appropriate to the change; do not add tests that merely mirror styling values.

### Interactive data within a site

Open on the decision or task. Keep the selected item, scope, units and evidence near the result. Distinguish zero, missing, pending and stale values. If a change affects two groups, preview both effects and verify both totals after the action. Preserve drafts on failure. Test a delayed response and a repeated action with local fixtures.

For a pooled rate with additive counts across disjoint groups, divide the sum of eligible event counts by the sum of eligible denominators. Round only for display. Use the same filters for both periods, show the underlying counts, and mark a zero denominator as undefined. Remove one group, check both periods against the remaining rows, then restore the group and verify the original values. Follow the metric’s definition for other types of rates.

### Content and state boundaries

For data-driven components, exercise realistic long/short values, missing media or optional fields, zero/one/many items, and important state boundaries through existing fixtures. Preserve access to full identifiers and reachable controls. Use `break-ui` for a dedicated robustness pass when available; keep test selectors and fixtures out of production behavior. For animation stutter, use evidence from the affected interaction and consider `animation-performance` for focused diagnosis rather than assuming a CSS change proves a speedup.

## Completion evidence

Record material checks as passed, failed, not applicable, or not verified. Include tested routes, viewports, and interactions in a concise verification summary. If browser access is unavailable, complete useful static checks and explicitly identify rendered behavior as unverified.

Fix failures within the requested implementation scope. Report remaining failures and unavailable evidence. A code review reports defects without silently implementing changes. Local rendering, a working form UI, and a successful build do not establish deployment, external form delivery, or production configuration.
