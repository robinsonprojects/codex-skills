# UI robustness cases

Choose cases from the component's actual contract and task. These are examples, not a required exhaustive suite. Combine different difficult fields across rows; also exercise empty and single-item collections separately.

| Input | Useful cases | Inspect |
|---|---|---|
| Names | `Alexandra Fernández-Wiśniewska`, `Jo`, `J`, `王秀英`, `نور الهدى`, `👩🏽‍💻 Alex` | Wrapping, script height, direction, grapheme-safe initials, accessible action names |
| Identifiers | `averylong.account+notifications@regional-services.example.com`, a UUID, a deep `https://example.test/` path | Unbreakable strings, distinguishable endings, full-value access |
| Files | `Quarterly review — revised v12 final.pdf` and `Quarterly review — revised v13 final.pdf` | Version/extension visibility and unique identification |
| Copy | A long translated label, a permitted pasted description, line breaks, blank optional text | Reachable actions, reflow, missing-field treatment |
| Numbers | 0, 1, 1,284, a supported large amount, negatives, 99 → 100, locale changes | Plurals, precision, units, stable columns, valid sign and range handling |
| Missing/invalid | Null optional fields; malformed values in a separately labeled error fixture | Fallbacks; no raw `undefined` or `NaN`; honest error handling |
| Lists | Empty, one, page size, page size + 1, realistic upper bound, duplicate titles | Empty state, pagination, identity, variable row height, render cost |
| Dates | Current/future/past, time-zone boundary, missing date | Correct instant versus local date, stable formatting, no fabricated epoch date |
| Media | Missing URL, controlled load failure, portrait/panorama, transparency, delayed image | Fallbacks, aspect ratio, contrast, layout shifts |
| States | Loading, partial result, error, disabled/no-permission actions, every supported status | State clarity and usable layout without calling live write endpoints |

For an unpaginated list, a large fixture can reveal a problem, but do not assume 1,000 items is the right bound or that virtualization is always the answer. Use documented limits and expected use where available.

Environment checks should match supported use: a component in its sidebar width, a narrow phone layout, 200% zoom or large text, keyboard access, touch-reachable actions, dark/light themes, and RTL when supported. A root-font-size change is useful but does not substitute for browser zoom in every layout.

Preserve information when fixing overflow. A native `title` alone does not provide reliable full-value access on touch or keyboard. Use an accessible details view, expandable text, or an appropriate existing component. Numbers, dates, units, and comparisons must remain understandable; compact number notation needs the exact value when precision matters.

Adapted from Emil Kowalski's Break UI catalog; see [provenance](provenance.md) and [MIT notice](../LICENSE).
