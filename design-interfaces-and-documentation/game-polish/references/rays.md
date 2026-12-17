# Ray Tracing & Path Tracing

| Term | When to use it and what to watch for |
|---|---|
| Blue Noise Sampling | Distribute sample error as fine irregular noise when regular patterns cause visible bands. |
| BVH (Bounding Volume Hierarchy) | Group bounds hierarchically so a ray can skip entire groups of missed primitives. |
| Denoising | Filter noisy low-sample lighting without smearing moving details. Compare a moving edge. |
| Hardware Ray Tracing | Use device acceleration for costly visibility queries only on supported targets. Keep a raster path. |
| Importance Sampling | Favor directions likely to contribute light to reduce variance for a fixed ray count. |
| NRD-style Denoising | Match a real-time ray denoiser to its signal and required guides. Check motion and depth alignment. |
| Path Tracing | Use a converged multi-bounce image as a reference for judging a cheaper gameplay frame. |
| Ray Queries / Inline Ray Tracing | Issue intersection tests inside an existing shader for localized visibility such as a contact ray. |
| RT Caustics | Use specialized light transport for concentrated patterns under curved glass or water. |
| RT Global Illumination (RTGI) | Trace indirect paths for changing geometry when baked bounce no longer matches the scene. |
| RT Reflections | Budget rays for prominent curved or offscreen reflections and approximate rough distant ones. |
| RT Shadows | Sample light visibility for moving blockers where map resolution limits become visible. |
| RT Translucency | Trace through glass where layered surfaces expose missing background detail. Limit recursion. |
| SVGF / Temporal Denoiser | Use history and variance-guided filtering for sparse samples. Reject history on newly exposed pixels. |
| TLAS / BLAS | Separate scene instances from mesh acceleration data so moving a rigid prop can reuse its mesh. |
