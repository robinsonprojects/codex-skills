---
name: security-review
description: Compatibility entry point for evidence-led manual security review of named files, sensitive flows, or automated findings. Routes through the canonical security-scanner targeted-review workflow with explicit coverage and residual-risk reporting.
---

# Security Review

Use the `security-scanner` skill in **Targeted review** mode. Review every line of each declared in-scope file, plus the callers, callees, configuration, and trust boundaries necessary to understand security behavior. Track coverage compactly in the canonical coverage manifest rather than emitting repetitive fixed-size chunk narration. Never equate line coverage with proof of security.

For supplied findings only, use available finding-triage/validation workflows rather than expanding automatically to a full file audit. Explicit file review retains the declared coverage contract.
