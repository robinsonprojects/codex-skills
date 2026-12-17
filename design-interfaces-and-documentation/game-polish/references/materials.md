# Materials & Surfaces

| Term | When to use it and what to watch for |
|---|---|
| Albedo / Base Color | Store intrinsic surface color without fixed highlights or shadows that would move with the light. |
| Anisotropy | Stretch highlights along a brushed surface using a consistent tangent direction. |
| Clear Coat | Add a second glossy layer over paint to preserve a sharp varnish reflection. |
| Curvature Maps | Use convex and concave regions to seed wear or grime, then vary by exposure. |
| Decals | Place unique scuffs or signage locally without repainting the underlying wall. |
| Deferred Decals | Project marks into supported deferred material buffers when several surfaces share a stain. |
| Detail Normal Maps | Overlay fine grain near the camera and fade it before distant sparkle appears. |
| Detail Textures | Layer high-frequency pores or weave on top of broad color without increasing every texture size. |
| Displacement | Move vertices when a ridge must visibly change the silhouette. Check collision separately. |
| GGX / Microfacet BRDF | Choose a microfacet response with a GGX distribution for glossy highlights with broad tails. |
| Grime / Dirt Masks | Collect dirt below drips and in recesses while leaving frequently touched areas cleaner. |
| Height Maps | Encode relative relief for blending or offsetting a surface. Check the height convention. |
| Height-Based Blending | Let sand fill low gaps before covering stones so the boundary follows their relief. |
| Layered Materials | Stack distinct finishes such as mud over paint so each retains its own light response. |
| Material Blending | Transition between soil and gravel without an obvious boundary. Match their texture scale. |
| Mesh Decals | Fit thin geometry to curved trim when projected markings spill onto nearby faces. |
| Metallic / Roughness Workflow | Separate exposed metal from nonmetal coatings, then tune reflection width independently. |
| Micro-Displacement | Resolve very fine relief on close surfaces when the renderer can afford dense geometry. |
| Moss / Age Layers | Grow age variation in damp shaded regions to separate old masonry from recent repairs. |
| Multi-Scatter Energy Compensation | Restore light lost between rough microfacets when a single-scatter model darkens rough metals excessively. |
| Normal Maps | Perturb shading for dents and grooves that need no change to the outline. |
| Parallax Occlusion Mapping (POM) | March through height data for deep-looking brick joints on a flat wall. Test grazing views. |
| PBR (Physically Based Rendering) | Keep material response consistent as a prop moves from sun to shade. Compare under neutral light first. |
| Procedural Materials | Drive material variation from position or parameters for related props. Check repeatability and shader cost. |
| Roughness Maps | Paint variation in highlight spread where handling polishes a surface unevenly. |
| Screen-Space Subsurface Scattering | Approximate skin diffusion by filtering visible shading. Protect eyes and silhouette boundaries. |
| Sheen | Add soft glancing highlights to suggest the fibers of velvet or cloth. |
| Snow Accumulation | Favor upward-facing, sheltered surfaces for deposits and break coverage along paths. |
| Stochastic Texturing | Blend randomized texture samples on broad surfaces. Check contrast loss and seams. |
| Subsurface Scattering (SSS) | Spread light beneath the surface where skin or wax looks too hard. |
| Tessellation | Subdivide coarse patches where displacement needs more vertices. Watch for cracks between levels. |
| Texture Atlases | Pack small related textures together to share bindings. Pad borders against mip bleeding. |
| Texture Bombing / Anti-Tiling | Scatter or rotate local motifs to break a recognizable repeating stain on a wall. |
| Thin-Film Iridescence | Vary reflected color with angle and film thickness on bubbles or oily patches. |
| Tileable Textures | Cover broad ground seamlessly and inspect the result from far enough away to see repetition. |
| Translucency | Let light pass diffusely through thin curtains so a window still reads behind them. |
| Transmission | Model light crossing clear material when the background must remain visible through it. |
| Trim Sheets | Map recurring ledges and moldings onto reusable texture strips to unify modular buildings. |
| Triplanar Mapping | Blend three projections across steep cliffs to avoid stretching a single top-down texture. |
| Two-Sided Foliage Shading | Shade both sides of leaf cards so the canopy survives a reverse view. |
| Vertex Color Blending | Paint broad transitions directly on a mesh where vertex density supports the desired precision. |
| Wear & Tear / Edge Wear | Expose underlying finish only where traffic or handling plausibly rubs edges. |
| Weathering | Follow sun, rain and drainage direction when fading paint or streaking masonry. |
| Wetness / Rain Puddles | Tighten reflections on damp patches and collect standing water in low areas. |
