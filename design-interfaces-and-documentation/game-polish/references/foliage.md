# Foliage & Nature

| Term | When to use it and what to watch for |
|---|---|
| Alpha-to-Coverage | Use multisample coverage for cutout edges on a compatible MSAA path. Inspect fine grass. |
| Biome Rules | Tie species and density to moisture, elevation or shade to explain changes across a landscape. |
| Dithered LOD Transition | Crossfade detail levels with a coverage pattern when the renderer can resolve it without sparkle. |
| Foliage Translucency | Transmit some light through thin foliage so the shaded side keeps its color. |
| Foliage Wind Animation | Move large branches slowly and leaf tips faster while keeping the trunk rooted. |
| Grass Instancing | Reuse small blade clusters across visible terrain and thin them gradually with distance. |
| Grass Interaction | Bend stems away from moving feet and restore them gradually after passage. |
| Ground Cover | Cluster low plants near plausible anchors and leave traversable paths clear. |
| Landscape Layers | Separate editable terrain contributions such as trails and erosion for targeted revisions. |
| Leaf Backlighting | Accent leaves between viewer and sun while keeping veins and stems darker. |
| Pivot Painter | Use encoded pivots and hierarchy data for branches that rotate from their joints. |
| Procedural Scattering | Distribute plants with spacing and slope constraints. Use a stable seed to reproduce edits. |
| Rocks & Debris Scattering | Collect fragments below cliffs or along runoff lines to suggest how they arrived. |
| Terrain Blending | Blend exposed rock and soil along slope changes to hide mesh intersections. |
| Tree Impostors | Replace distant crowns with captured views and match their brightness to nearby trees. |
| Vertex Wind | Bend mesh vertices by height or a painted mask to animate many plants cheaply. |
