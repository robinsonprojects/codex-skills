---
name: security-full-audit
description: Compatibility entry point for a comprehensive release-gate security audit combining automated scanning with manual review of every declared in-scope first-party file. Routes through security-scanner full-audit mode and must report incomplete coverage when any in-scope file remains unreviewed.
---

# Security Full Audit

Use the `security-scanner` skill in **Full audit** mode. Inventory scope before review, run the bundled scanner, manually review every in-scope first-party file, and produce the canonical coverage manifest. Generated/vendor exclusions must be explicit and justified. Do not cap the audit by file count or file length. If the full scope cannot be completed, return an incomplete audit with the exact remaining files and residual risk.

This alias requests full declared file coverage, not automatically repeated independent scans. For an explicit deep multi-pass request, use the available Codex Security deep-security-scan workflow and report its scope separately.
