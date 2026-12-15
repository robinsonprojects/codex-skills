# Bounded batch production

Use when the user requests multiple designs/listings or explicitly asks to delegate production. Reading this reference, assessing model choices, or editing the skill does not authorize spawning workers or scheduling runs.

## Queue and resumption

Set a finite count and theme scope. If count is omitted for a batch request, state a three-design pilot assumption. Give each design a stable ID, distinct concept, unique package folder, primary product, and planned secondary products. Keep a coordinator-owned `batch-status.json` under `<project-root>/Generated Redbubble Packages/<batch-id>/` with each design's package path, state, review result, upload record, known Redbubble ID, blockers, and next action. Distinguish planned, generating, prepared-local, visual-review-pending, form-ready, awaiting-confirmation, saved-awaiting-public-verification, and published-verified.

On resume, reconcile the queue with files and browser evidence. Reuse accepted artwork and known design IDs, and resolve uncertain saves before repeating an upload. Stop at the finite batch target, a required user action, or an unresolved tool/account limit. A saved queue does not run in the background. Only create recurring automation when explicitly requested, using the supported automation tools and a finite per-run count; scheduled work cannot bypass agreement confirmation or other tool requirements.

## Optional delegation

When delegation is requested and supported, split local concept work across distinct folders. Assign one owner to the manifest and any authorized browser operations. Review against the supplied brief and inspect artwork before listing. Track a local package as complete when that is all the user requested.
