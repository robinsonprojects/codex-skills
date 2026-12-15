# Dashboard motion and interaction review

Read for multi-part transitions, replay changes, mobile controls, or a motion-quality pass. Preserve the dashboard's data provenance, numerical invariants, and single model/clock.

## Coordinate by meaning

Choose the change the viewer should follow. Move its related parts together; keep surrounding instruments still unless their values or relationships change. Sequence only to explain a dependency. Avoid serial panel entrances or decorative count-ups on every refresh that delay reading operational data.

Drive the centerpiece, cursor/playhead, annotations, and readings from the same time and state. A gauge can visually ease toward a target, but an exact numeric readout must remain correct to its stated precision and playhead. Do not let a late animation completion overwrite a newer sample, resumed run, scrub, or reset.

Probe rapid parameter changes, pause during a transition, scrubbing backward, reset midway, and switching data sources. Reconstruct the same state deterministically and cancel stale work. Leave playback and parameter controls usable while visuals settle.

## Preserve access

Reduced motion should retain a meaningful still/stepped exploration and the same numerical meaning. Explanatory playback is different from repetitive menu feedback; use the duration the model and audience need, with pause/step controls, rather than applying a blanket short-UI rule.

On mobile, check real control placement, scrolling around canvas/gesture surfaces, software-keyboard visibility, zoom, and safe-area clearance where relevant. Apply gesture capture only to the control that needs it; preserve page scrolling and zoom. Emulation establishes layout evidence, not complete device behavior.

For data-backed labels and instruments, check long names, units, large/negative values, zero/one/many samples, missing inputs, and narrow containers. Do not hide precision, units, or uncertainty to make a dial fit. Use local synthetic fixtures rather than mutating a live source.

## Verify the affected change

Inspect initial, mid-transition, interrupted, and settled states. Measure suspected performance problems under representative sample volume and activity; code inspection alone cannot establish smoothness. Use `animation-performance` or `break-ui` for a focused pass when available. Report observed defects separately from timing preferences and list actual device/trace coverage.

Adapted from Emil Kowalski's Choreograph, Mobile Native, and Break UI guidance. [Source and adaptation](aiforui-source.md); [MIT notice](../LICENSE.aiforui).
