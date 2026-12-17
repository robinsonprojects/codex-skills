# Reflections

| Term | When to use it and what to watch for |
|---|---|
| Box-Projected / Parallax-Corrected Cubemaps | Correct local reflection direction against room bounds when walls appear to slide on counters. |
| Fresnel | Strengthen grazing reflections on water or varnish so edge views differ from overhead views. |
| Glossy Reflections | Broaden reflected forms with surface roughness to distinguish satin finishes from mirrors. |
| Hi-Z SSR | Skip empty regions using a depth hierarchy when long screen-space rays dominate cost. |
| Hybrid Reflections (SSR + RT Fallback) | Spend scene rays on screen misses. Match brightness and roughness across the handoff. |
| Planar Reflections | Render a mirrored view for a hero mirror or calm lake if another view fits the budget. |
| Ray-Traced Reflections | Trace scene geometry when curved surfaces must reflect objects behind the camera. |
| Reflection Captures | Record the surroundings of a static space for reuse. Refresh after large lighting changes. |
| Reflection Probes | Sample local environment maps for glossy objects as they move between rooms. |
| Screen-Space Reflections (SSR) | Trace visible scene depth for wet floors. Provide a fallback when the reflected subject leaves view. |
| Specular Anti-Aliasing | Filter fine normal variation or raise effective roughness when tiny highlights sparkle in motion. |
| Specular Highlights | Use the size and motion of bright lobes to communicate curvature and finish. |
| Stochastic SSR | Sample varying reflection directions to approximate rough surfaces. Inspect temporal noise. |
