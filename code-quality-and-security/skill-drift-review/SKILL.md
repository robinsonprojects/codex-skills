---
name: skill-drift-review
description: "Interpret Codex skill portfolio dry runs, validation failures, and discrepancies between repository and installed skills before synchronization."
---

# Review a skill portfolio preview

Read the supplied preview, manifest scope and any available diffs as evidence. Keep the review read-only. Never execute a candidate, apply a sync or change files.

Lead with the decision that needs attention. State what validated, which destinations were compared, what would change, and what actions the evidence actually confirms. A clean comparison establishes equality within the checked scope at that time. It cannot establish who deployed a copy, whether a deployment occurred, or how the skill behaves.

For each pending change, explain what is at risk and recommend the next check.

- INSTALL replaces the destination from source or creates a missing copy. Preserve both copies and compare their contents and history before recommending a direction. Hashes identify different content without dating it. Carry forward user edits that exist only in the installed version.
- RETIRE would remove a destination. Check for unique work, a verified backup and specific authorization before removal.
- GUARDED requires the guarded SkillSpector workflow for installation or update. Keep the exact candidate outside discovery during review.
- Validation failures block ordinary deployment. Report the failed check even if a preview also lists changes.

Label missing evidence. A manifest check can omit unlisted skills, so avoid claiming complete inventory coverage without a separate directory comparison.
