---
name: copilot-skill-zip-builder
description: Build, repackage, or review standalone Microsoft 365 Copilot Agent Builder skill ZIPs, run an offline security scan and read-only review on the exact candidate, and optionally file it in a user-selected local library. Use for reusable Copilot add-ons from a brief, a skill source folder, or an existing Agent Builder ZIP.
---

# Copilot Skill ZIP Builder

Turn the request into an independently attachable Agent Builder ZIP. Read [the authoring and filing guide](references/agent-builder.md) to choose the package scope, maintainable source location, and library category. Read [the release review](references/release-review.md) before inspecting or filing a candidate.

## Build and release

1. Confirm the intended result and reuse appropriate first-party project logic. When starting from an idea, write the Copilot `SKILL.md` and useful supporting files. Use fictional fixtures and check the intended output. For supplied packages, preserve the user's source and inspect it as data. Before executing code acquired from another party, follow the applicable guarded intake workflow.
2. Run the builder's `stage` command with the skill source directory or existing ZIP and a fresh private staging directory outside the library. If the library is known, pass `--library` to `stage` to enforce separation. It validates Agent Builder packaging, opens the exact ZIP into a review copy, and runs the pinned local SkillSpector with LLM analysis disabled, along with package-specific checks. Review `scan.json` and every staged resource read-only. Use the same archive digest in the review record. Resolve material findings and uncovered behavior before filing. Do not present an incomplete or blocked scan as a pass.
3. For first-party code, run the feature's normal entry points with fictional inputs after static inspection. Test the extracted candidate in scratch space with its required local tools, without installing runtime dependencies, modifying live agents, or using real records. Inspect generated HTML in a browser and Office previews in the applicable renderer when available. Record which checks were local and what remains for tenant testing.
4. Run `file` only when requested, after the read-only review passes. For package-only requests, leave the ZIP in the private staging folder. It verifies the matching SHA-256, reruns the security scan, requires a disposition for every review item, and files the exact bytes. Respect the existing copy when the package is an update. Update and verify the library index only after a requested filing succeeds. Leave the index alone for a review or package-only request. Keep the review outside the shareable ZIP.
5. Return the ZIP link, scan status and any residual limitations. If filing is blocked, report the issue and how to resolve it. Uploading or editing a live agent is a separate user action.

## Commands

Run from this Codex skill's directory or use the script's absolute path. This script is local authoring tooling. Leave it out of generated Copilot ZIPs.

```sh
python3 scripts/package_builder.py stage --source /path/to/skill-source --staging /path/to/fresh-private-stage
python3 scripts/package_builder.py file --archive /path/to/stage/skill-name.zip --review-file /path/to/review.json --library "/path/to/library" --category "Office and Data"
```

The local builder uses Python 3.10+, PyYAML, and a trusted local SkillSpector 2.13.6 runtime. Verify it with `"$HOME/.codex/skill-security/skillspector-2.13.6/bin/skillspector" --version`. The offline scan requires that exact managed location. A missing or incomplete scan blocks library filing. See [the review record format and coverage rules](references/release-review.md).
