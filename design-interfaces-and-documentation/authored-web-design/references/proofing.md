# Local proofing tools

Use only the relevant check. Follow the project’s workflow when it already provides equivalent evidence. These helpers produce JSON on standard output. Use existing Python 3.11+ in isolated mode. Resolve each script from this skill's directory. Host permissions still apply. Keep reports private and outside build output.

## Type scale and protected photo crops

Run `python3 -I scripts/composition.py` with JSON on standard input. Supply either the type settings, the photo or both.

```json
{
  "widths": [360, 1440], "root": 16,
  "roles": {"display": [36, 72], "body": [16, 18], "label": [16, 16]},
  "photo": {
    "size": [1600, 900], "protect": [[0.62, 0.19, 0.79, 0.63]],
    "views": [
      {"frame": [1200, 540], "text": [440, 150], "gap": 24},
      {"frame": [360, 480], "text": [312, 108], "gap": 16}
    ]
  }
}
```

Use existing role names and measured sizes. Each pair gives CSS pixels at the two viewport widths. Root is the baseline size in pixels. Review the returned fluid custom properties against project tokens before adopting them. They set no selectors. Confirm actual breaks, fallback and enlarged text in the render.

For a cover image, use the original width and height. Mark one to four protected regions as fractions of that image, left, top, right, bottom. Measure the actual copy block including controls at each frame width. Gap is the minimum padding and separation in CSS pixels. The helper compares eight text positions and 25 crop alignments per position. Each result gives a top-left point, CSS object position and remaining clearance. Discard failed placements. A view with no sampled fit calls for another composition, such as text below the photo. Check real contrast and intermediate widths. The model cannot see faces, artwork or text.

## Motion

Give one complete UTF-8 stylesheet at a time to `python3 -I scripts/motion.py` on standard input, up to 512 KiB. It reads no linked resources. Review the reported lines for unpausable loops, delays or durations over 600 ms, transitions on all properties, and motion inside reduced preferences. The timing threshold is a prompt to inspect purpose. A missing query can be handled elsewhere and one query cannot establish coverage. Variables, the cascade, scripting and keyframe meaning require direct review. Use [component motion](component-motion.md) to verify behavior.

## Browser

Use `python3 -I scripts/browser.py /absolute/path/to/build` only on a trusted, dedicated, unchanging static build with an index.html entry and synthetic data. Supply `{}` on standard input for the default sweep. Requires existing Python Playwright and Chrome. Never run a downloaded or unreviewed page. Do not use a repository root, live account, production service or private data.

The helper executes page JavaScript in temporary sandboxed Chrome contexts with WebGL disabled. It intercepts requests on a synthetic origin, allows local static GET assets up to 12 MiB each, blocks service workers and uses offline mode. It starts no server. This restricts ordinary requests and does not provide system-level network isolation. API calls, nested pages, workers, some encoded filenames, external fonts and other services may be blocked. Use normal project tooling for those cases or if the prerequisites are absent.

For an interaction, adapt this input to the fixture.

```json
{
  "breakpoints": [768],
  "inspect": "h1, nav a, button",
  "flow_widths": [390, 1440],
  "flow": [["press", "#menu", "Enter"], ["visible", "#panel"],
           ["key", "Escape"], ["hidden", "#panel"], ["focused", "#menu"]],
  "fingerprint": true
}
```

Default sampling covers 15 widths from 320 through 1440. Supply `widths` to replace them and `breakpoints` to include each boundary and its neighbors. The sweep adds an independent 320px root-size simulation at 150% and a reduced-motion run at 320. The simulation does not replace real zoom or browser text settings. Flows replay in normal and reduced motion at the chosen widths. Use at most 24 steps ending in an assertion. A press targets a selector and can move focus. Use key for the current focus, including Tab and Shift+Tab. Click only local fixture controls. Confirm a visible state before relying on a hidden assertion.

Read the results by viewport and document-order index for the selected elements. Compare box sizes, approximate line counts, overflow, active loops, resource failures, console errors and flow outcomes. Hidden elements may be intentional. No matches, truncated coverage, blocked assets and incomplete runs need investigation. Exit 2 indicates a failed or unfinished flow or browser check. Exit 0 still requires reviewing observations. Optional screenshot hashes compare repeatable viewport states without saving pixels. A changed hash needs visual inspection. Inspect the real interaction and any transient states in the project browser before drawing conclusions.
