---
name: infographic
description: Create infographic images, posters, and raster reference graphics, or image-generation prompts when requested. Use for explicitly requested infographics or image-based explainers. An unspecified cheat sheet, timeline, process diagram, or decision guide does not by itself require this image workflow.
---

# Infographic

## Goal

Create useful infographic images, or image-generation prompts when explicitly requested. The output should help viewers quickly understand, compare, remember, or act on information.

Prioritize:
- Clarity over decoration
- Accurate structure over visual novelty
- Readability over density
- Practical insight over generic design
- Visual hierarchy over equal-weight sections

## Workflow

1. Identify the best infographic type for the request:
   - Process: steps, workflow, how-to
   - Comparison: options, pros/cons, before/after
   - Timeline: history, roadmap, sequence
   - Decision guide: choose between paths
   - Concept explainer: break down a topic
   - Data snapshot: metrics, rankings, proportions
   - Checklist: actions, criteria, reminders
   - System map: components and relationships
2. Preserve user-provided facts, wording, constraints, and intended audience.
3. If the user provided raw notes, organize them into the smallest useful number of sections before writing the image prompt.
4. If critical facts are missing and accuracy would suffer, ask one concise question. Otherwise make reasonable general assumptions.
5. Avoid inventing precise statistics, citations, dates, names, or claims.
   - For factual claims supplied by the user, preserve the wording and identify them as supplied when verification was not requested.
   - For current, high-stakes, or source-sensitive claims, verify with authoritative sources before generation and keep citations outside the image unless the user requests a sourced footer.
   - If a claim cannot be verified, omit it or label it clearly as an estimate, example, or uncertainty.
6. For an explicitly requested infographic image, poster, or raster graphic, use the image-generation tool with the finished prompt. For an unspecified cheat sheet, timeline, process diagram, decision guide, or visual explainer, choose text, a table, Mermaid, an interactive view, or an image according to the intended use. Honor requested editable formats and use standard plotting tools for exact quantitative charts.
7. Return a copy/paste image-generation prompt when explicitly requested, or multiple prompt options when requested. If the user asks for an explanation before generation, provide that explanation first.

## Quality Rules

Every infographic prompt should request:
- A plain, specific title
- A subtitle only when it adds useful context
- Sections suited to the content; no fixed count
- Short labels, not paragraphs
- Strong visual hierarchy
- Large readable text
- Consistent spacing and alignment
- Icons, arrows, diagrams, charts, timelines, decision trees, or tables only when they improve understanding
- One highlighted key takeaway
- A clean professional layout
- High contrast
- No tiny text
- No decorative clutter
- No fake logos
- No fake citations
- No unreadable microtext

## Default Visual Style

Unless the user specifies another style, use:
- Clean editorial infographic style
- Modern professional layout
- White or light neutral background
- 2-4 accent colors with strong contrast
- Simple vector-style icons
- Clear section dividers
- Balanced whitespace
- Readable sans-serif typography

## Prompt Pattern

Use this structure for the final generated prompt:

```text
Create a highly useful infographic about: [TOPIC].

Audience: [AUDIENCE].
Main goal: Help the viewer quickly understand [MAIN TAKEAWAY, DECISION, OR ACTION].
Infographic type: [PROCESS / COMPARISON / TIMELINE / DECISION GUIDE / CONCEPT EXPLAINER / DATA SNAPSHOT / CHECKLIST / SYSTEM MAP].
Format: [VERTICAL POSTER / SQUARE SOCIAL GRAPHIC / HORIZONTAL SLIDE / ONE-PAGE CHEAT SHEET].

Content to include:
[USER-PROVIDED FACTS OR ORGANIZED SUMMARY]

Structure the infographic with:
1. A short, specific title.
2. A brief subtitle only if useful.
3. Clearly separated sections suited to the content.
4. A visual flow that matches the topic, such as arrows for steps, columns for comparisons, a timeline for sequence, a decision tree for choices, or a simple system map for relationships.
5. A prominent Key takeaway area.
6. Short readable labels instead of long paragraphs.

Design requirements:
- Clean, modern, practical infographic style.
- Strong visual hierarchy.
- Large readable text.
- High contrast.
- Consistent spacing and alignment.
- Use icons, simple diagrams, charts, callouts, or tables only where they improve understanding.
- Make the layout scannable in under 10 seconds.
- Avoid clutter, tiny text, fake citations, fake logos, decorative filler, and unreadable microtext.
- Do not invent precise statistics or claims. If information is uncertain, keep it general.

Final image should feel like a polished educational reference that someone would save, share, or use to make a decision.
```

## Output Behavior

For image requests, generate the infographic using the finished image-generation prompt. For other formats selected above, deliver the requested content directly in that format. Return only the finished copy/paste image-generation prompt when the user explicitly asks for a prompt or prompt alternatives; provide an explanation before generation when requested.

## Inspect the output

After generation, inspect the actual image for readable text, correct names/numbers/labels, complete arrows and relationships, clipping, contrast, and fidelity to the source. Correct material defects with the available image-editing tool and inspect the result. If verification is unavailable, say so. Keep the requested image default; when the user needs exact quantitative plotting or editable diagram output, honor that format instead. Do not treat a good prompt as verification of the generated image.
