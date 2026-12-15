---
name: create-design-md
description: Use when asked to create or update a project's DESIGN.md from a product repository or public website, or to document an established interface's design conventions for future work.
license: MIT
---

# Create DESIGN.md

Capture the rules that govern one product's visual design. Write or update only its DESIGN.md. Keep project source, dependencies, and settings outside this documentation task.

## Gather evidence

- **Repository.** Read the closest project guidance and existing design document first. Trace actual use of theme tokens, typography, spacing, and shared components through representative screens. Keep accepted decisions unless the user supersedes them or current governing evidence supports a change. Report conflicts separately.
- **Public website.** Use an available rendered browser to inspect the supplied page at desktop and phone widths. For a site-wide brief, compare representative pages from that same site. Use computed values and loaded styles for exact measurements. Label the result a reconstruction and separate observable patterns from inferred intent. If only screenshots are available, describe visible patterns and leave exact values unresolved.

## Write the document

Use YAML frontmatter with a nonempty product name. Record only supported values in the standard groups for colors, typography, rounding, spacing, motion, and components. Retain established token names and group structure, use named typography mappings with fields such as fontFamily and fontSize, and resolve token references to actual keys in the document. Preserve supported extensions and existing theme structure on updates. Keep values out of the frontmatter when the evidence does not justify them.

For new component entries, use the documented properties backgroundColor, textColor, typography, rounded, padding, size, height, and width. Record other CSS details as design guidance in prose. Preserve a project-specific extension that has an explicit local contract and report any validation limit.

Start the Markdown with an Overview. Add only sections that give useful direction for later decisions, such as Colors, Typography, Layout, or Components. State what to reuse, where a rule applies, and when a documented exception matters. Put audit notes, unresolved conflicts, and the sources inspected in the handoff.

## Validate offline

Check the YAML shape and compare any edits with the previous document. When Ruby is already available, invoke Ruby with the bundled [validator](scripts/validate_design.rb) as the script and the draft path as its sole argument. It reads the file and checks frontmatter structure, duplicate keys, typography and component shapes, token reference resolution, and the Overview. Use Ruby's standard library and the tools already available in the project. If local validation is unavailable, report which checks were manual. The bundled check covers document structure and internal references. Export or rendering compatibility requires its own locally available check.

## Handoff

Report the document path, what evidence governed its design rules, and the validation actually performed. When the user asks what pattern to use, UI Pattern Picker can read this document with the project guidance and use it to choose among existing patterns. For whole-page design, authored-web-design can use the documented visual rules with the approved brand and brief. For a working interface, break-ui and ui-sdk-integration continue to verify actual behavior where relevant.

Adapted from ibelick/skills at commit aa3806d9817883d1c9d7a0a31d14d22d2da06571. This local version uses a bundled offline structural check.
