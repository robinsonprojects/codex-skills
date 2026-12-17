# Shadows & Occlusion

| Term | When to use it and what to watch for |
|---|---|
| Ambient Occlusion (AO) | Reduce diffuse ambient fill in tight creases. Check for double darkening against baked shading. |
| Baked AO | Precompute stable crevice shading for static props that lack runtime occlusion. |
| Capsule Shadows | Approximate a moving character’s soft shadow with bone-aligned volumes under diffuse lighting. |
| Cascade Blending | Fade between shadow ranges when a sharp quality change follows the camera. |
| Cascaded Shadow Maps (CSM) | Split a long camera range to retain finer sun shadows near the player. |
| Cloud Shadows | Project moving cloud cover onto terrain to break up a uniform sunlit expanse. |
| Contact Shadows | Anchor small objects where broad shadows miss the narrow gap underneath. |
| Distance Field AO | Use a scene distance field for broad skylight occlusion around buildings beyond the screen. |
| Distance Field Shadows | Use a distance field for soft occlusion from large forms. Inspect thin geometry. |
| GTAO | Estimate diffuse occlusion from visible horizons when broad creases need plausible falloff. |
| HBAO+ | Try this horizon-based screen-space variant where supported for grounding detailed props. |
| Horizon-Based Occlusion | Estimate blocked sky from surrounding elevation angles on terrain or in a depth buffer. |
| Micro-Shadowing | Attenuate direct light in fine surface recesses when normal detail looks overly bright. |
| PCF Soft Shadows | Average depth comparisons to soften jagged shadow edges at modest cost. |
| PCSS (Percentage-Closer Soft Shadows) | Estimate blocker distance so shadows broaden as a receiver moves away from a caster. |
| Ray-Traced AO (RTAO) | Trace short rays when offscreen geometry must occlude ambient light around moving objects. |
| Ray-Traced Shadows | Trace visibility toward an extended light when accurate penumbrae matter in close shots. |
| Screen-Space Shadows | Trace visible depth for fine local shadows. Check objects crossing the frame boundary. |
| Shadow Bias / Slope Bias | Balance depth offset against self-shadow speckles and detached shadows on grazing slopes. |
| Shadow Maps | Compare depth from the light to shade opaque surfaces. Fit the covered region to limit aliasing. |
| Specular Occlusion | Suppress implausible environment highlights inside blocked cavities without dulling exposed metal. |
| SSAO | Estimate nearby occlusion from screen depth for inexpensive contact detail. Watch silhouettes for halos. |
| Virtual Shadow Maps | Allocate detailed shadow pages on demand in dense worlds. Check cache churn with moving foliage. |
