"""Calculate fluid type and compare protected cover crops using only JSON geometry."""
import itertools
import json
import re
import sys


def numbers(value, n, low=1, high=100000):
    if not isinstance(value, list) or len(value) != n or not all(
            type(x) in (float, int) and low <= x <= high for x in value):
        raise ValueError("Invalid dimensions or coordinates")
    return value


def scale(data):
    start, end = numbers(data.get("widths", [360, 1440]), 2)
    root, = numbers([data.get("root", 16)], 1, 1, 100)
    if end <= start:
        raise ValueError("Widths must increase")
    tokens = {}
    for role, pair in data["roles"].items():
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", role):
            raise ValueError("Expected a CSS token name")
        a, b = numbers(pair, 2, 1, 1000)
        slope = (b - a) / (end - start)
        base = (a - start * slope) / root
        small, large = sorted((a / root, b / root))
        mid = f"{base:.6g}rem {'+' if slope >= 0 else '-'} {abs(slope)*100:.6g}vw"
        tokens["--" + role] = (f"{a/root:.6g}rem" if a == b else
                              f"clamp({small:.6g}rem, {mid}, {large:.6g}rem)")
    return tokens


def placements(image, protected, spec):
    w, h = numbers(spec["frame"], 2)
    tw, th = numbers(spec["text"], 2)
    gap, = numbers([spec.get("gap", 16)], 1, 0)
    zoom = max(w / image[0], h / image[1])
    sw, sh = (v * zoom for v in image)
    result = []
    for x, y in itertools.product((0, .5, 1), repeat=2):
        if (x, y) == (.5, .5):
            continue
        left = gap + x * (w - tw - 2 * gap)
        top = gap + y * (h - th - 2 * gap)
        best = None
        for u, v in itertools.product((.5, .25, .75, 0, 1), repeat=2):
            dx, dy = u * (w - sw), v * (h - sh)
            clearance = min(w - tw - 2*gap, h - th - 2*gap)
            for a, b, c, d in protected:
                l, t, r, bottom = a*sw+dx, b*sh+dy, c*sw+dx, d*sh+dy
                separation = max(l-left-tw, left-r, t-top-th, top-bottom)
                clearance = min(clearance, l, t, w-r, h-bottom, separation-gap)
            if best is None or clearance > best[0]:
                best = clearance, u, v
        safe, u, v = best
        result.append(dict(text_xy=[round(left, 3), round(top, 3)],
                           object_position=f"{u:.0%} {v:.0%}",
                           fits=safe >= -1e-7, clearance_px=round(safe, 3)))
    result.sort(key=lambda r: (r["fits"], r["clearance_px"]), reverse=True)
    return dict(frame=[w, h], needs_alternate=not result[0]["fits"], placements=result)


def compose(data):
    if not isinstance(data, dict) or set(data) - {"roles", "root", "widths", "photo"}:
        raise ValueError("Expected type settings or photo geometry")
    result = {}
    if data.get("roles"):
        result["tokens"] = scale(data)
    if "photo" in data:
        photo = data["photo"]
        image = numbers(photo["size"], 2)
        regions, frames = photo["protect"], photo["views"]
        if not 1 <= len(regions) <= 4 or not 1 <= len(frames) <= 32:
            raise ValueError("Supply 1–4 subject regions and 1–32 views")
        boxes = []
        for rect in regions:
            a, b, c, d = numbers(rect, 4, 0, 1)
            if a >= c or b >= d:
                raise ValueError("Check region edges")
            boxes.append((a, b, c, d))
        result["views"] = [placements(image, boxes, frame) for frame in frames]
    if not result:
        raise ValueError("Supply roles or photo")
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(compose(json.loads(sys.stdin.buffer.read(131073))), indent=2))
    except (TypeError, AttributeError, ValueError, KeyError, RecursionError, OverflowError):
        sys.exit("Check the composition JSON, dimensions and region bounds.")
