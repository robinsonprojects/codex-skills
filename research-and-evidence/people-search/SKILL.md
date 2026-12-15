---
name: people-search
description: Investigate a person, username, email address, or public online identity using lawful public sources. Use for username pivoting, public-profile correlation, reverse-image provenance, identity disambiguation, and documented account attribution with privacy and confidence safeguards.
---

# People Search

1. Read `references/osint-policy.md`.
2. Confirm the legitimate question and minimum identifiers needed. Apply heightened restraint to private individuals and minors.
3. Normalize identifiers without guessing missing values. Search exact usernames, known variants, public profile links, and reverse-image provenance through permitted sources.
4. Build a candidate table with platform, URL, observed attributes, conflicts, access date, and evidence strength.
5. Compare stable attributes such as linked domains, self-described location, long-term biography, and cross-linked accounts. Do not match solely on avatar, display name, or one reused username.
6. Treat email breach services only as notification checks; never retrieve or expose breach data.
7. Require multiple independent matching signals before attributing accounts. Label ambiguous candidates and alternative explanations.
8. Stop when the identity question is resolved, public evidence is exhausted, or further work would intrude on private information.

Return verified public facts, candidate matches, confidence, contradictions, citations, privacy redactions, and unresolved gaps.
