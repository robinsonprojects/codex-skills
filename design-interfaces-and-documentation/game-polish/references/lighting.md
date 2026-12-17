# Lighting

| Term | When to use it and what to watch for |
|---|---|
| Baked GI | Precompute bounce in stable environments to free frame time for gameplay. |
| Bent Normals | Aim environment sampling toward the least blocked direction in deep recesses. |
| Bounce Card / Fill Light | Lift only the unlit side of a face while retaining the key light’s direction. |
| Clustered Forward / Deferred Lighting | Group lights by screen region and depth in busy interiors so each sample evaluates fewer lights. |
| Color Bleeding | Carry some wall color into nearby neutral surfaces to connect them visually. |
| DDGI (Dynamic Diffuse Global Illumination) | Update visibility-aware irradiance probes as lights move. Check for delayed bounce behind doors. |
| Directional Light | Model a distant sun with parallel illumination and consistent shadow direction. |
| Emissive Lighting | Make signs appear luminous. Verify nearby surfaces receive light or add a matched local source. |
| Global Illumination (GI) | Account for bounced light when shaded walls look disconnected from the room. |
| HDRI Environment Lighting | Use a high dynamic range panorama when bright windows should shape highlights. |
| IES Light Profiles | Apply a measured intensity pattern when the wall wash must match a particular fixture. |
| Image-Based Lighting (IBL) | Light a subject from an environment map to anchor it in its surroundings. |
| Irradiance Volumes | Interpolate a field of diffuse light where moving objects cross large spaces. |
| Kelvin Color Temperature | Separate warm lamps from cool daylight while keeping camera white balance consistent. |
| Light Functions / Gobos / Cookies | Project a pattern through light to suggest blinds or leaves without modeling each opening. |
| Light Leaking Prevention | Check wall thickness, probe placement and shadow bias when bright seams cross sealed rooms. |
| Light Portals | Guide supported renderers toward small openings to reduce noise in sky-lit rooms. |
| Light Probes | Sample surrounding illumination along a moving actor’s route through baked scenery. |
| Lightmaps | Store static surface lighting in textures. Give islands padding to prevent seam stains. |
| LTC Area Lights | Use linearly transformed cosines to approximate glossy response to polygonal emitters efficiently. |
| Lumen-style Hybrid GI | Combine screen traces with scene tracing when a moving camera reveals previously hidden bounce. |
| Many-Light Sampling | Sample likely contributors when evaluating every nearby emitter costs too much. |
| MegaLights-style Stochastic Lighting | Sample a limited set of direct light rays among many local emitters. Inspect noise in motion. |
| Motivated Lighting | Align even hidden fill lights with plausible sources so faces belong in the scene. |
| Multi-Bounce Indirect Light | Allow successive bounces to lift deep interiors. Watch saturated walls for excessive tint. |
| Physical Sun & Sky | Couple sun elevation and sky color for a coherent changing horizon. |
| Physically Based Light Units (Lux, Lumens, Candela) | Match fixture output in lumens, directional intensity in candela and illumination at a surface in lux. |
| Point / Spot / Rect / Area Lights | Choose a point for a bulb, a spot for a cone and an extended source for broad highlights. |
| Practical Lights | Place visible lamps where players need to understand the source of illumination. |
| Radiance Cache | Reuse estimates of incoming light across nearby samples. Check newly revealed surfaces for stale light. |
| Real-time GI | Recompute indirect light when moving a door should change the room beyond. |
| ReSTIR | Reuse weighted light candidates across pixels and frames in dense lighting. Check rapid light changes. |
| Rim Light | Trace a narrow bright edge where a subject merges with a dark backdrop. |
| Screen-Space GI (SSGI) | Estimate bounce from visible pixels for local detail. Pan past a bright object to expose missing information. |
| Sky Light | Use the sky as broad fill for outdoor shadows. Preserve directional contrast. |
| Skylight Occlusion | Mask sky contribution under roofs so indoor corners stay sheltered. |
| Spherical Harmonics (SH) Lighting | Encode broad directional light compactly for diffuse probe lighting. Keep sharp reflections separate. |
| Surfel GI | Cache bounce on small surface samples when lighting should follow irregular geometry. |
| Three-Point Lighting | Separate key, fill and rim roles for a readable character portrait. |
| Tiled Lighting | Build light lists per screen tile when many small lights affect limited areas. |
| Time-of-Day Lighting | Coordinate sun angle, sky, shadow direction and exposure through dawn and dusk. |
| Voxel GI (VXGI) | Trace through a voxel representation for broad bounce. Check thin walls against the voxel size. |
