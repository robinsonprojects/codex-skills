"""Check a trusted static fixture with locally installed Python Playwright and Chrome."""
import argparse
import hashlib
import json
import mimetypes
from pathlib import Path
import sys

ORIGIN = "https://fixture.invalid"
FORMATS = {".html", ".css", ".js", ".mjs", ".png", ".jpg", ".jpeg", ".webp",
           ".avif", ".gif", ".svg", ".woff2", ".woff", ".ttf", ".ico"}
WIDTHS = [320, 360, 375, 390, 414, 480, 600, 720, 768, 820, 960, 1024, 1200, 1280, 1440]
POLICY = ("default-src 'self' data:; script-src 'self' 'unsafe-inline'; "
          "style-src 'self' 'unsafe-inline'; connect-src 'none'; frame-src 'none'; "
          "worker-src 'none'; object-src 'none'; form-action 'none'; base-uri 'none'")


def asset(root, url):
    prefix = ORIGIN + "/"
    if not url.startswith(prefix):
        return None
    path = url[len(prefix):].split("?", 1)[0].split("#", 1)[0].replace("%20", " ")
    if "%" in path:
        return None
    target = root
    for part in path.split("/"):
        if not part or part.startswith(".") or "\\" in part or "\x00" in part:
            return None
        target = target / part
        if target.is_symlink():
            return None
    if target.suffix.lower() not in FORMATS or not target.is_file():
        return None
    if not target.resolve().is_relative_to(root) or target.stat().st_size > 12*1024*1024:
        return None
    return target


def viewport_list(config):
    widths = set(config.get("widths", WIDTHS))
    for point in config.get("breakpoints", []):
        if type(point) is not int:
            raise ValueError()
        widths.update([point-1, point, point+1])
    if not 1 <= len(widths) <= 50 or any(type(w) is not int or not 240 <= w <= 4096 for w in widths):
        raise ValueError()
    return sorted(widths)


# Evaluate a fixed measurement, without returning page text, URLs, or DOM content.
MEASURE = """selectors => {
  const root = document.documentElement;
  const nodes = document.querySelectorAll(selectors);
  const items = Array.from(nodes).slice(0, 120).map((el, index) => {
    const box = el.getBoundingClientRect();
    if (!box.width || !box.height) return {index, hidden:true};
    const range = document.createRange();
    range.selectNodeContents(el);
    const lines = new Set(Array.from(range.getClientRects())
      .filter(r=>r.width && r.height).map(r=>Math.round(r.top))).size;
    const css = getComputedStyle(el);
    return {index, width:Math.round(box.width), height:Math.round(box.height),
      size:parseFloat(css.fontSize), lines,
      overflow:el.clientWidth>0 && (el.scrollWidth>el.clientWidth+1 ||
        el.scrollHeight>el.clientHeight+1),
      outside:box.left < -1 || box.right>root.clientWidth+1};
  });
  const running = document.getAnimations().filter(a=>a.playState==='running');
  return {page_overflow:root.scrollWidth>root.clientWidth+1, items,
    truncated:nodes.length>items.length, running:running.length,
    loops:running.filter(a=>a.effect?.getTiming().iterations===Infinity).length,
    broken_images:Array.from(document.images).filter(i=>i.complete&&!i.naturalWidth).length,
    failed_fonts:Array.from(document.fonts).filter(f=>f.status==='error').length};
}"""


def interact(page, steps):
    for index, step in enumerate(steps, 1):
        op, selector, *args = step
        if op == "key" and not args and selector in ("Enter", "Space", "Escape", "Tab", "Shift+Tab"):
            page.keyboard.press(selector)
            continue
        node = page.locator(selector)
        if op == "press" and len(args) == 1 and args[0] in ("Enter", "Space", "Escape", "Tab", "Shift+Tab"):
            node.press(args[0], timeout=1500)
        elif op == "click" and not args:
            node.click(timeout=1500)
        elif op in ("visible", "hidden", "focused") and not args:
            if op == "focused":
                if not node.evaluate("el => el === document.activeElement", timeout=1500):
                    return index
            else:
                node.wait_for(state=op, timeout=1500)
        else:
            raise ValueError()
    return None


def probe(browser, root, cfg, width, reduced, enlarge, error_type):
    context = browser.new_context(viewport={"width": width, "height": 900}, offline=True,
                                  service_workers="block", accept_downloads=False,
                                  reduced_motion="reduce" if reduced else "no-preference")
    row = dict(width=width, reduced=reduced, enlarged=enlarge, blocked=0, errors=0)

    def intercept(route):
        req = route.request
        file = asset(root, req.url) if req.method == "GET" else None
        if file is None:
            row["blocked"] += 1
            return route.abort()
        mime = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        if mime.startswith("text/"):
            mime += "; charset=utf-8"
        route.fulfill(path=file, content_type=mime, headers={"Content-Security-Policy": POLICY})

    def error(_):
        row["errors"] += 1

    try:
        context.route("**/*", intercept)
        page = context.new_page()
        page.on("pageerror", error)
        page.on("console", lambda msg: error(msg) if msg.type == "error" else None)
        page.set_default_timeout(5000)
        response = page.goto(ORIGIN + "/index.html")
        if not response or not response.ok or not page.url.startswith(ORIGIN + "/"):
            row["incomplete"] = True
            return row
        if enlarge:
            page.evaluate("""() => {
              const el=document.documentElement;
              el.style.setProperty('font-size',parseFloat(getComputedStyle(el).fontSize)*1.5+'px','important');
            }""")
        page.wait_for_function("document.fonts.status === 'loaded'")
        selector = cfg.get("inspect", "h1,h2,button,nav a,label")
        row.update(page.evaluate(MEASURE, selector))
        if not row["items"]:
            row["no_matches"] = True
        if cfg.get("fingerprint"):
            row["image_sha256"] = hashlib.sha256(page.screenshot()).hexdigest()
        if cfg.get("flow") and width in cfg.get("flow_widths", [390, 1440]):
            row["flow"] = "started"
            bad = interact(page, cfg["flow"])
            row["flow"] = "passed" if bad is None else f"failed step {bad}"
            row["after"] = page.evaluate(MEASURE, selector)
            if cfg.get("fingerprint"):
                row["after"]["image_sha256"] = hashlib.sha256(page.screenshot()).hexdigest()
    except error_type:
        row["incomplete"] = True
    finally:
        context.close()
    return row


def run(root, cfg):
    from playwright.sync_api import sync_playwright, Error
    if not isinstance(cfg, dict) or set(cfg) - {"widths", "breakpoints", "inspect", "flow", "flow_widths", "fingerprint"}:
        raise ValueError()
    sizes = viewport_list(cfg)
    if cfg.get("flow"):
        flow = cfg["flow"]
        targets = cfg.get("flow_widths", [390, 1440])
        if (not isinstance(flow, list) or len(flow) > 24 or not targets or not set(targets).issubset(sizes)
                or flow[-1][0] not in ("visible", "hidden", "focused")):
            raise ValueError()
    views = [(w, False, False) for w in sizes]
    views.append((320, False, True))
    reduced_sizes = {320}
    if cfg.get("flow"):
        reduced_sizes.update(targets)
    views.extend((w, True, False) for w in sorted(reduced_sizes))
    if not asset(root, ORIGIN + "/index.html"):
        raise ValueError()
    with sync_playwright() as api:
        browser = api.chromium.launch(channel="chrome", chromium_sandbox=True,
                                      ignore_default_args=["--enable-unsafe-swiftshader"],
                                      args=["--disable-webgl", "--disable-background-networking"])
        try:
            return [probe(browser, root, cfg, *view, Error) for view in views]
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="Dedicated trusted static build with index.html")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            raise ValueError()
        config = json.loads(raw or b"{}")
        rows = run(args.build.resolve(strict=True), config)
    except ImportError:
        sys.exit("Use existing Python Playwright with Chrome or verify in the project browser.")
    except (ValueError, TypeError, KeyError, IndexError, OSError, RecursionError):
        sys.exit("Check the build folder and proof configuration.")
    except Exception:
        sys.exit("Browser unavailable or check interrupted. No pass established.")
    print(json.dumps(rows))
    if any(r.get("incomplete") or r.get("flow", "passed") != "passed" for r in rows):
        sys.exit(2)
