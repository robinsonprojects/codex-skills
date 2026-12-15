# Mobile interaction checks

Read when implementing or reviewing a phone-facing interface, fixed controls, app shell, form, sheet, or touch interaction. Apply fixes where the observed problem and product behavior justify them; a scrolling document does not need an app-wide scroll lock.

## Viewport, keyboard, and safe areas

- Choose viewport units for the intended behavior. `svh` is useful for a stable section within the small viewport; `dvh` tracks browser chrome changes and can resize during scrolling. Do not replace every height with a viewport height or constrain content that needs to grow at zoom.
- For edge-to-edge layouts, consider `viewport-fit=cover` and pad affected fixed headers/bottom controls with `env(safe-area-inset-*, 0px)`. Combine the inset with the design's normal spacing; test orientation and installed-app mode when supported.
- Keep page zoom available. On iOS Safari, small input text can trigger focus zoom; a readable input size around 16 CSS px is a useful starting point to check on the target device, not permission to disable zoom or shrink the visual control with a transform.
- Use suitable input types, `inputmode`, autocomplete, and return-key hints. Check focused fields, validation messages, bottom controls, and scrolling with the software keyboard open. Do not assume `dvh` alone handles the keyboard; viewport behavior differs by browser and configuration.

## Touch, mouse, and feedback

- Gate hover-dependent effects by input capability where appropriate, such as `(hover: hover) and (pointer: fine)`. Hybrid devices can use both touch and a mouse. Essential actions must remain discoverable without hover.
- Give controls immediate visual press feedback using native states or the existing component system. Keep activation semantics on the normal click/keyboard path; moving an action to `pointerdown` can trigger it before a user cancels a drag or releases outside the control.
- `touch-action: manipulation` can suit normal tappable controls. Use gesture-specific values only on the surface that owns that gesture. Preserve page scrolling and pinch zoom; do not blanket-apply `touch-action: none` or cancel all touch events.
- Preserve native tap feedback unless an equally clear designed state replaces it. Limit selection suppression to appropriate controls; body copy, addresses, identifiers, and error messages should remain copyable.
- Use scoped `overscroll-behavior` when scroll chaining is a demonstrated problem. Preserve pull-to-refresh and document scrolling when those are intended interactions.

## Verify the platform behavior

Inspect narrow and intermediate layouts, zoom/large text, visible focus, touch-target access, and keyboard operation. If device access exists, check real phone scrolling, input focus, keyboard, browser chrome, safe areas, and orientation. Desktop emulation provides useful layout evidence but does not prove those device behaviors. State what was actually tested and what needs device verification; unavailable hardware does not block useful code or layout work.

Browser details: [viewport metadata](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta/name/viewport), [viewport units](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/length), and [touch-action](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/touch-action). Check current support for the project's target browsers before relying on a declaration.

Adapted from Emil Kowalski's Mobile Native guidance. [Source and adaptation](aiforui-source.md); [MIT notice](../LICENSE.aiforui).
