---
name: corporate-intelligence
description: Research companies and legal entities through public registries, regulatory filings, ownership disclosures, UCC records, and other authoritative sources. Use for entity resolution, beneficial-ownership analysis, corporate relationships, governance, filings, and evidence-led company investigations.
---

# Corporate Intelligence

1. Read `references/osint-policy.md`.
2. Define the entity, jurisdiction, relevant dates, and research question. Resolve legal name, aliases, identifiers, and status before connecting records.
3. Prefer primary sources: corporate registries, SEC or equivalent filings, court records, regulator notices, and issuer disclosures.
4. Record each entity and relationship with source, effective date, filing date, jurisdiction, and confidence.
5. Distinguish legal ownership, beneficial ownership, control, management, registered-agent service, shared address, and mere association.
6. Build the ownership chain from sourced edges; do not infer ownership from name or address similarity alone.
7. Reconcile conflicting dates and historical versus current records. Corroborate material claims where feasible.
8. Stop when the question is answered or remaining ownership is undisclosed/unverifiable through authorized public sources.

Return an entity table, sourced relationship table, dated findings, contradictions, confidence, and gaps.
