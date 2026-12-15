"""Bounded lexical leads for brace-based source, without running project code."""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass


JS_EXTENSIONS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
LOOP_METHODS = {"forEach", "map", "filter", "reduce", "reduceRight", "some", "every", "find", "findIndex", "flatMap"}
SEARCH_METHODS = {"includes", "indexOf", "lastIndexOf", "find", "findIndex", "contains"}
QUERY_NAMES = {
    "fetch", "request", "query", "execute", "findMany", "findOne", "findUnique",
    "find_many", "find_one", "select", "where",
}
RENDER_METHODS = {"filter", "map", "flatMap", "sort", "toSorted", "reduce"}
GROUPS = {"(": ")", "[": "]", "{": "}"}
EXPRESSION_OPERATORS = {
    ".", "?.", "?", ":", "=", "+", "-", "*", "/", "%", "&", "|", "^", "<", ">",
}
CONTINUATION_START = EXPRESSION_OPERATORS | {"(", "[", "in", "instanceof", "<literal>"}
CONTINUATION_END = EXPRESSION_OPERATORS | {"await", "new", "typeof", "delete", "void", "yield", "!", "~"}
REGEX_LITERAL = re.compile(r"/(?:\\[^\n]|\[(?:\\[^\n]|[^\]\\\n])*\]|[^/\[\\\n])+/[a-zA-Z]*")
TOKENS = re.compile(
    r"(?P<space>\s+)|(?P<comment>//[^\n]*|/\*[\s\S]*?(?:\*/|\Z))|"
    r"(?P<quote>\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)|"
    r"'(?:\\[\s\S]|[^'\\])*(?:'|\Z)|"
    r"`(?:\\[\s\S]|[^`\\])*(?:`|\Z))|"
    r"(?P<word>[A-Za-z_$][\w$]*)|(?P<punct>=>|\?\.|::|[^\s])"
)


@dataclass
class Region:
    start: int
    end: int
    kind: str


def tokenize(source: str, extension: str) -> tuple[list[str], list[int]]:
    words = []
    lines = []
    line = 1
    index = 0
    while index < len(source):
        token = TOKENS.match(source, index)
        assert token is not None
        word = token.group()
        end = token.end()
        if word == "#" and extension in {".rb", ".php"}:
            newline = source.find("\n", end)
            index = len(source) if newline == -1 else newline
            continue
        previous = words[-1] if words else "="
        if word == "/" and extension in JS_EXTENSIONS and previous in {
            "=", "(", "[", "{", ":", ",", ";", "!", "?", "return", "=>",
        }:
            regex = REGEX_LITERAL.match(source, index)
            if regex:
                word, end = regex.group(), regex.end()
                words.append("<literal>")
                lines.append(line)
                index = end
                continue
        if token.lastgroup not in {"space", "comment"}:
            words.append("<literal>" if token.lastgroup == "quote" else word)
            lines.append(line)
        line += word.count("\n")
        index = end
    return words, lines


def delimiter_groups(words: list[str]) -> tuple[dict[int, int], list[int | None]]:
    ends = {}
    parents = []
    stack: list[int] = []
    for index, word in enumerate(words):
        parents.append(stack[-1] if stack else None)
        if word in GROUPS:
            stack.append(index)
        elif stack and word == GROUPS[words[stack[-1]]]:
            ends[stack.pop()] = index
    return ends, parents


def expression_end(
    words: list[str], start: int, limit: int, ends: dict[int, int], lines: list[int] | None,
) -> int:
    index = start
    while index < limit and words[index] not in {",", ";", ")", "]", "}"}:
        if (
            lines is not None and index > start and lines[index] > lines[index - 1]
            and words[index - 1] not in CONTINUATION_END
            and words[index] not in CONTINUATION_START
        ):
            break
        index = ends.get(index, index) + 1
    return index


def body_region(
    words: list[str], start: int, limit: int, ends: dict[int, int], kind: str,
    lines: list[int] | None = None,
) -> Region | None:
    if start >= limit:
        return None
    if words[start] == "{":
        if start in ends:
            return Region(start + 1, ends[start], kind)
        return None
    return Region(start, expression_end(words, start, limit, ends, lines), kind)


def loop_body(
    words: list[str], index: int, end: int, ends: dict[int, int], extension: str, lines: list[int],
) -> Region | None:
    cursor = index + 1
    if words[cursor:cursor + 1] == ["await"]:
        cursor += 1
    if cursor in ends and words[cursor] == "(":
        return body_region(words, ends[cursor] + 1, end, ends, "loop", lines if extension in JS_EXTENSIONS else None)
    if extension in {".go", ".swift"}:
        while cursor < end and words[cursor] not in {"{", "}"}:
            cursor = ends.get(cursor, cursor) + 1
        if cursor < end and words[cursor] == "{":
            return body_region(words, cursor, end, ends, "loop")
    return None


def is_component(name: str) -> bool:
    return len(name) > 1 and name[0].isupper() and name.replace("_", "").isalnum()


def javascript_functions(
    words: list[str], ends: dict[int, int], parents: list[int | None], lines: list[int],
) -> list[Region]:
    regions = []
    openings = {end: start for start, end in ends.items()}
    for index, word in enumerate(words):
        if word not in {"function", "=>"}:
            continue
        parent = parents[index]
        limit = ends.get(parent, len(words))
        kind = "function"

        if word == "function":
            cursor = index + 1
            if words[cursor:cursor + 1] == ["*"]:
                cursor += 1
            name = ""
            if words[cursor:cursor + 1] != ["("] and cursor < limit:
                name = words[cursor]
                cursor += 1
            if words[cursor:cursor + 1] != ["("] or cursor not in ends:
                continue
            start = ends[cursor] + 1
            function_start = index
        else:
            start = index + 1
            params = index - 1
            function_start = openings.get(params, params)
            name = ""
        if function_start > 0 and words[function_start - 1] == "async":
            function_start -= 1
        if function_start >= 3 and words[function_start - 1] == "=" and words[function_start - 3] in {
            "const", "let", "var",
        }:
            name = words[function_start - 2]

        # Only an inline first argument of a recognized iterator inherits the
        # caller's loop context. Other function bodies may run much later.
        if (
            parent is not None and function_start == parent + 1 and parent >= 2
            and words[parent] == "(" and words[parent - 1] in LOOP_METHODS
            and words[parent - 2] in {".", "?."}
        ):
            kind = "callback"
        elif is_component(name):
            kind = "component"
        region = body_region(words, start, limit, ends, kind, lines)
        if region is not None:
            regions.append(region)
    return regions


def scan_patterns(source: str, extension: str):
    """Yield (line, kind) for recognized loop and render patterns."""
    words, lines = tokenize(source, extension)
    ends, parents = delimiter_groups(words)
    regions = defaultdict(list)
    loop_headers = set()
    trailing_while = set()

    for index, word in enumerate(words):
        if word not in {"for", "while", "do", "repeat"}:
            continue
        if index and words[index - 1] in {".", "?."}:
            continue
        if word in {"do", "repeat"}:
            if word == "repeat" and extension != ".swift":
                continue
            body = index + 1
            if body not in ends or words[body] != "{":
                continue
            condition = ends[body] + 1
            if words[condition:condition + 1] != ["while"]:
                continue
            trailing_while.add(condition)
            loop_headers.add(index)
            regions[body + 1].append(Region(body + 1, ends[body], "loop"))
            continue

        condition = index + 1
        if word == "while" and condition in ends and words[condition] == "(":
            regions[condition + 1].append(Region(condition + 1, ends[condition], "loop"))
        if index in trailing_while:
            continue
        end = ends.get(parents[index], len(words))
        region = loop_body(words, index, end, ends, extension, lines)
        if region is not None:
            regions[region.start].append(region)
            loop_headers.add(index)

    javascript = extension in JS_EXTENSIONS
    if javascript:
        for region in javascript_functions(words, ends, parents, lines):
            regions[region.start].append(region)

    active: list[tuple[int, int, bool]] = []
    for index, word in enumerate(words):
        while active and active[-1][0] <= index:
            active.pop()
        _, depth, in_component = active[-1] if active else (0, 0, False)
        for region in sorted(regions.get(index, ()), key=lambda item: -item.end):
            if region.end <= index:
                continue
            if region.kind in {"loop", "callback"}:
                depth += 1
            else:
                depth = 0
                in_component = region.kind == "component"
            active.append((region.end, depth, in_component))

        line = lines[index]
        is_call = words[index + 1:index + 2] == ["("]
        is_method = index > 0 and words[index - 1] in {".", "?.", "::"}
        is_iterator = is_call and is_method and word in LOOP_METHODS
        if depth and (index in loop_headers or is_iterator):
            yield line, "nested-or-callback-loop"
        if index in loop_headers or not is_call:
            continue
        if depth:
            if (is_method and word in SEARCH_METHODS) or word == "in_array":
                yield line, "membership-in-loop"
            if word in {"sort", "sorted", "toSorted"}:
                yield line, "sort-in-loop"
            if word in QUERY_NAMES or (is_method and words[index - 2:index] == ["axios", "."]):
                yield line, "io-or-query-in-loop"
        if in_component and is_method and word in RENDER_METHODS:
            yield line, "render-derived-work"
