# From a term to a working change

Choose a moment that can fail. “Read the next platform during a fast turn” is testable. “Improve graphics” leaves the effect and its cost undefined.

## Work within the project

Inspect the actual engine version, renderer or pipeline, device class, controls and art direction. For a prompt without a project, state the assumption that changes the choice. Check current support for version-specific features before giving exact settings. Keep existing dependencies unless the task calls for a change.

| Context | First choice | Escalate when |
|---|---|---|
| Pixel art or sprite platformer | Place an authored contact pose, align the shadow and snap the rendered sprite to the intended pixel grid. Keep simulation movement continuous. | Missed presses in a timing trace call for input handling. Avoid masking them with extra frames of animation. |
| Mobile or browser 3D | Start with baked lighting for fixed surfaces, a local probe for gloss and one important shadow. Test touch response and a sustained busy scene. | A moving light changes the objective or reading of the scene. Try a bounded dynamic light before scene-wide dynamic bounce. |
| Large 3D scene | Keep a stable landmark and test the fastest route across a streaming boundary. Check geometry, textures and collision together. | A trace shows which resource arrives late. Prefetch that resource or reduce distant detail before increasing all budgets. |
| Desktop or console with advanced rendering | Compare the existing raster result with one optional effect on the same camera path. Gate it on supported hardware and renderer configuration. | A visible issue survives the cheaper method and the measured cost fits. For an offscreen mirror subject, compare a planar pass against scene tracing. |
| Cinematic or offline shot | Lock the camera path and timing. Use a high-quality reference frame to judge bounce, reflection and exposure. | Motion reveals flicker, sliding contact or focus errors. Review sequences at delivery speed as well as individual frames. |

## Separate similar symptoms

- **A jump feels late.** Record press, first simulation response, takeoff pose and presented frame. If a valid press waits on an animation, shorten the delay. If the press predates landing, try a short buffer. If the player already left the ledge, evaluate coyote time. Retest the boundary on both sides and prevent double jumps from one press.
- **A foot slides.** Track the contact point relative to the supporting surface from plant to toe-off. Match stride to travel before adding IK. On a moving platform the planted foot should travel with it. Inspect the transition into a turn.
- **The room looks flat.** Pick a light source, remove competing fill and check subject separation. If the floor still looks wrong, compare material roughness under that same light. Only then consider a different bounce method.
- **Water looks like glass.** Keep the bank visible at steep viewing angles, emphasize reflected sky at shallow angles and start a ripple at contact. For a 2D scene, animate highlight bands and a short ring sprite. Use simulated waves only if their movement matters.
- **A cue is missed.** Align sound and motion to the same event. Repeat with audio muted, haptics absent and shake reduced. Keep essential information perceivable in each case.

## Decide whether the change earned its cost

Use the requested target if supplied. At 60 frames per second the interval is about 16.7 ms and at 30 it is about 33.3 ms. These are examples for the whole frame. The available time for an added effect depends on the measured bottleneck.

Compare the same action, resolution, quality preset and device before and after. Check a cold encounter for loading stalls and a repeated run for sustained cost. Inspect slow frames as well as the median. CPU and GPU work can overlap, so use their timelines to identify what delays presentation.

If the scene misses its budget, match the fallback to the evidence. Reduce transparent overlap for fill cost, batch repeated props for submission cost or reduce resident detail for memory pressure. Lowering resolution may leave a CPU bottleneck unchanged. Recheck the original visible goal and input response. Report untested targets explicitly.
