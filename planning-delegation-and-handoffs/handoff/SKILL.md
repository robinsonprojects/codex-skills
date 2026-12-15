---
name: handoff
description: Preview a one-way copy of a complete project to an explicit local or mounted destination. Apply a reviewed transfer only when requested. Use for moving work between machines or folders.
---

# Project handoff

Start with a preview. Resolve the source, destination, direction and sharing boundary from the request. Ask for a destination if none is given. No cloud provider is assumed. A request for a handoff note or selected files does not call for a full-tree copy.

## Preview

Inspect relevant project guidance and, for Git projects, report uncommitted work. Use Python 3.10+ and the helper from this skill's directory. Use `--destination` for an exact folder or `--destination-root` for a parent under which the helper appends the project name. Resolve both paths before proceeding.

```sh
python3 scripts/handoff_sync.py --source "/path/to/project" --destination "/path/to/target" --json
```

Review the entire plan. This operation includes hidden, ignored and untracked files, symlinks and Git history. Describe those consequences for cloud or shared destinations. A clean credential-name check cannot establish that contents or history are safe to share. Check project restrictions and sharing scope. If only a subset is appropriate, stop the full-tree workflow.

- **Copy** contains new and changed entries. Check the direction, resolved folders and file counts.
- **Destination only** entries stay in place by default.
- **Conflicts** include newer destination content or incompatible types. Incompatible types block the entire transfer. Resolve them separately and preview again. Only overwrite newer files with explicit approval.
- **Sensitive or special files** block the transfer. Report paths without opening credential files. Never override that block.

## Apply and verify

Only for an authorized complete transfer to this destination, repeat the preview command with `--apply`. For a cloud destination the request must cover the entire project and cloud location. Never infer upload permission from a preview request. Keep destination-only files unless the user explicitly confirms deletion of the previewed entries for an exact mirror with `--delete`. Reserve `--force-overwrite-newer` for specifically approved conflicts. Re-preview if anything changes before applying.

Do not commit or push. After applying, rerun the preview and verify no pending copies or conflicts. Report copied, preserved and unresolved entries, including recovery paths after partial failure. A matching local folder alone cannot confirm remote delivery or availability on another machine.
