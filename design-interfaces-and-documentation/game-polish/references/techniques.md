# Choose a technique by what the player notices

These are alternatives. Start with the row closest to the symptom and compare the same shot or action before adding another effect.

## Motion, controls and sound

| What feels wrong | Direction to try | Check in play |
|---|---|---|
| “My jumps get eaten.” | For a press just before landing, try input buffering. For a press just after leaving a ledge, try coyote time. Tune the two windows independently. | Test just inside and outside each window. Consume a press once. |
| “The jump floats.” | Trace takeoff, apex and descent. If the arc hangs too long, tune time to apex and fall acceleration. If the arc is right, try a short compression pose at contact and follow-through on loose clothing. | Compare tap and hold. Preserve intended platform reach and let the player move on landing. |
| “The feet skate.” | Match stride speed to ground travel first. Check animation blending and root motion in turns. Use foot IK (inverse kinematics) for uneven ground when a rig is available. | Track the planted foot relative to the surface through a full step, including on a moving platform. |
| “Breaking a crate feels weak.” | Time the sound and outward debris to the first frame of fracture. Try brief hit stop only if the game can tolerate a pause. | Repeat quickly. Feedback should stay clear with camera shake off and the next input should register. |
| “I can’t see where I’m going.” | Try camera look-ahead in the travel direction with gentle smoothing on reversal. | Sprint, stop and double back. Check for hidden landing spots and camera overshoot. |
| “The space sounds empty.” | Match footstep sounds to surface and contact. Place a spatial audio source at a landmark and blend reverb zones at doorways. | Walk from wood to stone and turn around. Listen for correct timing, direction and abrupt changes. |

## Light, surfaces and depth

| What looks wrong | Direction to try | Check in motion |
|---|---|---|
| “Everything looks evenly lit.” | Motivate a key light with a window or lamp. Add restrained bounce light on the dark side. For fixed scenery consider baked global illumination and light probes for moving actors. | Walk from light into shade. Keep the actor readable without flattening the shadows. |
| “Objects hover.” | Check actual ground contact and shadow bias first. Tighten contact shadows at the base or anchor a small painted shadow to the feet. Use ambient occlusion sparingly in creases. | Lift the object. The shadow should separate or soften with height. |
| “Everything looks plastic.” | Under the same light, vary roughness by material. In a physically based rendering (PBR) workflow, distinguish exposed metal from paint. Bevel prominent edges before adding fine normal maps. | Move the camera. Highlights should change shape across worn metal, paint and fabric. |
| “Reflections pop out.” | Check whether screen-space reflections lose the reflected object at the frame edge. Try a reflection probe fallback. Reserve planar reflections for a prominent flat surface when affordable. | Pan past the object until it leaves the screen while the reflective surface stays visible. |
| “The forest looks like a wall.” | Separate near and distant values with aerial perspective. Group ground cover by terrain. Vary wind phase and keep roots still. In 2D, use restrained parallax between depth layers. | Move sideways. Check for sliding roots and keep the path distinct from the backdrop. |
| “The water looks solid.” | Vary color with depth, strengthen grazing-angle reflections with Fresnel and start ripples at contact. Add foam where moving water meets rocks. | Follow the shoreline at low and high angles. Check depth cues and ripple origins. |
| “I get lost in the scene.” | Build a value hierarchy around the route. Use leading lines, a consistent scale reference and set dressing that suggests what happened here. | Check the silhouette of the exit from player height, including in grayscale. |

## Camera and performance

| Symptom | Direction to try | Check |
|---|---|---|
| Bright lights erase detail | Set exposure and tone mapping before bloom or color grading. Keep depth of field clear of playable targets. | Move from a dark interior to daylight and back. Watch the route during exposure changes. |
| Thin edges shimmer or moving objects leave trails | For distant texture shimmer, inspect mipmapping. For trails with temporal anti-aliasing, inspect motion vectors and compare with temporal accumulation disabled. | Replay a slow pan and a quick turn. Compare edge stability and detail at the intended resolution. |
| The scene slows down after polish | Profile the same busy view against the frame budget. Consider instancing for repeated draw calls, level of detail for distant geometry or less overlapping transparency for overdraw. | Compare frame times on the same device. Check for visible popping or missing feedback after the change. |
