# Choreography for explanatory mechanisms

Read when several parts move together or the explanation becomes hard to follow. Start from the existing model and motion implementation; preserve the mechanism's physical or stated analogy relationships.

Identify the subject the viewer should follow, the parts that carry it, and the readouts that reveal its state. Leave unrelated structure still. Move parts together when they are one assembly; sequence movements only where the order explains a real dependency. Identical repeated movements can be correct for a periodic machine: do not vary them merely to look organic.

Derive supporting motion from model events or phase, not unrelated decorative delays. For example, a queue count changes when the model enqueues an item, not when an independently timed number animation happens to finish. Visual interpolation may soften a change, but the authoritative displayed value and caption must remain consistent with the model.

Use a shared clock and explicit state/phase for overlapping steps. If the user changes an input, scrubs, pauses, resets, or reverses midway, cancel or retarget obsolete visual work. A late completion callback must not advance a reset mechanism. Test at least one interruption and reconstruction from the same model state.

Keep controls available while the explanation moves. Do not apply menu-like duration limits or blanket bans on keyboard-triggered motion to a mechanism the user intentionally steps through. Under reduced motion, remove automatic movement and provide a useful still view, direct step changes, and accessible model-derived readouts, following this skill's existing accessibility requirements.

Inspect beginning, meaningful handoff, and settled states. Look for stretched text, accidental part collisions, competing focal movement, and resets without a cause. Review at the delivered size as well as the mechanism close-up. If a multi-part transition stutters, inspect node updates and paint/layout cost rather than deleting the explanatory motion by default.

Adapted from Emil Kowalski's Choreograph guidance with Anatomy-specific model and verification constraints. [Source and adaptation](aiforui-source.md); [MIT notice](../LICENSE.aiforui).
