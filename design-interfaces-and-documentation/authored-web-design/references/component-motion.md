# Component feedback and motion review

Read for component interaction polish or an existing motion problem. Preserve brand tokens, user choices, accessibility, and working behavior. These are decision aids, not a required visual style or universal timing standard.

## Purpose before timing

Identify what an animation communicates: acknowledgement, a real state change, a spatial relationship, or an explanation. Frequent controls should respond promptly and remain usable during transitions. Omit or reduce repeated decorative entrances; do not hide useful content until a scroll observer runs.

A narrated demonstration may need seconds to explain a sequence; a button press usually needs brief feedback. Treat short UI transitions and narrative motion differently. Reuse project timings and judge the actual interaction rather than enforcing one duration or curve on every component.

## Interaction details

- **Press states:** show immediate acknowledgement without moving surrounding layout. A small transform is one option, not a mandatory button style. Preserve visible focus and normal keyboard/click activation.
- **Anchored surfaces:** a popover may originate from its trigger; choose an origin that follows its actual placement. Centered dialogs can stay centered. Avoid exaggerated scale changes that distract from reading or distort text.
- **Tooltips:** use the existing accessible tooltip behavior. In a related group, the first hover can have a deliberate delay and later tooltips can appear promptly. Do not apply a mouse-only rule to focus behavior or rely on a tooltip for essential information.
- **Reversal and interruption:** retarget from the current state when a user rapidly toggles or reverses a gesture. Avoid queued timers, restarting from a hidden initial state, and exit logic that loses focus or leaves invisible click targets.
- **Grouped movement:** keep related parts together by default. Sequence only where order teaches a dependency or avoids a collision. Do not make a usable panel wait for a long child stagger.

Choose CSS transitions for simple state changes; use the project's animation tools when springs, shared layout, exits, or coordinated behavior justify them. Check the installed version and current official guidance before making API or acceleration assumptions. If custom focus, selection, or drag behavior is needed, first inspect existing accessible primitives; a fixed library shortlist does not justify replacing the project's system.

## Review or remove motion

Inspect the animation in context, including rapid input and reduced motion. Find the most consequential issue before retuning cosmetic values. Prefer a useful still state and direct access to essential content when movement is reduced. Respect a user's request to disable animation; an opacity fade is not universally required.

Before removing motion, inspect hidden initial styles, completion callbacks, unmount/focus timing, delayed pointer activation, timers, and layout shifts it may mask. The final state and interaction must work when the transition is skipped. Clean up only code and dependencies that are demonstrably unused within the authorized scope.

For observed stutter, distinguish actual traces from code-level suspicions. The `animation-performance` skill can handle a focused diagnosis when available. The `break-ui` skill can exercise content-dependent failures; neither is required for every small styling change.

Report defects separately from design judgment. Rank task failure and exclusion ahead of polish, and do not claim accessibility conformance or measured smoothness from an aesthetic review.

Adapted from Emil Kowalski's Design Engineering, Choreograph, and Remove Animations guidance. [Source and adaptation](aiforui-source.md); [MIT notice](../LICENSE.aiforui).
