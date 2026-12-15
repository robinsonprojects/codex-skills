---
name: network-analysis
description: Build and analyze evidence-backed relationship graphs from public or authorized data. Use for entity mapping, link analysis, timelines, community detection, centrality analysis, ownership networks, and investigation visualizations with source-level provenance.
---

# Network Analysis

1. Read `references/osint-policy.md`.
2. Define node types, edge types, time window, and the question the graph must answer.
3. Require every node and edge to carry a source, observation date, relationship type, direction, and confidence. Keep asserted, inferred, and computed relationships distinct.
4. Normalize identifiers and retain aliases without merging entities on name similarity alone.
5. Build the smallest graph needed. Run descriptive metrics only when the data collection process supports them.
6. Treat centrality, communities, and proximity as analytical signals—not proof of influence, intent, ownership, or wrongdoing.
7. Review high-impact edges manually and document missing-data and sampling bias.
8. Stop when the graph answers the question or additional expansion adds unsupported associations.

Return the graph schema, evidence-backed nodes/edges, methods, findings, confidence, bias/coverage limits, and a reproducible visualization when useful.
