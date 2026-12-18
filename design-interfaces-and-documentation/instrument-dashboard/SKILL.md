---
name: instrument-dashboard
description: Build interactive instrument dashboards with a visual system centerpiece, synchronized gauges, and meaningful playback or simulation controls. Use for engineering-exhibit-style dashboards, moving mechanisms, telemetry, and interactive explorations; not ordinary KPI reports or static charts.
---

# Instrument Dashboard

Build a working, watchable explanation of a system: a prominent visualization surrounded by instruments that reveal its behavior. This skill is domain-neutral. Do not import stock-market concepts, financial indicators, or the previous project's data unless the user requests them.

Default to implementing the dashboard when the user requests a build. For a review, explanation, prompt, or design specification, deliver the requested result without treating this skill as authorization to build or edit an application.

## Frame the project

Inspect the current project instructions, stack, assets, and available inputs. Infer the system being explored, its viewers, and what they should understand. Ask only when a missing answer materially changes the model, integration, or deliverable. Preserve the existing stack where practical; for a new web project, prefer componentized TypeScript with minimal dependencies.

Consider a few materially different visual concepts internally, then choose the one that best explains this subject. Vary the representation and composition, not just the accent color. Decide the centerpiece, visual hierarchy, palette, typography, and depth or material treatment together. Preserve explicit user choices and established product identity.

State the chosen direction briefly, then implement in small, reversible steps. Do not require the user to select concepts, supply inspiration, complete a design questionnaire, or approve routine design decisions. Infer a direction from the subject when references are absent. Ask only for missing information that materially changes the model, integration, or deliverable. Keep deployment and external sharing within the user's authorization.

## Design a working exhibit

The inspiration is the engineering and science-app montage at https://x.com/DilumSanjaya/status/2076711728117886998. Its useful lesson is subject-led visual craft: detailed central subjects, spatial relationships, and interfaces tailored to what is being explored. Inspected scenes include an insect specimen in a warm natural-history interface and geographic telemetry with instruments arranged around a map. These illustrate different directions, not templates to copy. Inspect supplied references when accessible and extract their composition, rendering, and interaction principles; do not depend on this video being available or claim to have watched it without doing so.

- Design and render the actual subject before arranging the surrounding panels. Choose an animated mechanism, spatial model, trajectory, network, waveform, flow field, or evolving diagram for what it reveals. A large panel alone does not establish visual priority: frame the meaningful geometry or data so it has a strong, readable presence.
- Give the centerpiece subject-specific detail. Use appropriate assets, custom SVG geometry, illustration, textures, or 3D materials and lighting where they improve understanding and visual quality. Choose a feasible rendering approach early; simplify deliberately if resources are limited. Decorative imagery must not substitute for functional state or imply unsupported data.
- Select each instrument by the question it answers and why its form fits the quantity. Use needles or radial gauges for meaningful bounded ranges or angles, plots for history, and compact counts or evidence summaries when those communicate better. No required instrument count. Avoid oversized empty gauges, duplicated readings, or meters added merely to make the page look technical.
- Compose controls and readings around their relationships to the subject. Side rails, overlays, open canvases, sectional views, or integrated annotations may fit better than a fixed center-panel/right-gauges/bottom-timeline layout. Use borders and grids only where they aid grouping or calibration.
- Choose palette, typography, and surface treatment for the domain and existing identity. Dark teal, mint accents, monospaced micro-labels, and repeated title formulas are not defaults. Use tabular numbers where readings need stability; keep labels comfortably readable. Give colors consistent meanings and label units, axes, reference points, and timestamps.
- Use spatial depth or 3D when it clarifies structure or motion; strong 2D composition is equally valid. For an abstract system, make its actual relationships visible, such as claims linked to supporting excerpts, rather than substituting a logo surrounded by generic process boxes. Do not force physical metaphors onto subjects that do not benefit from them.

## Make motion explain state

Use one underlying state and clock for the centerpiece and its instruments. A changed parameter must produce a coherent response across all affected views.

For coordinated transitions, interruption, mobile controls, or motion review, read [motion-review.md](references/motion-review.md). Keep exact readings and deterministic playback authoritative over visual interpolation.

Provide appropriate play, pause, reset, step, speed, and timeline controls for recorded or simulated behavior. Add parameter sliders, toggles, selectors, and component inspection where they answer meaningful questions. Do not add controls with no functional effect.

Animate measured or modeled changes; never randomize readings just to suggest activity. Keep displayed numerical values exact to their stated precision even if visual transitions are interpolated. Label meter bounds and make saturation understandable.

For replay, define which readings follow the playhead and which provide fixed context. Prevent future observations from entering playhead-dependent calculations. Define session or run boundaries, initialization, warm-up, and missing-sample behavior. Scrubbing, stepping, and reset must reconstruct the same state deterministically.

Clearly distinguish live data, recorded playback, simulation, and demonstration data. Show source and time information where meaningful, and explicit loading, missing-input, stale, disconnected, and error states. If inputs are unavailable, use a clearly labeled deterministic demonstration model. Never imply that generated values are measured reality.

## Build for reuse and access

Separate source adapters or simulation logic, derived measurements, the playback clock, and visual components. Choose SVG, Canvas, or WebGL according to the task and performance needs. Keep secrets on the backend when integrations require them.

Keep controls keyboard-accessible with visible focus. Provide readable text values for essential canvas or 3D measurements. Respect reduced motion and allow motion to pause. Adapt the layout to desktop, tablet, and mobile without clipping instruments or shrinking their labels into illegibility.

## Verify and deliver

Test the widest supported reading, including sign, precision and unit, at the narrowest supported width and with larger type. Cross a digit boundary during playback and compare the reading before and after reset. Keep the value and unit together and distinguish a missing reading from zero. For HTML readouts, the optional browser checks in `$authored-web-design` can help find clipping. Inspect canvas and SVG labels in the actual render.

Check the important numerical and temporal invariants with meaningful fixtures: boundary values, missing inputs, warm-up, reset, and deterministic reconstruction. Test parameter changes and synchronization between the visualization, controls, and readings.

Inspect the rendered result at representative screen sizes. Verify that visualizations are nonblank, framed correctly, readable, and responsive; controls work; and there are no unexplained readings or console errors. Distinguish calculated correctness from visually verified behavior.

Also inspect the initial, active, and completed states where applicable for visual quality. Assess whether the subject is the clear focal point, meaningful content uses the available space, instruments earn their prominence, and motion reveals an understandable change. Preserve honest missing-data and warm-up states; improve their composition rather than inventing values. A clearly labeled representative demo state may help users understand an otherwise empty starting view.

Critique the result against the selected direction and any accessible reference. Check subject-specific detail, hierarchy, contrast, depth where appropriate, and overall composition; functional correctness alone is not completion. If it looks generic or weak, revise the representation, framing, or rendering and inspect again. When previous outputs are supplied or already available in the current project, ask internally whether changing only the labels would make this pass for the previous dashboard. If so, revise unless a shared design system is intentional. Do not search unrelated projects to perform this comparison.

Deliver the working dashboard and a local preview when available. Briefly identify the controls, model or source assumptions, completed checks, and remaining limitations. Do not claim deployment, a live feed, or public availability unless verified.
