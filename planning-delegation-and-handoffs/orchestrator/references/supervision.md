# Optional supervisor protocol

Use a supervisor when a coherent group of workers will need repeated technical review, dependency management, or corrective prompts while the coordinator has other valuable work. A supervisor that only forwards status adds little value. Normally allow only one supervisor layer.

The coordinator chooses the work graph and remains responsible for final integration. Prefer coordinator-created workers with their IDs handed to a supervisor. This keeps task count and ownership visible. A supervisor may create workers only when its assignment explicitly delegates a concrete creation quota, allowed models, approved work units, and paths, and the current tool rules permit creation. It may not create supervisors or expand scope. No recursive worker factories.

Give the supervisor:

- A bounded group outcome and acceptance rubric.
- Actual worker IDs, types, hosts, model constraints, owned paths, and dependencies.
- Authority to inspect artifacts and issue focused corrections within scope, plus retry and creation limits.
- Its own report location; it must not edit the coordinator ledger or shared integration files.
- A requirement to return per-worker results, verified evidence, open failures, and suggested integration order.

Check control reachability first. Subagent IDs and task IDs are different namespaces, and a separate task cannot be assumed to see subagents in another task's tree. A separate-task supervisor should usually supervise separate tasks it can inspect. A subagent supervisor may address accessible agents using their canonical names, subject to shared slot limits; verify tool reachability rather than assuming siblings are inaccessible or separate task trees are shared. If the tools do not support the intended control path, let the supervisor review saved artifacts while the coordinator sends messages; label that arrangement accurately.

Assign exactly one active controller for each worker. Once delegated, the coordinator monitors the supervisor and avoids duplicate worker prompts. To take over, explicitly transfer ownership and ensure the supervisor has stopped issuing corrections. Read-only coordinator inspection remains allowed.

The supervisor should continue through review and bounded correction until workers are ready for coordinator acceptance or a blocker needs escalation. Do not accept self-reported "done" as proof. Do not repeatedly prompt a worker after the same failure; return the evidence and recommend narrowing scope, using an allowed stronger model, or coordinator takeover.

Supervisors require active execution or an explicitly configured automation, just like coordinators. They are not permanent background services. If a supervisor finishes prematurely, the coordinator can send a concrete follow-up to resume it; if it is unavailable, the coordinator resumes monitoring from its saved report and worker IDs.
