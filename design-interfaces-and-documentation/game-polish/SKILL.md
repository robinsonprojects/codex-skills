---
name: game-polish
description: Translate everyday feedback into specific visual, motion, sound and control choices for 2D or 3D games and real-time animated scenes. Use when building, reviewing, writing a game prompt or explaining game development techniques. Use for requests like “make it more realistic,” “this looks flat,” “movement feels floaty,” or “give it more weight.” Skip unrelated UI, game rules and backend work.
---

# Game polish

Use the vocabulary a developer or artist would need to reproduce the intended effect. Let the user describe it in everyday language.

Start with one moment the player sees, hears or controls. Identify what should stand out and what must stay readable. For an existing game, inspect that moment before diagnosing it. For a new build, choose a representative moment from the brief. Preserve the style, platform and control scheme. Believable pixel art may need only a well-timed pose and a few pixels of shadow.

Choose the smallest change that explains the effect. Consult the relevant rows of [the technique guide](references/techniques.md) when choosing terms or distinguishing similar symptoms. Pair each term with a concrete direction and an observable result. Use advanced features only where the renderer supports them and their cost fits the target device.

- **For a prompt**, write the direction directly into the requested prompt. Name the subject, where or when the effect happens, and how to tell it worked.
- **For a review**, prioritize the most distracting mismatch. If the evidence is a still, treat timing and responsiveness as open questions.
- **For a build or fix**, apply the choices in the existing workflow. Replay the same action at gameplay speed and inspect contact frames where needed. Check input response, visibility and frame time when affected. Say what you could verify.

## Choose a technique

For a symptom, start with the technique guide above. For a named term or a choice between methods, open only the relevant topic below. Explain the visible or audible difference in plain language before using the technical name. Treat brand names and “style” labels as examples. Confirm support before promising an implementation.

- **Movement and feedback** — [Game Feel](references/feel.md) · [Animation & Characters](references/characters.md) · [VFX & Physics](references/effects.md) · [Audio](references/audio.md)
- **Places and weather** — [World Building](references/world.md) · [Atmosphere & Sky](references/sky.md) · [Water](references/water.md) · [Foliage & Nature](references/foliage.md)
- **Light and visibility** — [Lighting](references/lighting.md) · [Shadows & Occlusion](references/shadows.md) · [Reflections](references/reflections.md) · [Ray Tracing & Path Tracing](references/rays.md)
- **Rendering and cost** — [Materials & Surfaces](references/materials.md) · [Geometry & Detail](references/geometry.md) · [Post-Processing & Camera](references/camera.md) · [Anti-Aliasing & Upscaling](references/sampling.md) · [Performance](references/performance.md)

For a build, a device constraint or an expensive effect, use [implementation choices](references/implementation.md) to select a practical approach, fallback and test. When the user asks for a definition, a short explanation and a concrete example usually suffice.

## Example

“Make the pier feel like it just rained.”

> Keep the boards matte under the awning. Use a roughness mask to break the lantern’s reflection into streaks on exposed boards. Put ripples only in standing water. As the camera turns, keep the gaps between planks and the edge of the pier easy to see.

For a side-scrolling sprite game, paint broken highlights on the exposed boards and animate a small ripple where a drip lands. Keep the collision edge crisp.
