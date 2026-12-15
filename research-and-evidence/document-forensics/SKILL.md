---
name: document-forensics
description: Examine lawfully obtained documents for metadata, provenance, internal consistency, manipulation indicators, and timeline evidence. Use for PDF, image, and Office-document metadata extraction, authenticity assessment, document comparison, and reproducible forensic reporting.
---

# Document Forensics

1. Read `references/osint-policy.md`.
2. Preserve the original; record filename, source, acquisition time, size, and cryptographic hash. Analyze a copy.
3. Identify file type from content, then extract metadata and embedded objects with non-destructive tools.
4. Compare metadata, visible content, fonts, timestamps, signatures, revisions, and external records. Metadata alone does not prove authorship or authenticity.
5. Record tool names/versions, commands, outputs, time-zone assumptions, and chain of custody.
6. Separate observed anomalies from explanations and conclusions. Test benign causes such as conversion, scanning, export, and clock skew.
7. Do not open active content or execute macros from untrusted documents.
8. Stop when the question is answered or stronger conclusions require unavailable originals or specialist laboratory analysis.

Return artifact inventory, methods, observations, competing explanations, confidence, limitations, and reproducible evidence.
