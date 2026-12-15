---
name: redbubble-quality-audit
description: Audit existing Redbubble listings and product mockups for cropping, centering, scale, contrast, and product suitability; fix and verify placements when requested. Use for shop quality checks or listing placement corrections, rather than creating new artwork or rewriting listing copy.
---

# Redbubble Quality Audit

Review the actual products shoppers see. A centered canvas or a successful save alone does not establish a good product mockup.

## Scope and authorization

Default to a read-only audit for requests to check, review, or confirm quality. A request to fix listings authorizes scoped placement corrections and disabling unsuitable product variants. Continue through saving and verification within that authorization, subject to current tool confirmation rules. Do not ask again for ordinary authorized adjustments.

Resolve the project from `DOG_SHIRTS_PROJECT` or the artwork project folder supplied by the user. Read relevant project instructions and recent listing review records. Verify the live account and target listing IDs before editing. Use current browser/tool documentation. Existing records are dated evidence, not proof of current settings.

Preserve source artwork, intentional rectangular scenes, listing IDs, titles, tags, descriptions, collections, markup, and shop defaults unless the requested correction requires changing them. Do not create duplicate listings, regenerate art, delete work, or start a recurring audit as part of this skill. If the source itself is clipped, report that separately; reducing product scale cannot restore missing pixels. Use the art pipeline only if artwork repair or creation is requested.

## Inventory and coverage

Build a finite inventory from the live portfolio with listing ID, title, editor/public URLs, saved default, and enabled product variants. Resume a matching incomplete review where useful; refresh its current state first.

Prioritize user-reported defects, then the remaining requested listings. Compare full artwork against rendered mockups. Review all enabled variants in the requested scope, grouping only materially equivalent templates. Inspect distinct garment cuts, print locations, seams, camera openings, wrap layouts, and backgrounds separately. Sample relevant light/dark/saturated colors for contrast and record which were checked. If size-dependent placement is observable, check it; do not imply inaccessible fulfillment variation was inspected.

A product-family tile is an initial screen, not proof that every member passed. A shop thumbnail is not evidence of the saved default: `Optimized` can display different products to different shoppers. Distinguish intentional design boundaries from accidental cropping.

Maintain a coverage ledger with one row per checked variant or clearly defined equivalent group:

| Listing ID | Product / variants | Checks and views | Finding / severity | Before setting | Proposed or saved change | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |

Use statuses such as `passed`, `failed`, `unreviewed`, `prepared`, `saved`, `publicly verified`, and `disabled`. Name remaining coverage gaps. Do not label an entire shop “all good” from representative thumbnails alone.

## Visual checks

- **Complete design:** ears, forehead, hats, headphones, lettering, decorative surrounds, paws, and props stay within the usable print area. Include visible clearance from borders, seams, camera openings, and cutlines. A subject may be complete while its surrounding moon or text is clipped.
- **Position and scale:** assess optical centering on the product, not just geometric centering of a padded image. The design should be readable and appropriately sized. For apparel, inspect neckline/drawstrings, chest placement, and pocket clearance on worn and flat mockups. Shared clothing settings can affect other cuts.
- **Contrast and edges:** check important white/dark details against available colors, transparency remnants, unintended rectangular backgrounds, and sticker cutlines. Preserve intentional white highlights and scene backgrounds.
- **Product geometry:** inspect both sides and handle clearance on mugs; top/bottom and binding clearance on notebooks; bag seams and curved panels on totes/backpacks; important detail within circular clocks/pins; whole scenes on wide mouse pads and sleeves; text around phone cameras and rounded edges.

Treat missing head/face/text or critical props as a high-priority defect. Crowded edges, poor contrast, and awkward scale/position are actionable but require visual judgment. Do not impose one percentage, pixel margin, or bust composition on all designs.

## Correct and verify when requested

For browser corrections, read [browser placement and save checks](references/browser-placement.md). Prefer reversible product settings over changing artwork.

Reduce scale enough to fit the complete design, then center or position it deliberately. Check the rendered result after applying changes; a numeric slider value alone is insufficient. If lowering a hoodie design crosses the print boundary, reduce it before moving down and recheck other affected apparel variants. Use a two-sided mug layout when a single centered image leaves split-face side views; changing the default camera angle alone may not resolve that defect.

Disable only an unsuitable variant when it cannot be presented acceptably with supported settings, preserving other suitable products. Do not enable new products just to increase the count. Record the reason for exclusions.

Prepare a concrete, reviewable batch before any final approval-dependent step. If agreement acceptance requires action-time confirmation under the current browser policy, preserve pending editor tabs and request one confirmation for the named batch, explaining the declaration and the tool requirement. Audit-only requests do not grant permission to accept or save. Once confirmation covers that batch, continue through all saves without repeating it unless the terms or scope materially change.

Check each save's completion state. Reopen the saved editor and verify changed enabled-product settings and exclusions. Then inspect fresh public mockups of the corrected products, including relevant sides/worn views. If a public result is stale, refresh after save completion. Correct remaining defects within the authorized scope and repeat only affected checks. Distinguish editor verification from public verification and both from physical print quality.

## Evidence and completion

Save a dated review folder under `<project>/Listing Quality Review/` containing the inventory, coverage ledger, prioritized findings, before/after settings, save outcomes, and screenshots. Include source title/seller/product context in public evidence. Follow browser requirements for screenshot proof and embed a relevant saved screenshot in the final reply.

Reconcile existing `upload-status.json`, `package.json`, and `package.md` for affected local packages without rewriting source/artwork history. Recognize existing ID keys such as `work_id` or `design_id`; avoid running older finalizers that reset placement records. Add scoped review metadata and replace obsolete blanket product-quality claims with the actual coverage.

Lead the final answer with what was found or fixed, how many listings were checked/saved, and the most important remaining defect or coverage limit. Link the report. Keep `prepared`, `saved`, and `publicly verified` distinct. A full completion claim requires every requested item to be resolved or explicitly reported as blocked/unreviewed.
