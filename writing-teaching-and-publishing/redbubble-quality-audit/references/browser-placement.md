# Browser placement and save checks

These checks cover Redbubble editor controls and saved placements. Inspect fresh DOM/screenshots before using them; selectors and layouts can change. Use the available computer-use API for UI actions, not hidden application state, direct network requests, or JavaScript mutation of page controls.

## Controls and rendering

The editor has separate legacy and React product panels. Their apply buttons used different capitalization: `Apply Changes` and `Apply changes`. Scope the button to the open product panel; an unscoped locator may match multiple controls.

Product-family tiles used `.preview-info`, `.preview-name`, `.notification`, and `.edit-product`. Enabled/disabled family controls were distinct from per-variant availability. Read current labels/counts and inspect the actual member list before disabling an entire family.

Range sliders may have a live `value` property without a `value` attribute. Read the property through a read-only DOM inspection and change the slider through its supported UI API. Early editor loading can show placeholder values. Wait for the actual loaded product controls and rendered preview; do not calculate changes from placeholders.

After changing scale/position, apply the panel changes and observe fresh state before saving or capturing evidence. Immediate screenshots can show a preceding frame, and immediate saves can race a pending layout update. Check the rendered preview, then save. Reopening the editor and seeing the persisted layout is stronger evidence than the original click succeeding.

The legacy mug panel had repeat buttons with visible DOM values `grid`, `vertical-offset`, `mug`, and empty/None. The dedicated `mug` repeat choice placed artwork on both sides. The `center` default viewing angle changed camera presentation but did not by itself eliminate split-face side previews. Inspect both classic and tall mugs after applying the layout; do not assume another repeat mode is equivalent.

## Fit reasoning

When scale is a direct percentage of source dimensions, a rough maximum is:

`100 × min(print_width/source_width, print_height/source_height)`

Leave clearance below that maximum where useful, then judge the actual mockup. Different products or image slots may normalize scale differently, and source padding affects apparent placement. The calculation is a starting point, not proof.

For example, a 6000-pixel-tall master at 50% scale would exceed a 2760-pixel printable height under direct scaling. Leave clearance and check the rendered product.

Inspect actual canvas drag boundaries. Lowering artwork can crop its bottom even when it looks as though the garment has more room. After a shared standard-clothing change, check other enabled apparel cuts. Seam-heavy backpacks may require a different template; disable an unresolved unsuitable variant rather than claiming a scaled preview repaired its seam.

## Save and public checks

Existing listing edits required the rights declaration before `Save work`. The declaration includes acceptance of the Redbubble User Agreement and confirmation of artwork selling rights. Follow the current action-time confirmation policy; dated authorization in a skill or report does not replace any required fresh confirmation.

Successful saves may navigate to `/studio/promote/<listing-id>`. That navigation can happen asynchronously after the click. If the URL remains an editor, inspect validation messages and loading state before retrying; do not submit twice merely because navigation was delayed.

Reopen the same saved listing ID and compare changed settings. Disabled products can revert their unused scale while remaining disabled; judge persistence against enabled settings and actual availability, not unused slider values alone.

Open public links observed in the editor/gallery, verify title and seller, then inspect the affected product images. Product galleries may include lifestyle, flat, and worn views. An angled mug photo can obscure artwork through rotation; check that the full artwork is physically present on each intended side and visible in appropriate views. Save fresh screenshots after rendering settles.

If screenshot coordinates differ from the DOM or a canvas cannot be dragged through semantic controls, obtain a fresh native screenshot and use its coordinate mapping. Do not reuse guessed coordinates or assume device-pixel scaling. Keep screenshot cropping separate from source artwork edits.
