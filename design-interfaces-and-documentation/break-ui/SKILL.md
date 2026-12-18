---
name: break-ui
description: Stress-test web components and screens with realistic edge-case data, narrow containers, zoom, and incomplete states. Use for UI robustness reviews or fixes; not load testing, security scanning, or general visual redesign.
license: MIT
---

# Break UI

Find where a working interface fails under plausible inputs. Exercise the actual component through its existing data boundary, preserve its design, and report observable failures with their causes.

## Scope the run

Inspect the requested surface, project instructions, existing fixtures, schemas, and test tooling. Include the component's real container, not just the viewport. Read [the case catalog](references/cases.md) for the relevant field types.

Follow the user's requested mode. A review may add isolated fixtures or a local preview when useful, but does not change production component behavior. For a request to fix problems, implement clear, reversible fixes within scope and verify them without an extra approval stop. Ask only when an unresolved product choice materially changes behavior; continue independent work. Do not redesign the page or add a component library to perform the check.

## Map inputs and build fixtures

Identify rendered values and their sources: text, identifiers, counts, dates, media, collection length, state badges, and dynamic action labels. Check validation and API limits where available; distinguish a known limit from one you could not find. Use synthetic examples and reserved domains rather than private production records.

Choose plausible values or actual schema boundaries. Include the small cases as well as the long ones: zero, one, missing, repeated, and partially populated. Separate invalid-input robustness cases from data the API promises to return; do not mislabel a broken contract as ordinary supported data.

Use the same props, fixture loader, mock response, or adapter that normal data uses. Do not alter the component's markup or styles to manufacture the failure. Keep fixtures deterministic and avoid live writes or real submissions.

Where a visible comparison helps, use an existing story, test route, or dev-only data selector. Offer relevant states such as normal, difficult, empty, one, and a realistic large collection. Make selection reproducible through a URL or the test harness. A selector is optional when existing tooling exercises the cases more clearly; never ship it enabled in production or expose it through an ungated query parameter.

## Inspect behavior

Check the relevant cases at the actual container width, a narrow supported layout, and a wider layout. Check zoom or larger text, relevant themes, and supported writing directions. Record the widths and environments actually inspected. Test reachable actions and full-value access as well as appearance.

When layout changes at a breakpoint, hold the fixture constant and test the boundary and one CSS pixel to either side. For a container query, resize the container itself. Pair the first failing width with the nearest working one. If available, the browser checks in `$authored-web-design` can automate viewport comparisons on trusted static fixtures. Check visibility and keyboard access in the actual host.

Look for:

- Flex/grid content pushing actions outside the container; shrinking avatars or icons.
- Long identifiers overflowing, clipped script accents, and translated labels hiding controls.
- Ambiguous truncation, unavailable full values, and amounts or dates that lose meaning.
- Missing image/data fallbacks, incorrect singular counts, raw invalid numbers, and empty-state failures.
- Large collections that become hard to navigate or slow. Measure before claiming a performance improvement.

Likely fixes include allowing a text column to shrink (`min-width: 0` or `minmax(0, 1fr)`), protecting fixed controls from shrinkage, and wrapping an unbreakable string at its own element. Diagnose the actual cause before applying these. Choose wrapping, truncation, clamping, pagination, or virtualization by what the user needs to read and do; avoid global clipping or arbitrary schema limits to conceal a layout defect.

If browser access is unavailable, complete useful code and fixture work, identify inferred defects, and state that rendering and interactions remain unverified. Do not invent screenshots, frame rates, or accessibility results.

## Fix and deliver

For each material finding, identify the location, triggering fixture, observed behavior, user impact, and proposed or applied fix. Rank blocked tasks, unreadable content, and wrong values ahead of polish. Distinguish observed failures from hypotheses and product choices.

After authorized fixes, repeat the failing cases and the original normal state. Run relevant existing checks. Retain useful fixtures in the project's test or development structure; confirm temporary controls stay out of the production path. Do not add tests that only repeat CSS declarations.

Return a concise findings or changes summary, the preview/fixture location when present, actual verification, and remaining limits. If nothing breaks, report the cases that held up without inventing findings.

Source version, license, and local adaptations: [provenance](references/provenance.md).
