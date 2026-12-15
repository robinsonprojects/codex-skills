---
name: anatomy
description: Create detailed isometric SVG illustrations and interactive explainers where a physical machine demonstrates how a concept, algorithm, or mechanism works. Use for Anatomy-style figures, crafted technical objects, or mechanical visual analogies in standalone HTML, SVG, React, or Next.js. Not a default for ordinary flowcharts, dashboards, raster art, or medical anatomy.
license: MIT
---

# Anatomy

Build a recognizable object whose mechanism explains the concept. Its movement, readouts, and caption must agree because they share one model. An abstract algorithm can become a physical analogy; a real mechanism should preserve its actual working relationships.

## Start with the explanation

1. Inspect the relevant project instructions and rendering stack. Respect the requested format, fidelity, and time budget. Default to a standalone interactive HTML figure for a projectless request; integrate into an existing application when requested.
2. State what moves and what that motion teaches in one sentence. A queue might become marbles waiting behind an escapement; a cache might become a cabinet that moves recently used entries to the front. Keep words around the figure instead of replacing the mechanism with labels and arrows.
3. Establish the real behavior and quantities before geometry. Verify factual engineering claims when needed. Put state transitions and calculations in a small pure model where practical. Distinguish illustrative parameters, visual compression, and analogy limits from measured or physically accurate values; do not describe a metaphor as a validated simulation.
4. Choose a bounded first working slice. A single mechanism usually needs SVG; a dense cutaway may need more assemblies; turning parts may need 3D. Explain material scope choices, then proceed within authorization. Ask only if a missing choice changes the result materially. Do not impose historical time estimates or seek approval solely because the figure is large.
5. Read [craft.md](references/craft.md) and select the closest example from [examples.md](references/examples.md). Read only that example's relevant source before building. Preserve a working figure early, then deepen it.

## Work in the user's project

Use Node.js 22+ for the bundled tools and Chrome/Chromium for visual checks. React integration uses the host project's toolchain.

All paths below are relative to this skill's directory. Resolve the directory from the loaded skill location, not a hard-coded Claude or Codex home path.

- Treat installed resources as templates. Copy the needed `kit/`, build helpers, and example into a project-local working folder before running builds; example builds write next to their source. Preserve their relative import layout or adjust imports explicitly. Do not generate output inside the installed skill.
- Standalone builds use plain ESM and Node built-ins. No package install is needed for the core kit. Keep the license with copied kit code. Deliver the self-contained HTML/SVG plus editable source when requested.
- React/Next.js integrations use the project's existing dependencies. Read [react.md](references/react.md); keep static geometry server-safe and motion in a small client component. Do not introduce a second framework.
- Use the user's requested output location and current workspace conventions. Keep captures, logs, and scratch builds separate from final deliverables.
- Codex invocation is `$anatomy`, for example: `$anatomy explain how a CPU cache line is filled, interactive`.

## Design and construction

Write a grouped parts list before geometry: base and supports, structure, mechanism, controls, and the subject receiving the accent. Detail should come from how the object is assembled: bearings, screws, seams, stops, ports, clamps, rulers, springs, and connectors. Upstream Figure/Hero ranges of roughly 40–80/80–150 parts are density guides, not correctness tests or a reason to pad a simple request.

Read [construction.md](references/construction.md) for kit selection and drawing rules, and [kit.md](references/kit.md) when using an unfamiliar API.

- Model in world space, with x/y on the floor and z up. Start with an orthographic isometric camera near 45° azimuth and 30° elevation; adjust to reveal the mechanism. Fit the projection from real bounds.
- Draw filled solids with thickness, four side tones, lighter tops, and real supports. Paint back to front; hidden edges stay hidden. Use one accent to identify the subject. Color is justified when it carries meaning.
- Precompute static geometry. Move rigid parts with transforms; rebuild only changing shapes. Split geometry when a single painter slot cannot describe its true overlap.
- Lines end on edges, other lines, or terminal dots. Textures terminate at real boundaries or fade. Pipes and cables connect real ports and route beside supports with physical clearance.
- Round bodies use `kit/lathe.mjs`; routed pipes use `kit/tube.mjs`. For geometry that uses the audit, record the shapes actually drawn, settle true depth order, and expose `--audit`. Fix geometry instead of silencing checks with stand-in shapes or arbitrary depth biases.
- Keep the composition legible as one object at normal size and purposeful at 4×. For a standalone figure, use a surrounding card with title, hint, and model-derived readout. Adapt the frame to an existing site's design without weakening the object.

## Motion and accessibility

Read [motion.md](references/motion.md) before adding interaction.

When several assemblies, readouts, or phases move together, read [choreography.md](references/choreography.md) for model-driven timing, interruption, and reduced-motion explanations. A focused stutter investigation can use `animation-performance` when available; preserve the mechanism's shared model and meaningful motion.

Use time-based easing or springs. Pointer controls must have keyboard equivalents and visible focus. Restrict shortcuts to the focused figure and preserve page navigation. Idle tours yield to user interaction; pause offscreen and when the page is hidden. Reduced motion removes automatic motion while retaining controls and a useful still state. Announce meaningful readout changes accessibly without flooding a live region each frame.

Update moving attributes directly rather than rerendering the whole React tree each frame. The visual state and the readout use the same model; do not fabricate counters independently of movement.

## Optional rendering modes

**WebGL:** Read [webgl.md](references/webgl.md) only when light, flame, water, steam, or similar phenomena benefit from shaders. Keep solid parts in SVG. Place the canvas between appropriate back/front SVG layers, using the same world-space camera. Uniforms use continuous envelopes; effects fade before canvas boundaries and remain clipped by openings. Design light-theme blending explicitly. Cap device pixel ratio at 1.5, render only while active and visible, and provide a readable no-WebGL fallback.

**3D:** Read [3d.md](references/3d.md) only when moving in depth teaches the concept. Keep unrelated scenery static and start with one moving subject. This mode is experimental; measure performance on the actual figure instead of promising upstream frame rates. Run the applicable orbit and browser checks, including intermediate poses.

## Verify and deliver

Read [verify.md](references/verify.md). Use its capture and drive commands against your project-local build. The bundled tools launch isolated headless Chrome with a temporary profile; `CHROME_PATH` selects an installed binary. If the sandbox blocks a local browser check, request approval for that command and keep the session sandbox settings in place. If execution is unavailable or restricted, use an available browser tool within its documented API and report which automated checks could not run. Never treat missing tooling as a passing check.

Validate in proportion to the actual mechanism:

- Check model invariants and at least one meaningful input-to-motion-to-readout sequence. Probe boundary states, reset behavior, keyboard controls, and reduced motion.
- Inspect desktop and 390 px mobile renders, relevant interaction states, and 4× close-ups of the mechanism's joints. Build both themes when supported; emulating preferred color scheme alone does not switch a theme baked into HTML.
- Use `scripts/capture.mjs` for screenshots and console checks, `scripts/drive.mjs` for sequences, and `scripts/lines.mjs` for unresolved line ends. Actually open and inspect the resulting images with the available image viewer.
- Run applicable geometry audits to zero failures, including assembled, separated, and intermediate positions. Report coverage honestly: an audit checks recorded shapes and sampled states, not all possible physical behavior.
- For shaders, check transitions and no-WebGL fallback. For 3D, run the applicable full orbit/fidelity/order checks; a quick subset does not establish full coverage.
- Fix observed defects and repeat affected checks. If a required check remains blocked, identify it and deliver the result as a draft with that specific limitation.

Return the artifact or local preview plus a concise explanation of the mechanism, controls, completed checks, and material limitations. Do not publish or deploy unless requested. When the Codex file/browser preview is available, open the finished artifact there.

## Maintenance

Source, pinned version, license, and adaptation notes: [provenance.md](references/provenance.md). The eight examples and technical kit are retained from upstream so future work can reuse real geometry and validation rather than approximate them from prose.
