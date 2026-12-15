# Review the relationships between moving parts

Use for multi-part scenes or a final motion pass alongside Stageshow's existing story, motion, and rehearsal references. Keep the product's identity, the selected story, and the visible result as the starting point.

Identify the lead action and which elements support it. Related parts usually move together; use an ordered handoff only when it explains cause and effect or prevents rich views from colliding. Quiet background content does not need its own entrance. Avoid a full container entrance followed by an unnecessary second entrance for all its content.

Attach secondary changes to the moment that causes them: the click, arrival, accepted input, or model result. Use the existing scene timeline and Act APIs rather than independent timers. Keep cursor contact, press state, resulting content, and dependent values coherent. Repeated uniform motion can be right when it represents a periodic process; variation is not a quota.

Preserve readable time for the payoff. Short UI feedback and a product story have different pacing requirements. Do not shorten an explanatory sequence to a menu's duration or add motion to every label to fill time. Reset with a visible cause or a coherent loop seam, following the existing rehearsal rules.

Probe pause/restart, repeat play, and interruption at meaningful handoffs where the host allows them. Cancel obsolete callbacks so they cannot advance a restarted scene. Reduced motion uses the useful poster or stepped states rather than a rapidly compressed loop. Hidden/offscreen scenes should not consume resources indefinitely.

Film and inspect the actual delivered crop at desktop and compact sizes, including intermediate handoffs and the reset seam. Check for stretched text, masked controls, accidental simultaneous leads, and state that changes before its visible cause. If the motion stutters, use profiling to inspect the affected scene; `animation-performance` can help when available. A static screenshot or code review does not establish smooth playback.

This is an illustrative scene. Keep authored demo actions distinguishable from a real service operation and do not describe its animation as proof that an external system performed the depicted action.

Adapted from Emil Kowalski's Choreograph guidance. [Source and adaptation](aiforui-source.md); [MIT notice](../LICENSE.aiforui).
