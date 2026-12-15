# Complexity Review Report

Lead with the most consequential findings and the outcome of the request. For a short review, keep the relevant fields on the same line or paragraph.

## Scope and coverage

Name the entry points and source reviewed, representative input sizes, what the scanner covered, and any meaningful gaps. State whether this was a review or included edits.

## Findings in impact order

For each finding, include the following where relevant.

- File and line, caller, workload, and evidence type (static inspection, profile, or benchmark).
- Current behavior and the source of the cost. Name independent sizes, auxiliary memory, I/O calls, or affected render frequency where they matter.
- Proposed behavior-preserving change and expected cost. Include build/setup cost, output-size bounds, assumptions, and expense moved to another layer.
- Impact and confidence, implementation risk, and the checks that would distinguish the options.

A scan with no leads can still have uninspected paths. State what was reviewed and any meaningful verification limit.

## Changes and verification

For implementation work, name the changed files, the behavior checks and relevant build/test results, and any gap or trade-off. For measurements, state the workload and sizes, how the baseline and revised runs were compared, and the observed results. Label any estimate explicitly.
