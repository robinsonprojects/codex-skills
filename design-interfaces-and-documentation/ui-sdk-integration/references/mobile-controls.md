# Verify the host's mobile controls

Read when adopting UI SDK for touch-facing popups, search/select controls, sheets, drag, or fixed panels. Keep upstream package documentation authoritative for its current APIs; these checks concern the final host application.

- Exercise touch and keyboard paths, visible focus, dismissal, and focus return. Essential actions cannot depend on hover. A hybrid device may have both a coarse and a fine pointer.
- Check popup placement and the focused control with the software keyboard open. Test long options, missing values, empty results, and loading/error states at the real container width and at zoom. Keep full labels and selected values discoverable.
- Inspect fixed controls around safe areas and browser chrome. Choose stable or dynamic viewport sizing for the behavior needed; do not assume it solves software-keyboard layout in every browser.
- Limit gesture capture and `touch-action` changes to the relevant control. Preserve page scrolling, pinch zoom, and a keyboard alternative. Use native press feedback or an equivalent visible state; keep action activation on the normal click/keyboard path so a cancelled pointer gesture does not commit it early.
- Keep readable input text and zoom available. A CSS baseline or library component does not prove that the resulting mobile experience is accessible.
- Distinguish emulated layout checks from device testing. When a real phone is available, check software keyboard, scrolling, orientation, safe areas, and touch behavior. Otherwise report those limits without blocking the rest of the authorized integration.

For a broad data robustness pass, `break-ui` can help when available. Use existing fixtures/dev routes and prevent temporary selectors from entering production. For stutter during a transition or drag, investigate the actual driver and render work rather than switching libraries without evidence.

Adapted from Emil Kowalski's Mobile Native and Break UI guidance. [Source and adaptation](aiforui-source.md); [MIT notice](../LICENSE.aiforui).
