---
name: complexity-optimizer
description: Use when reviewing or improving algorithmic complexity or suspected performance hotspots, especially repeated scans, nested iteration, N+1 calls, slow imports, and repeated work in rendering. Use for static audits, measured bottleneck investigations, or requested behavior-preserving optimizations.
---

# Complexity Optimizer

Prioritize work a real caller pays for. Rank findings by reachability, frequency, representative input size, and unit cost. Keep impact, evidence, and implementation risk separate.

## Review

1. Read the repo guidance and identify the requested scope, typical and worst-case sizes, and important entry points. Consider CPU work, allocations, peak memory, I/O round trips, and render frequency where relevant.
2. Run the bundled scanner against that scope. Check its coverage summary, then inspect candidates and important paths it cannot understand. Trace helper calls, check collection types and loop bounds, and distinguish repeated execution from sequential passes or deferred code. A bounded loop, a known set lookup, and a transform over a small static list need an observed cost or a credible growth case before they deserve a finding.
3. Explain the highest-impact opportunities with file and line, current and proposed costs, assumptions, behavior risks, and how to verify the change. Label evidence as static, profiled, or benchmarked and adapt the depth to the user's request. For an audit or report, leave project files untouched. Use [the report template](references/report-template.md) for a full review.

## Implement

- Inspect callers and capture behavior before editing. For matching or indexing, pin first/last/all match semantics, key equality, missing values, ordering, and whether eager evaluation would introduce side effects or errors. For caching and batching, preserve invalidation, authorization, filtering, ordering, and failure behavior. See the [optimization playbook](references/optimization-playbook.md).
- Make the smallest change that addresses the confirmed cost. Report time, space, and I/O trade-offs that matter to the caller. Account for the cost of building or maintaining an index and for unavoidable work such as emitting all matches.
- Run focused behavior checks, then the relevant project tests or build. For performance-critical work, test the old and new versions under comparable inputs and conditions. Record workload size, what was timed, and the result. Keep static complexity estimates separate from measured speed or memory changes.

## Bundled scanner

From the skill directory:

```bash
python3 scripts/analyze_complexity.py /path/to/scope
python3 scripts/analyze_complexity.py /path/to/scope --format json --stats
```

Pass a repository, subdirectory, or supported source file. Git discovery scans tracked and unignored new source files. For explicit work with ignored source, target the file or pass `--include-ignored`. Filesystem discovery cannot honor Git ignore rules. Check the selected discovery mode before treating an empty result as meaningful.

The scanner uses Python ASTs and lexical patterns for other languages. Lexical coverage is strongest for JavaScript/TypeScript callbacks and brace-based loops. Ruby keyword blocks, framework-specific APIs, custom iterator names, indirect calls, and unusual syntax require manual inspection. Parse failures, skipped files, and omitted results are reported in Markdown. JSON preserves the findings array and `--stats` writes coverage to stderr. Use `--exclude`, `--max-file-bytes`, and `--max-findings` to fit the scope. Severity orders scanner leads for review. Confirm their impact before reporting it.
