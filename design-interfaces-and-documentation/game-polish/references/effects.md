# VFX & Physics

| Term | When to use it and what to watch for |
|---|---|
| Debris | Match fragments to the broken material and cap their lifetime to keep the route visible. |
| Destruction | Define which parts can break and how collision and navigation change after collapse. |
| Flipbook Textures | Play pre-rendered frames on a card for complex smoke at a predictable simulation cost. |
| Fluid Simulation | Model interacting flow where obstacles must redirect liquid. Use authored motion for distant water. |
| Fracture | Divide a breakable prop along plausible seams so pieces communicate material thickness. |
| GPU Particles | Simulate large independent swarms on the GPU when CPU updates are costly. Check fill rate. |
| Impact Effects | Trigger particles and sound at the collision point on the contact frame. Scale by relative speed. |
| Niagara-style VFX | Organize reusable emitters around shared parameters and events so one collision can drive several coordinated effects. |
| Particle Systems | Emit short-lived elements for spray, sparks or pollen. Tune rate and lifetime to the source size. |
| Rigid Body Physics | Use constrained, nondeforming bodies for rolling crates or falling blocks. Test resting contact. |
| Screen-Space Effects | Use image-space distortion for a brief heat pulse when it only affects the visible background. |
| Smoke / Fire Simulation | Advect heat and density for a plume that curls around obstacles. Check wind and light timing. |
| Soft Body | Simulate deformation and recovery for compressible objects whose shape affects contact. |
| Soft Particles | Fade particle edges against scene depth to hide hard intersections with terrain. |
| Vehicle Physics | Tune tire grip, suspension travel and weight transfer together. Check braking and tight turns. |
