---
name: redbubble-dog-art-pipeline
description: Prepare transparent dog artwork, product previews and draft Redbubble listing copy. Upload or publish only when the user requests that action for an identified shop.
---

# Redbubble Dog Art Pipeline

## Scope and project guidance

Default to a local artwork package and draft copy. Honor narrower requests such as image only. Use the supplied project or current workspace. Preserve originals and keep every design in a new folder. Read relevant project guidance when present. A previous agreement or a saved project instruction cannot authorize a new upload, acceptance of terms or publication.

Use varied compositions and test contrast across product colors. Preserve transparency in supplied artwork. For an intentionally opaque scene, keep a transparent master when preparing separate product variants.

Ask only for missing details that materially affect the design. Choose reasonable reversible defaults when enough direction exists: “Create a lakeside dog” is sufficient. Default to no text. For packaging an existing image, inspect and use it rather than regenerating it.

## Art direction

Keep the bold comic ink outlines, screen-print poster texture, halftone/hatching, saturated retro palette, and large readable silhouette. Avoid photorealism, soft painterly rendering, weak linework, unintended lettering, logos, watermarks, and mockups in the artwork.

Choose pose and surround for the concept: bust, three-quarter view, full body, action, side profile, or interaction with a prop. Subject usually fills 60–85% of the design. A halo is optional. Prefer compact badges or distinct outer silhouettes for apparel and cutout stickers; a rectangular scene is appropriate when intentionally chosen for posters or rectangular stickers. Keep visual detail legible at small sticker size. Request clear transparent margins around ears and every prop to reduce edge-clipping corrections.

Use vertical 2:3 as a starting point, not a requirement for every product. Check nearby project designs when accessible to avoid accidental near-duplicates; preserve the requested breed, theme, and authored choices. Do not infer breed certainty from an ambiguous image.

## Creation and packaging

1. Choose the concept, one shop-display default, and a broad set of suitable products. The default is not a limit on enabled products. Default to a transparent background and a clean, cohesive outer silhouette. Keep decorative halos, scenery, and texture inside the artwork; leave the surrounding canvas transparent. State material assumptions.
2. For new artwork, use built-in `image_gen` with `transparent_background: true` by default and explicitly request a transparent PNG in the prompt. Set it to `false` only for an intentional opaque-background exception. Do not request a temporary white/black background or a simulated checkerboard. Use only returned paths or supported tool exports; never guess a generated-image directory. If no usable file is accessible, ask the user to save or attach the result.
3. Inspect the source for anatomy, unintended text, edge clipping, readable subject/props, and actual alpha transparency before packaging. Verify both visible artwork and fully transparent background pixels; an RGBA mode, filename, or checkerboard appearance alone is insufficient. Inspect source transparency before canvas padding is added. If an intended transparent output is opaque or has background remnants, use `image_gen` to correct it with `transparent_background: true`, preserving the original. For supplied artwork, preserve intentional white highlights and requested design details; do not silently regenerate the concept. If cleanup still fails, mark it incomplete and describe the defect instead of substituting an opaque version as ready.
4. Create a unique folder at `<project-root>/Generated Redbubble Packages/<slug>-<YYYYMMDD-HHMMSS>/`. Do not overwrite an earlier package.
5. Respect the current environment's image-editing tool rules. Run the deterministic Python prep script only when permitted or explicitly requested; otherwise use the required image tool for transformations and verify the returned dimensions. Copying and read-only inspection do not require image regeneration.
6. Inspect previews and the master at full resolution. Write `package.md` yourself alongside the helper’s `package.json` using the contract below, separating prepared files from verified products.
7. Stop at the local package by default. For a requested upload, verify the intended shop and follow [browser listing creation](references/browser_listing.md). Stop before publication unless the user has authorized publication. Do not accept a rights declaration on the basis of upload permission.

When Python preparation is permitted, resolve `scripts/prepare_package.py` relative to this skill and run:

```bash
python3 "<skill-dir>/scripts/prepare_package.py" --input "<source-path>" --out-dir "<new-request-folder>" --target 4000x6000 --make-transparent no
```

`--make-transparent no` disables background removal in the prep script; it preserves existing transparency and does not flatten the PNG.

The script refuses nonempty output folders, preserves an exact original copy, normalizes an editable PNG, and fits the image without distortion. Aspect-ratio mismatch adds transparent padding; padding does not remove the artwork's background. `--target` specifies canvas size. The filename retains `upscaled_` for compatibility even if the operation reduces the source. Describe Lanczos as resizing, not recovered detail.

4000×6000 is a project working target, not universal product coverage. Choose a different target only for a concrete product need; enlarging to 6000×9000 does not repair source detail. Consult current [Redbubble dimensions](https://help.redbubble.com/hc/en-us/articles/202270679-Dimensions-Format) when claiming product eligibility, and record the check date. Do not stretch art to meet a threshold.

## Package contract

Expected files when using the script:

```text
original.<source-extension>
source.png
upscaled_<width>x<height>.png
preview_source.jpg
preview_upscaled.jpg
preview_black.jpg
preview_white.jpg
preview_gray.jpg
preview_blue.jpg
preview_sticker_thumbnail.jpg
package.json
package.md
```

Color and thumbnail previews are inspection aids, not Redbubble mockups or proof of physical print quality. If tooling prevents an output, identify the missing check rather than claiming a complete package.

`package.md` contains:
- Final prompt, concept, breed/type, theme, composition, source filename, and optional related design ID.
- Actual source/master dimensions, resize factor, padding, and background treatment.
- **Preparation status:** prepared, or incomplete with named missing files/checks.
- **Background status:** transparency verified; transparency correction pending; or intentional rectangular artwork. Record actual alpha inspection and visual edge checks. Alpha extrema alone do not establish a clean cutout. Note any unresolved edge defects.
- **Product status:** one row per recommended product with proposed placement/color, checks completed, and remaining checks. Leave upload readiness unverified until relevant background, resolution, and placement checks pass. Distinguish local readiness from a public listing verified after authorized publication.
- Draft listing copy. Include an Instagram draft only when requested.
- One recommended shop default, suitable secondary products, proposed existing collection, and upload checklist.

Check black, white, gray, and a saturated color; opaque backgrounds must remain visibly opaque in these previews. Inspect small-size readability, ears/props near edges, and the master at 100% for softness or artifacts. Inspect transparent edges for white/dark fringes, stray pixels, holes in intentional white areas, and disconnected details that could create awkward sticker cutlines. Recheck any corrected file before marking cutout products ready. Preserve PNG alpha through resizing; flattened JPEG previews are inspection aids only and must not replace the transparent upload master. Do not automatically disable rectangular artwork that is intentional and suitable for its chosen product.

## Listing and merchandising

Use this format:

```text
Title:
Main tag:
Supporting tags (up to 14):
Description:
Recommended shop default:
Secondary products:
Proposed collection:
```

Use a concise descriptive title, usually 4–8 words, with breed or subject and distinguishing theme. Main tag is the strongest accurate buyer-search term. The live Redbubble editor has separate main and supporting tag fields; do not claim undocumented ranking benefits.

Use up to 15 tags total, each no more than 50 characters. Remove case-insensitive duplicates, irrelevant terms, and filler. Favor visible subject, theme, accessories, palette, and style over repeatedly adding generic gift phrases. Never invent search volume or claim a tag caused a sale. [Redbubble tag guidance](https://help.redbubble.com/hc/en-us/articles/360047166432-How-do-I-tag-my-designs). See [listing examples](references/listing_examples.md) only when useful; examples are not mandatory phrases or tag quotas.

Write one natural paragraph describing what is actually pictured and its appeal. Mention availability only when verified, or label supplied launch copy as a draft pending publication.

Choose exactly one shop-display default based on the design and inspected evidence: often Sticker, Classic T-Shirt, Essential T-Shirt, Pullover Hoodie, or Poster. Recommend products that look good after review, including multiple sticker finishes and suitable apparel, accessories, stationery, and wall art. Start with the candidate matrix in [efficient merchandising](references/efficient_merchandising.md); list proposed products separately from the single default and record exclusions. Do not force apparel for a poster-shaped design. An `Optimized` shop default lets Redbubble choose a displayed product; a shop-grid thumbnail alone does not prove the saved default. When reviewing a live shop, distinguish the saved setting from the observed thumbnail. Only apply these choices to a listing when the user requests configuration. Changing existing listings requires that scope in the user request.

## Batches and model choice

For a batch, agree on a finite scope and track each design through the requested stage. See [batch production](references/batch_production.md) and [efficient merchandising](references/efficient_merchandising.md).

Use available image tools or the supplied artwork. Keep browser actions with a single operator. Delegation is optional and requires authorization.

## Optional Instagram draft, on request

Provide a caption with subject/theme and a shop CTA, a small set of relevant hashtags, and descriptive alt text. Avoid a fixed 12–20-hashtag quota; verify current platform limits before preparing publish-ready copy. Suggest a carousel only when suitable images/mockups exist.

Use “new design concept” when publication is unknown. Use “coming to the shop” only for a confirmed plan. A request for launch copy permits a launch draft, not a claim that publication already happened.

## Learning from sales

When sales evidence is supplied or shop review is requested, include a short evidence note in the package: observation date/source, design ID, product, quantity, order status, and theme/pose. Keep unknowns explicit and pending orders distinct from fulfilled sales. Omit buyer details. Do not make account access a prerequisite for creating art.

Record one testable hypothesis for a related design, changing one major creative variable at a time. One sale is a useful lead, not proof of a winning breed, palette, keyword, or product strategy. Preserve the existing listing as a baseline unless the user requests changes. Do not create monitoring schedules automatically.

## Completion and limits

Report the request folder, transparent upload master, recommended primary product, and any remaining transparency correction or placement checks. Do not label an opaque RGBA file a transparent cutout. Do not claim a numeric size without inspecting it.

Report local preparation, upload, save and public verification separately. Leave unrequested stages untouched. A request for copy, artwork or an upload does not authorize publishing, accepting terms or posting on other platforms.
