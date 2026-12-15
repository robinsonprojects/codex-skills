---
name: osint-router
description: Route lawful open-source intelligence work to the correct specialist workflow. Use when a request spans multiple OSINT domains, the appropriate investigation method is unclear, or Codex needs to plan an evidence-led investigation covering people, companies, domains, social media, geolocation, documents, or relationship networks.
---

# OSINT Router

Route the request to the smallest set of specialist skills that can answer it with public, lawfully accessible evidence.

## Workflow

1. Read `references/osint-policy.md` and apply it to the entire investigation.
2. Define the question, authorized scope, target type, time window, and desired output.
3. Select specialists:
   - Person or account identity: `people-search`
   - Company, ownership, filings, or registries: `corporate-intelligence`
   - Domain, DNS, certificates, or passive infrastructure history: `domain-recon`
   - Public social accounts, content, or coordination: `social-media-analysis`
   - Image/video location or time: `geospatial-osint`
   - Document metadata, provenance, or authenticity: `document-forensics`
   - Cross-source relationships and graphs: `network-analysis`
4. Establish an evidence record before collection: claim, source URL or local artifact, access date, captured excerpt or field, provenance, and confidence.
5. Run specialists in dependency order. Do not treat discovery as verification.
6. Corroborate material claims with two independent sources when feasible; identify single-source conclusions explicitly.
7. Stop when the question is answered, the authorized scope is exhausted, or further work would require intrusive, restricted, or non-public access.
8. Report confirmed facts, assessed findings, contradictions, gaps, confidence, and reproducible citations separately.

## Output

Return the investigation question, scope, methods used, evidence table, findings with confidence, unresolved gaps, and stopping reason. Never present an inference as a verified identity or relationship.
