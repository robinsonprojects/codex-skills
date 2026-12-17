# Animation & Characters

| Term | When to use it and what to watch for |
|---|---|
| Additive Animation | Layer breathing or small head turns over a base pose without replacing the walk cycle. |
| Animation Blending | Blend compatible poses across state changes. Match foot phase before extending the transition. |
| Blend Shapes / Morph Targets | Interpolate sculpted shapes for expressions or joint corrections. Inspect combined extremes. |
| Blend Spaces | Interpolate clips by speed and direction for smooth changes from a walk to a diagonal run. |
| Cloth Simulation | Anchor fabric at seams and test fast turns against collision shapes for clipping. |
| Control Rig | Expose animator-friendly handles for correcting a pose while watching the shot. |
| Eye Shading | Separate corneal highlights from iris detail to keep gaze readable through head turns. |
| Facial Animation | Time eyes, jaw and brows to speech and intent. Check the pose in a silent replay. |
| Foot IK / Foot Placement | Align planted feet with slope and stair height while keeping the pelvis within leg reach. |
| Full-Body IK | Distribute a reach through hips, spine and limbs when the shoulder alone cannot reach naturally. |
| Hair / Groom | Design clumps and flow to preserve the hairstyle silhouette across viewing distances. |
| IK (Inverse Kinematics) | Solve a joint chain toward a target so a hand stays on a moving rail. |
| Motion Matching | Select recorded poses by current movement and intended trajectory when a rich clip library is available. |
| Motion Warping | Adapt a clip to a nearby goal such as a ledge while preserving approach timing and hand contact. |
| Physical Animation | Drive simulated limbs toward animated targets for a push that yields and recovers. |
| Procedural Animation | Compute poses from changing conditions for responsive leaning or looking at nearby objects. |
| Ragdoll | Let constrained body segments settle under gravity during a tumble. Plan a stable return to control. |
| Retargeting | Map movement between skeletons and recheck hand and foot contact when proportions differ. |
| Root Motion | Let the clip drive travel for a precisely choreographed step. Avoid applying controller displacement twice. |
| Secondary Motion | Delay loose elements behind a primary action and let them settle without dragging the main pose. |
| Skeletal Animation | Drive a deforming mesh from a joint hierarchy and test skin weights at extreme bends. |
| Skin Shading | Balance soft subsurface light with surface highlights so a face retains texture under side light. |
| State Machines | Define valid pose transitions and exit conditions so a canceled action cannot trap locomotion. |
| Strand Hair | Use individual fibers for close portraits when shading cost fits. Compare with cards at gameplay distance. |
