---
name: task-integrity
description: Preserve original requirements, detect scope drift, and verify completion on substantial tasks where multiple deliverables, dependencies, evidence gaps, handoffs, or interruptions make the outcome easy to misjudge.
---

# Task Integrity and Verification

## 1. Capture the task contract

Before implementing or taking a consequential action, capture the objective, deliverables, required methods and sources, constraints and authorization, and observable acceptance criteria. Derive the criteria from the user's request and applicable guidance before designing the solution. Mark inferred choices as assumptions. When the completion claim depends on behavior, identify the original workflow, a known failure, or an existing baseline where practical.

Keep the contract brief. Use an existing plan, ledger, or project notes when available. Keep it in the working context for short jobs and use a recoverable working file when interruption, handoffs, or compaction could lose material state. Keep the audit internal unless the user requests it or a limitation needs to be reported.

## 2. Preserve evidence as work proceeds

Record the evidence that supports each material outcome. For substantial investigations, capture the source locator, author or owner and date when relevant, what you actually inspected, which claim it supports or challenges, and any access or coverage gap. Deduplicate accounts that trace back to the same observation. Label secondhand reports, snippets, synthetic fixtures, estimates, and inferences by provenance. Scope confidence to the claim and its inspected evidence.

For work that may be resumed, save the last verified state, material decisions, evidence locations, unresolved checks, and the next action at meaningful milestones. For an external action with an uncertain result, inspect the destination or action status before retrying. Record confirmed, pending, and unknown outcomes accurately.

## 3. Check for drift

At a meaningful milestone, after a user correction or handoff, and on resumption, compare current work to the contract and check actual state. Apply the latest user instruction and retain earlier requirements that still apply. Check requested coverage and methods, assumptions, unexpected changes, and work the implementation may have made easier to skip.

When attempts fail for the same reason, identify the failed assumption or dependency. Choose a simpler in-scope route that can produce the required evidence, continue independent work, or report the specific blocker and restart point. For consequential or costly retries, set a stopping condition tied to the failure and available authorization. Choose tools based on the required method, evidence quality, and total effort.

When delegation is authorized, pass the outcome, relevant inputs, constraints, owned scope, acceptance checks, and evidence expected back. Inspect the returned artifacts and supporting evidence before acceptance.

## 4. Verify against the original request

Inspect the actual deliverable and run checks derived from the contract, independent of the implementation's own success criteria. Use the normal entry point when practical. Seek credible counterexamples or contrary evidence that could change the outcome. Use an existing test, original reproduction, comparison, or independent calculation when it can expose an assumption shared by the implementation and its new checks.

- **Software and artifacts:** Exercise the original behavior, a relevant edge case, and nearby behavior that callers rely on. Check the final output at its intended size or in its normal consumer where relevant.
- **Research and quantitative work:** Check source and date coverage, attribution, contradictions, duplicates, units, totals, and decision-sensitive assumptions as applicable.
- **Agents and external workflows:** Exercise retrieval or the actual workflow where authorized and accessible. Check relevant permissions, tool calls, failure recovery, and the destination state. Report local, simulated, or configured results at the level actually verified.

Independence comes from the acceptance criteria and evidence. Follow any distinct-reviewer requirement already in effect, subject to authorization.

## 5. Audit completion

For each material requirement, record its status and supporting evidence or the exact gap. Use distinctions such as verified, prepared, partial, and blocked where they matter. Check for omitted requirements, unintended changes, and support for consequential claims. Continue authorized work when a material gap can still be closed. Deliver the verified outcome, state any material assumptions or remaining gaps, and give a concrete restart point when blocked.
