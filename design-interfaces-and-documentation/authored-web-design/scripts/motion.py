"""Advisory scan of one CSS stream. No imports or linked files are followed."""
import json
import re
import sys


def review(css):
    masked = re.sub(r"""/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""",
                    lambda m: re.sub(r"[^\n]", " ", m[0]), css, flags=re.S)
    stack, findings, rules = [], [], 0
    has_reduce = False
    line = 1
    for token in re.finditer(r"([^{};]*)([{};]|$)", masked.lower()):
        value, end = token.groups()
        start = line + value[:len(value)-len(value.lstrip())].count("\n")
        line += value.count("\n")
        if end == "{":
            reduce = bool(re.search(r"prefers-reduced-motion\s*:\s*reduce\b", value))
            has_reduce |= reduce
            stack.append(reduce)
            continue
        prop, _, body = value.strip().partition(":")
        prop = prop.strip()
        if re.fullmatch(r"(?:-webkit-)?(?:animation|transition)(?:-[a-z-]+)?", prop):
            times = [float(v) * (1000 if unit == "s" else 1)
                     for v, unit in re.findall(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b", body)]
            flags = []
            if re.search(r"\binfinite\b", body):
                flags.append("check-pause")
            if any(t > 600 for t in times):
                flags.append("check-delay-or-duration")
            if re.search(r"\ball\b", body) and prop.startswith("transition"):
                flags.append("check-transition-all")
            if (any(t > 0 for t in times) or flags or
                    (not times and body.strip() not in {"none", "initial", "unset", "0"})):
                rules += 1
                if any(stack) and (any(t > 50 for t in times) or "check-pause" in flags):
                    flags.append("review-reduced-state")
            if flags:
                findings.append({"line": start, "review": flags})
        if end == "}":
            if not stack:
                raise ValueError()
            stack.pop()
    if stack:
        raise ValueError()
    return {"motion_declarations": rules, "reduce_query_seen": has_reduce,
            "check_reduced_fallback": bool(rules and not has_reduce), "advisories": findings}


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(524289)
        if len(raw) > 524288:
            raise ValueError()
        print(json.dumps(review(raw.decode("utf-8"))))
    except ValueError:
        sys.exit("Use a complete UTF-8 stylesheet of at most 512 KiB.")
