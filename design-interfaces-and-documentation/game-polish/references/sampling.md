# Anti-Aliasing & Upscaling

| Term | When to use it and what to watch for |
|---|---|
| DLSS | Evaluate NVIDIA super resolution on compatible devices when shading at full resolution costs too much. Provide an alternative. |
| Dynamic Resolution | Adjust internal resolution under variable GPU load while keeping the interface at output resolution. |
| Frame Generation | Interpolate display frames on compatible systems. Measure base simulation rate and input latency separately. |
| FSR | Choose a supported AMD upscaling mode. Verify whether that version needs temporal inputs before wiring it in. |
| FXAA | Use a low-cost image filter for jagged edges and check that small details stay sharp. |
| Jitter | Offset projection samples by subpixel amounts for temporal accumulation. Keep interface graphics stable. |
| Motion Vectors | Encode screen displacement for moving geometry and the camera so earlier samples align correctly. |
| MSAA | Use multiple coverage samples to smooth geometry edges where memory allows. Test shader shimmer separately. |
| SMAA | Use neighborhood pattern recognition for thin line edges when a spatial pass suits the budget. |
| TAA (Temporal Anti-Aliasing) | Accumulate offset samples over time for stable edges. Examine moving silhouettes for trails. |
| Temporal Reprojection | Map earlier samples into the current view. Drop stale history at camera cuts and newly revealed areas. |
| TSR (Temporal Super Resolution) | Reconstruct a larger image from lower-resolution frames and history on supported renderers. Check disocclusion. |
| XeSS | Try Intel temporal reconstruction on supported hardware. Check jitter and moving-object vectors for ghosting. |
