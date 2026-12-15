# Optimization Playbook

## Nested matching and membership

An index can replace an independent scan of `m` candidates for each of `n` lookups. With an ordinary hash index, expected time becomes O(m + n) and auxiliary space becomes O(m). If the operation emits all matches, include the number of emitted rows in the bound.

- Preserve first match with insert-if-absent, last match with overwrite, and all matches with an ordered bucket per key. Keep the outer output order.
- Check hashability, equality, normalization, order, mutation, and missing-value handling. A dict comprehension overwrites duplicates and can silently change a first-match join.
- Compare when keys are evaluated. A prebuilt index can evaluate keys the search skipped, run accessors before they ordinarily execute, or raise exceptions for an empty input path.
- A set lookup saves work only if the original membership search was linear and the set can be reused. Include construction and peak-memory costs.

## Repeated sort, scans, and pairwise work

- Hoist a sort when the input and comparator stay stable and intermediate order is unobserved. Use a heap for top-k only when its tie and ordering behavior match the caller.
- Cache prefix results or index boundaries when many queries repeat the same scan. Count the preprocessing pass and the space it takes. For string offsets, preserve index units, bounds, and end-of-line behavior.
- For pairwise work, consider sorting plus a sweep or two pointers if ordering the inputs supports the same relation. Dense output can still require quadratic time.

## Render and I/O work

- Measure representative interactions or record counts before memoizing a render transform, adding virtualization, or moving work to a server. Include all semantic dependencies and check invalidation, interaction, and accessibility.
- Trace the real callee before reporting N+1. Count logical calls and actual round trips separately. Bulk operations must preserve authorization, missing records, pagination, ordering, errors, retries, and rate limits.
- Bounded concurrency can shorten wall time while leaving the number of operations unchanged. Check resource caps, cancellation, logging order, and partial failures.

## Compare behavior and cost

Use representative inputs plus a case large enough to distinguish growth rates. Where practical, compare outputs or key invariants before timing. Keep environment, data, warm-up, and repeat count comparable. Separate cold index construction from warm lookups when users pay both costs, and record time and memory independently when the trade-off matters.
