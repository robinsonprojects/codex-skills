# Geometry & Detail

| Term | When to use it and what to watch for |
|---|---|
| Bevel / Chamfer Edges | Catch narrow highlights on hard corners so manufactured props have a readable edge. |
| Billboards | Face a simple card toward the camera for distant sprites or particles. Check steep angles. |
| Distance Culling | Fade tiny props beyond useful viewing range while retaining navigation cues. |
| Frustum Culling | Skip objects outside the view volume. Expand bounds for animated vertices. |
| GPU-Driven Rendering | Move visibility and draw preparation to the GPU when CPU submission limits the scene. |
| Hi-Z Occlusion | Use a depth pyramid to reject hidden bounds in dense scenes. Watch rapid camera cuts. |
| Hierarchical Instanced Meshes | Group repeated meshes spatially so distant or hidden regions can be skipped together. |
| HLOD (Hierarchical LOD) | Replace distant groups of buildings with shared proxies when individual objects cost too many draws. |
| Impostors | Replace distant complex objects with captured views when the shape occupies few pixels. |
| Indirect Draw | Let a generated argument buffer supply draw counts after culling without a CPU readback. |
| Instancing | Draw many copies of one mesh with varied transforms for repeated lamps or trees. |
| Kitbashing | Recombine existing compatible parts to prototype varied shapes. Align scale and surface finish. |
| Level of Detail (LOD) | Swap to simpler meshes as projected size shrinks. Check the switch during approach. |
| Mesh Simplification | Reduce triangles on flat or hidden regions first to preserve recognizable contours. |
| Meshlets / Cluster Culling | Cull small groups of triangles before shading dense meshes with limited visible area. |
| Mipmapping | Sample smaller texture levels at distance to suppress shimmer and reduce bandwidth. |
| Modular Assets | Build repeatable sections with consistent pivots and dimensions so corridors join cleanly. |
| Occlusion Culling | Avoid drawing hidden objects behind substantial blockers. Test sudden reveals through doors. |
| Octahedral Impostors | Select and blend captures by view direction when orbiting distant trees reveals flat cards. |
| Runtime Virtual Texturing | Cache landscape shading in tiles for repeated terrain sampling. Check updates after edits. |
| Silhouette Detail | Spend geometry on the outline that distinguishes a landmark at gameplay distance. |
| Smoothing Groups | Separate normals at hard creases while smoothing continuous curves to remove false seams. |
| Streaming | Load an upcoming area before the player crosses its boundary. Test fast traversal. |
| Texture Streaming | Prioritize sharp mip levels for nearby subjects and inspect fast turns for slow resolution recovery. |
| Virtual Geometry (Nanite-style) | Stream and select fine geometric clusters where supported for dense static forms. Check fallback meshes. |
| Virtual Texturing | Page only visible regions of huge textures when full residency would exceed memory. |
| Weighted Normals | Favor broad face normals across bevels to keep large panels looking flat. |
