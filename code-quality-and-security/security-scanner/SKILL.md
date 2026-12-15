---
name: security-scanner
description: "Route and execute local software security assessment workflows: fast automated scans, targeted manual review, or full release-gate audits. Use for an explicitly security-focused local scan, review, audit, preview-URL security inspection, or investigation of security findings. Do not invoke for generic code review or general production-readiness questions without a security scope."
---

# Security Scanner

Choose the smallest assessment that satisfies the request. Never claim that a clean result proves security.

## Modes

- **Quick scan:** Automated static/configuration scan and grouped triage.
- **Targeted review:** Manual review of named files, sensitive flows, or scanner findings.
- **Full audit:** Automated scan plus manual review of every file declared in scope. If any in-scope file is not reviewed, label the audit incomplete.

## Scanner discovery

Prefer `scripts/security_scanner.py` bundled with this skill. A target-project `security_scanner.py` may be used only when the user identifies it as authoritative or its provenance is verified. Do not execute project-local validators on an untrusted repository.

Run from the target root:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 <skill-dir>/scripts/security_scanner.py . --json
```

Use `--ci`, `--preview-url`, or `--ci-require-tools` only when the request requires them. Exit code 1 means findings; greater than 1 means scanner failure.

## Workflow

1. Confirm target, requested mode, and preview URL if supplied.
2. Inventory files with explicit exclusions for generated, vendored, minified, lock, and build artifacts. Do not silently exclude first-party files because they are large.
3. Run the automated scanner and preserve structured results outside the target unless the user requests an artifact in the repository.
4. Triage scanner findings as leads, checking surrounding code and data flow before calling them vulnerabilities.
5. For targeted review, review the requested files and relevant callers/callees.
6. For full audit, review every in-scope file and maintain the coverage manifest below. If context or time prevents completion, report incomplete coverage and the exact remainder.
7. Prioritize exploitable critical/high findings, then systemic medium/low weaknesses. Redact secrets.

## Coverage manifest

Every targeted review or audit must report:

```text
Mode:
Target root:
Files considered:
Files in scope:
Files automatically scanned:
Files manually reviewed:
Explicit exclusions and reasons:
Unreviewed in-scope files:
Scanner/tool limitations:
Unresolved risks:
Coverage status: COMPLETE or INCOMPLETE
Confidence: HIGH, MEDIUM, or LOW
```

For each finding, include severity, confidence, file/line, evidence, impact, exploit prerequisites, recommended fix, and verification. Separate confirmed findings, likely findings, false positives, and uncertainties.

## Relationship to Codex Security

When a request explicitly names the Codex Security plugin, use its available skill for the requested phase. This personal workflow remains a local scanner and compatibility route; its automated output may supplement a requested plugin review but does not replace that review or prove exploitability. Select one primary workflow and avoid running both by default. A security-scan, security-review, or security-full-audit alias resolves to this skill's corresponding mode. A requested deep multi-pass review belongs to the available deep-security-scan skill; a full file-coverage audit and a repeated independent scan are different coverage contracts. Report which was performed.
