# Quality Review Indicators

Use these prompts to diagnose weak execution. They do not establish AI authorship. Apply the requirements and impact-based review order in `SKILL.md`; aesthetic familiarity alone is not a finding.

## How To Use

Review the interface by category. Mark each issue as:

- `Present`: visible and should be fixed
- `Risk`: partially present or likely to emerge from current direction
- `Absent`: not visible
- `Contextual`: acceptable because the brand, product, or audience justifies it

Do not apply these rules mechanically. A pattern is only a problem when it weakens credibility, hierarchy, usability, specificity, or brand authorship.

## Visual Details

- **Border accent on rounded element**: Thick colored borders on rounded cards often clash with the radius. Prefer a plain border, subtler accent, or no radius.
- **Side-tab accent border**: A thick one-sided card border is a common generated-UI tell. Use it only for real status/category meaning.
- **Glassmorphism everywhere**: Blur, translucent cards, glow borders, and frosted panels should solve a real layering problem, not decorate empty space.
- **Hairline border with wide shadow**: A 1px border plus broad diffuse shadow creates muddled depth. Choose a defined edge or soft elevation.
- **Repeating-gradient stripes**: Repeating gradients used as surface decoration read as generated filler. Use deliberate texture or leave the surface plain.
- **Extreme border radius**: Avoid rounding small cards, inputs, and sections into blobs. Keep normal cards around restrained radii unless the system has a reason.
- **Amateurish hand-coded SVG**: Do not ship crude mascot or scene SVGs as a substitute for real visual assets. Use a real asset, a deliberate illustration style, or no illustration.

## Typography

- **Flat type hierarchy**: Heading, subheading, labels, and body text need clear scale and weight differences.
- **Icon tile stacked above heading**: Rounded icon containers above every feature heading are the default generated feature-card pattern. Place icons in flow or use fewer icons.
- **Italic serif display headline**: Oversized italic serif hero headlines can look like generic AI taste. Use only when the editorial direction earns it.
- **Hero eyebrow / pill chip**: Tiny uppercase labels or pill chips above oversized hero headlines are default SaaS scaffolding. Prefer a sharper headline or breadcrumb.
- **Repeated section kicker labels**: Do not put tiny tracked labels above every section heading. Use structure, artifacts, or real content instead.
- **Oversized hero headline**: Long full-sentence headlines should not dominate the whole viewport. Reduce size or tighten the copy.
- **Crushed letter spacing**: Avoid destructive negative tracking. Tighten display type optically, not until letterforms lose clarity.
- **Overused font**: Inter, Geist, Space Grotesk, Instrument Serif, and similar trend fonts need a reason. Do not use them as the lazy default.
- **Single font for everything**: One family can work, but the hierarchy still needs contrast through size, weight, style, or pairing.
- **All-caps body text**: Reserve uppercase for short labels. Body copy in all caps harms readability.

## Color and Contrast

- **AI color palette**: Purple/violet gradients, cyan-on-dark, and blue-purple glow systems are common AI tells. Use a distinctive, intentional palette.
- **Dark mode with glowing accents**: Dark surfaces with neon glows often read as fake "cool." Use subtle lighting or skip dark mode.
- **Gradient text**: Gradient text is usually decorative and hurts scannability. Prefer solid text colors.
- **Gray text on colored background**: Gray often washes out on colored surfaces. Use a darker related color or high-contrast near-white.
- **Cream / beige palette**: Warm cream backgrounds are a new generic tasteful default. Use beige only when it comes from the brand or material context.
- **Low contrast text**: Body text must meet WCAG contrast expectations. Increase contrast before preserving a delicate palette.

## Layout and Space

- **Hero metric layout**: Big hero number plus supporting stats and gradient accent reads as generic unless the metrics are sourced and central to the offer.
- **Identical card grids**: Repeated same-size cards with icon, heading, and short copy are the default AI homepage body. Keep repetition for comparable peer content; change the layout when it obscures content relationships.
- **Generic section instead of domain artifact**: A section called "Features", "How it works", "Services", or "Why choose us" can feel generated when the visitor needs fit, scope, risk, price, preparation, or proof. Consider whether the question is better answered by a fit table, intake checklist, implementation checklist, comparison matrix, estimate guide, or real work artifact.
- **Monotonous spacing**: The same spacing value everywhere creates no rhythm. Use tighter grouping for related content and larger separations between sections.
- **Nested cards**: Cards inside cards add noisy depth. Flatten hierarchy with spacing, typography, borders, and dividers.
- **Numbered section markers**: `01 / 02 / 03` labels are generic editorial scaffolding unless the section is truly a sequence.
- **Line length too long**: Keep body copy around 65-75ch where possible.
- **Content overflowing container**: Text and controls must wrap or have deliberate scroll affordances. Avoid accidental horizontal scroll.
- **Positioned child clipped by overflow container**: Tooltips, menus, and popovers must not be cut off by `overflow: hidden` or clipping parents.
- **Cramped padding**: Text inside bordered or colored containers needs breathing room, usually at least 8px and often 12-16px.
- **Body text touching viewport edge**: Use container padding, especially on mobile.
- **Justified text**: Avoid justified body text on screens unless hyphenation and measure are carefully handled.

## Motion

- **Bounce or elastic easing**: Avoid springy overshoot on ordinary interface elements. Use smooth ease-out curves unless physics are meaningful.
- **Layout property animation**: Avoid animating width, height, padding, or margin when transform, opacity, or a controlled grid transition would perform better.
- **Image hover transform**: Scaling or rotating images on hover is a common generated-UI flourish. Use only when it clarifies interaction.
- **Motion without meaning**: Animation must support state, sequence, feedback, or product understanding.

## Copy

- **Em-dash overuse**: Repeated em-dashes are an AI cadence tell. Use commas, colons, periods, or parentheses.
- **Marketing buzzword**: Replace generic phrases such as streamline, empower, supercharge, world-class, enterprise-grade, and next-generation with specific verbs and nouns.
- **Aphoristic-cadence copy**: Repeated short contrast lines like "Not a feature. A platform." read as manufactured voice. Use sparingly.
- **Theater framing copy**: Calling things "theater" is a common generated-copy tic. Say plainly what the thing does or does not do.
- **Redundant UX writing**: Labels, helper text, hints, and descriptions should not all repeat the same message.
- **Specific nouns without operating detail**: Listing domain nouns is not enough if the page never explains scope, constraints, workflow, inputs, outputs, pricing basis, risk, or decision criteria. Add practical details a real buyer would use.

## Imagery

- **Broken or placeholder image**: Empty `src`, missing `src`, and placeholder image paths should never ship.
- **Generic AI or stock imagery**: Images should show the real product, place, person, artifact, workflow, result, or material context.
- **Fake dashboard rectangles**: Do not use decorative dashboard mockups that do not represent the actual product.

## General Quality

- **Skipped heading level**: Preserve semantic heading order. Do not jump from `h1` to `h3` for visual size.
- **Tight line height**: Body copy needs comfortable leading, usually 1.5-1.7 depending on typeface and size.
- **Tiny body text**: Avoid body text below 14px; 16px is a safer default for primary content.
- **Wide letter spacing on body text**: Wide tracking slows reading. Reserve tracking for short labels only.
- **Modal abuse**: Complex settings, forms, and multi-column workflows usually deserve a page or panel, not a cramped modal.
- **Button text overflow**: Button labels must remain legible without clipping, including when wrapping at zoom or with longer translations.
- **Invisible focus state**: Keyboard users need visible focus on links, buttons, form fields, and controls.

## Review Output Format

When reporting findings, group them by severity:

1. `High`: hurts trust, comprehension, accessibility, or task completion.
2. `Medium`: materially weakens comprehension, hierarchy, or consistency.
3. `Low`: polish issue or contextual taste risk.

For each finding, include:

- Indicator name
- Where it appears
- Why it matters
- Specific fix
- Observed evidence and any uncertainty
- Defect or design judgment
