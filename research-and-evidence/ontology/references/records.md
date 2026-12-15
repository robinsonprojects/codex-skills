# Record contract

A batch contains entities and/or relationships arrays. Use stable lowercase ASCII IDs (letters, digits, dots, underscores and hyphens, starting alphanumeric). Each supplied record replaces its previous version in full. Omitted IDs remain unchanged. Copy forward all still-relevant evidence and aliases. The history preserves prior versions. Never reassign an ID. To correct a relationship endpoint, predicate or scope, reject the old claim with supporting evidence and add a new ID.

Example for a fictional project with a local file notes.md containing the sentence below on line 1.

```json
{
  "entities": [
    {"id":"atlas","name":"Atlas","type":"Program","aliases":["Project Atlas"],"definition":"A program operated by Lake House.","evidence":[{"source":"notes.md","locator":"line 1","date":"2026-04-02","origin":"board minutes","excerpt":"Lake House operates Atlas."}]},
    {"id":"lake","name":"Lake House","type":"Organization","definition":"The named operator.","evidence":[{"source":"notes.md","locator":"line 1","date":"2026-04-02","origin":"board minutes","excerpt":"Lake House operates Atlas."}]}
  ],
  "relationships": [
    {"id":"atlas-operator","subject":"atlas","predicate":"operated by","object":"lake","scope":"2026-04-02","status":"verified","reason":"The approved minutes explicitly identify the operator.","evidence":[{"source":"notes.md","locator":"line 1","date":"2026-04-02","origin":"board minutes","excerpt":"Lake House operates Atlas."}]}
  ]
}
```

Use project-relative paths or HTTPS source URLs. Cite short verbatim excerpts or label a structured observation explicitly. Date is the ISO observation date. Record effective dates in scope, including unknown dates explicitly. Origin identifies the original publisher or independent evidence stream. Syndicated copies count once. Local files are fingerprinted automatically. Remove an obsolete sha256 only after rechecking the changed source. If a source disappears, preserve its old revision and cite a dated local review note documenting what is now missing.

Every record needs evidence. For a hypothesis cite the observation motivating it, then explain the inferential gap in reason. Add optional question text to any record. Set exclusive to true only on relationships whose subject can have one value for that predicate within that exact scope. Normalize scopes consistently. The helper does not infer overlapping date ranges.

- verified requires direct authoritative support.
- corroborated requires at least two genuinely independent supporting origins. Check independence manually.
- inferred is a reasoned deduction. State assumptions.
- hypothesized is a possibility. State the test that would settle it.
- disputed retains contradictory evidence. Explain both sides.
- rejected documents why a claim failed.

When evidence competes, mark affected claims disputed until resolved. Do not promote a claim just because a user approved its inclusion. Optional review is a separate object, for example `{"by":"project owner","date":"2026-04-05","decision":"approved","note":"Confirmed against minutes"}`. Decisions are approved or declined. Omit review when changing a reviewed record unless a new decision applies. A declined entity review concerns its definition. Review affected relationships separately.

Use snapshot.json for portable current records, history.json for full revisions and schema.yaml for the vocabulary. Rebuilding elsewhere requires the same cited files and matching fingerprints. Keep ontology.db for full history.
