# Performance

| Term | When to use it and what to watch for |
|---|---|
| Async Compute | Overlap independent compute and graphics work only when a timeline shows spare capacity and a net gain. |
| Bindless Rendering | Index resources from shaders where repeated binding changes constrain submission. Verify device limits and resource lifetimes. |
| Draw Call Batching | Group compatible submissions to cut CPU overhead. Check that larger batches still cull efficiently. |
| Frame Budget | Divide 1000 milliseconds by the target refresh rate for the frame interval. Track slow frames as well as averages. |
| GPU Profiling | Time individual rendering passes on the target device before deciding which visual feature to reduce. |
| Memory Streaming | Prioritize assets that will become visible soon and measure peak residency during transitions. |
| Overdraw Reduction | Trim overlapping transparent layers when dense particles or foliage repeatedly shade the same pixels. |
| PSO Precaching | Prepare anticipated pipeline state objects before first use when a new effect causes first-frame hitches. |
| Render Graph | Declare pass inputs and outputs so the renderer can order dependencies and reuse temporary storage safely. |
| Shader Caching | Reuse compiled shader results to reduce repeat stalls. Compare a cold start with a warmed run. |
| Variable Rate Shading | Reduce shading frequency in low-detail areas on supported hardware. Protect fine edges and text. |
