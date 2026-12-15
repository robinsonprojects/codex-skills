#!/usr/bin/env python3
"""Find static leads for a complexity review without running project code."""

from __future__ import annotations

import argparse
import ast
import heapq
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tokenize
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable

from source_patterns import JS_EXTENSIONS, scan_patterns


DEFAULT_EXCLUDES = {
    ".git", ".hg", ".svn", "node_modules", "vendor", "dist", "build", ".next",
    ".nuxt", "coverage", "__pycache__", ".venv", "venv", "target", ".turbo",
}
TEXT_EXTENSIONS = JS_EXTENSIONS | {
    ".py", ".java", ".go", ".rb", ".php", ".cs", ".cpp", ".cc", ".c", ".h", ".hpp", ".swift",
}
QUERY_NAMES = {
    "fetch", "request", "query", "execute", "find_one", "find_many", "select", "where",
}
LEADS = {
    "nested-loop": (
        "high", "An iteration runs inside another iteration.",
        "Check the bounds of both passes and whether an index, grouping, or batching would help.",
    ),
    "nested-or-callback-loop": (
        "high", "A loop or collection iterator appears inside iterative code.",
        "Check the bounds of both passes and whether an index or grouping would help.",
    ),
    "membership-in-loop": (
        "medium", "A search inside iterative code may scan its receiver on each pass.",
        "Resolve the receiver type and check its size before considering a precomputed lookup.",
    ),
    "sort-in-loop": (
        "high", "Sorting appears inside iterative code.",
        "Check whether the sort input changes and whether intermediate order is observed.",
    ),
    "repeated-scan": (
        "medium", "A collection or text operation may repeat work inside a loop.",
        "Check its input and consumption, then consider one pass or an index.",
    ),
    "io-or-query-in-loop": (
        "high", "A call inside iterative code may perform I/O.",
        "Trace the callee and count round trips before considering batching or preloading.",
    ),
    "render-derived-work": (
        "medium", "A collection transform appears in a likely component body.",
        "Check render frequency and collection size before moving or memoizing the work.",
    ),
    "parse-error": (
        "info", "Full Python AST coverage was unavailable for this file.",
        "Inspect manually or rerun with a Python interpreter that supports the source syntax.",
    ),
}


@dataclass
class Finding:
    path: str
    line: int
    severity: str
    kind: str
    message: str
    suggestion: str


@dataclass
class Coverage:
    discovery: str = "filesystem"
    files_scanned: int = 0
    python_parse_errors: int = 0
    findings_total: int = 0
    findings_omitted: int = 0
    skipped: Counter[str] = field(default_factory=Counter)


def make_finding(path: str, line: int, kind: str) -> Finding:
    severity, message, suggestion = LEADS[kind]
    return Finding(path, line, severity, kind, message, suggestion)


def git_paths(root: Path) -> list[Path] | None:
    tried = set()
    for directory in os.get_exec_path():
        executable = shutil.which("git", path=directory or os.curdir)
        if executable is None:
            continue
        executable = os.path.abspath(executable)
        if executable in tried:
            continue
        tried.add(executable)
        try:
            command = subprocess.run(
                [executable, "-c", "core.fsmonitor=false", "ls-files", "-z",
                 "--cached", "--others", "--exclude-standard", "--", "."],
                cwd=root, capture_output=True, check=True, timeout=15,
                env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
            )
        except FileNotFoundError:
            continue
        except subprocess.CalledProcessError as exc:
            # A platform stub can be first on PATH while Git itself is unavailable.
            if exc.returncode == getattr(os, "EX_UNAVAILABLE", 69):
                continue
            return None
        except (OSError, subprocess.TimeoutExpired):
            return None
        return sorted({root / os.fsdecode(name) for name in command.stdout.split(b"\0") if name})
    return None


def discover(
    root: Path, excludes: set[str], include_ignored: bool, coverage: Coverage,
) -> Iterable[Path]:
    if root.is_file():
        coverage.discovery = "single-file"
        yield root
        return
    if not include_ignored:
        files = git_paths(root)
        if files is not None:
            coverage.discovery = "git"
            for path in files:
                parts = path.relative_to(root).parts
                if path.suffix.lower() in TEXT_EXTENSIONS and not excludes.intersection(parts[:-1]):
                    yield path
            return
    else:
        coverage.discovery = "filesystem-including-ignored"

    def skipped_dir(_error: OSError) -> None:
        coverage.skipped["unreadable_directories"] += 1

    for dirname, dirs, files in os.walk(root, onerror=skipped_dir):
        dirs[:] = sorted(name for name in dirs if name not in excludes)
        for name in sorted(files):
            path = Path(dirname) / name
            if path.suffix.lower() in TEXT_EXTENSIONS:
                yield path


def read_source(path: Path, max_bytes: int, coverage: Coverage) -> str | None:
    try:
        if not stat.S_ISREG(path.lstat().st_mode) or path.resolve(strict=True) != path:
            coverage.skipped["non_regular_or_symlink"] += 1
            return None
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        with os.fdopen(os.open(path, flags), "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                coverage.skipped["non_regular_or_symlink"] += 1
                return None
            data = source.read(max_bytes + 1)
    except (OSError, RuntimeError):
        coverage.skipped["unreadable_or_missing"] += 1
        return None

    if len(data) > max_bytes:
        coverage.skipped["too_large"] += 1
        return None
    if b"\0" in data:
        coverage.skipped["binary"] += 1
        return None
    if path.suffix.lower() == ".py":
        try:
            encoding = tokenize.detect_encoding(io.BytesIO(data).readline)[0]
            return data.decode(encoding)
        except (SyntaxError, UnicodeError, LookupError):
            coverage.skipped["invalid_python_encoding"] += 1
            return None
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("latin-1")


class PythonVisitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.loop_depth = 0
        self.leads: list[tuple[int, str]] = []

    def add(self, node: ast.AST, kind: str) -> None:
        self.leads.append((getattr(node, "lineno", 1), kind))

    def visit_nodes(self, nodes: Iterable[ast.AST]) -> None:
        for node in nodes:
            self.visit(node)

    def begin_loop(self, location: ast.AST) -> None:
        if self.loop_depth:
            self.add(location, "nested-loop")
        self.loop_depth += 1

    def visit_For(self, node: ast.For | ast.AsyncFor) -> None:
        self.visit(node.iter)
        self.begin_loop(node)
        self.visit(node.target)
        self.visit_nodes(node.body)
        self.loop_depth -= 1
        self.visit_nodes(node.orelse)

    visit_AsyncFor = visit_For

    def visit_While(self, node: ast.While) -> None:
        self.begin_loop(node)
        self.visit(node.test)
        self.visit_nodes(node.body)
        self.loop_depth -= 1
        self.visit_nodes(node.orelse)

    def visit_comprehension_body(
        self, node: ast.ListComp | ast.SetComp | ast.DictComp | ast.GeneratorExp,
        results: Iterable[ast.AST],
    ) -> None:
        for index, generator in enumerate(node.generators):
            self.visit(generator.iter)
            self.begin_loop(node if index == 0 else generator.target)
            self.visit(generator.target)
            self.visit_nodes(generator.ifs)
        self.visit_nodes(results)
        self.loop_depth -= len(node.generators)

    def visit_ListComp(self, node: ast.ListComp | ast.SetComp) -> None:
        self.visit_comprehension_body(node, (node.elt,))

    visit_SetComp = visit_ListComp

    def visit_DictComp(self, node: ast.DictComp) -> None:
        self.visit_comprehension_body(node, (node.key, node.value))

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> None:
        # The first iterable's expression is evaluated now. The remaining work
        # runs when a caller consumes the generator, possibly in another scope.
        depth = self.loop_depth
        self.visit(node.generators[0].iter)
        self.loop_depth = 0
        for index, generator in enumerate(node.generators):
            if index:
                self.visit(generator.iter)
            self.begin_loop(node if index == 0 else generator.target)
            self.visit(generator.target)
            self.visit_nodes(generator.ifs)
        self.visit(node.elt)
        self.loop_depth = depth

    def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda) -> None:
        # Decorators and default arguments run at definition time. The body
        # belongs to a separate invocation and must not inherit outer loops.
        self.visit(node.args)
        if not isinstance(node, ast.Lambda):
            self.visit_nodes(node.decorator_list)
            if node.returns is not None:
                self.visit(node.returns)
        depth = self.loop_depth
        self.loop_depth = 0
        if isinstance(node, ast.Lambda):
            self.visit(node.body)
        else:
            self.visit_nodes(node.body)
        self.loop_depth = depth

    visit_AsyncFunctionDef = visit_FunctionDef
    visit_Lambda = visit_FunctionDef

    def visit_Compare(self, node: ast.Compare) -> None:
        if self.loop_depth:
            for operator, receiver in zip(node.ops, node.comparators):
                if isinstance(operator, (ast.In, ast.NotIn)) and not fixed_size_literal(receiver):
                    self.add(node, "membership-in-loop")
                    break
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if self.loop_depth:
            func = node.func
            if isinstance(func, ast.Name) and func.id == "sorted":
                self.add(node, "sort-in-loop")
            elif isinstance(func, ast.Attribute) and func.attr == "sort":
                self.add(node, "sort-in-loop")
            elif isinstance(func, ast.Attribute) and func.attr in {"count", "index", "find", "rfind"}:
                self.add(node, "repeated-scan")
            elif (
                isinstance(func, ast.Name) and func.id in QUERY_NAMES
                or isinstance(func, ast.Attribute) and func.attr in QUERY_NAMES
            ):
                self.add(node, "io-or-query-in-loop")
        self.generic_visit(node)


def fixed_size_literal(node: ast.AST) -> bool:
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return len(node.elts) <= 16 and all(isinstance(item, ast.Constant) for item in node.elts)
    if isinstance(node, ast.Dict):
        return len(node.keys) <= 16 and all(isinstance(key, ast.Constant) for key in node.keys)
    return isinstance(node, ast.Constant) and (
        not isinstance(node.value, (str, bytes)) or len(node.value) <= 64
    )


def scan_python(text: str) -> list[tuple[int, str]]:
    try:
        visitor = PythonVisitor()
        visitor.visit(ast.parse(text))
    except SyntaxError as exc:
        return [(exc.lineno or 1, "parse-error")]
    except (RecursionError, ValueError):
        return [(1, "parse-error")]
    return visitor.leads


def order(finding: Finding) -> tuple[int, str, int, str]:
    rank = {"high": 0, "medium": 1, "info": 2}
    return rank[finding.severity], finding.path, finding.line, finding.kind


def scan(
    target: Path, excludes: set[str], include_ignored: bool, max_bytes: int, coverage: Coverage,
) -> Iterable[Finding]:
    scope = target.parent if target.is_file() else target
    for path in discover(target, excludes, include_ignored, coverage):
        text = read_source(path, max_bytes, coverage)
        if text is None:
            continue
        coverage.files_scanned += 1
        extension = path.suffix.lower()
        leads = scan_python(text) if extension == ".py" else scan_patterns(text, extension)
        name = path.relative_to(scope).as_posix()
        for line_number, kind in sorted(set(leads)):
            coverage.findings_total += 1
            if kind == "parse-error":
                coverage.python_parse_errors += 1
            yield make_finding(name, line_number, kind)


def render_markdown(findings: list[Finding], coverage: Coverage) -> str:
    lines = ["# Complexity Hotspots", ""]
    lines.append(
        f"Scanned {coverage.files_scanned} supported files ({coverage.discovery}). "
        f"Python files without AST coverage: {coverage.python_parse_errors}."
    )
    if coverage.skipped:
        reasons = ", ".join(f"{reason.replace('_', ' ')}: {count}" for reason, count in sorted(coverage.skipped.items()))
        lines.append(f"Skipped supported files or directories: {reasons}.")
    if coverage.findings_omitted:
        lines.append(f"Output limit omitted {coverage.findings_omitted} of {coverage.findings_total} leads.")
    lines.append("")
    if not coverage.files_scanned:
        lines.append("No supported files were scanned.")
    elif not coverage.findings_total:
        lines.append("No obvious complexity hotspots found by heuristic scanning.")
    for finding in findings:
        lines.extend((
            f"## {finding.severity.upper()} {finding.kind}",
            f"- Location: `{finding.path}:{finding.line}`",
            f"- Finding: {finding.message}",
            f"- Suggestion: {finding.suggestion}",
            "",
        ))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository, directory, or supported source file.")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--exclude", action="append", default=[], help="Additional directory name to exclude.")
    parser.add_argument("--include-ignored", action="store_true", help="Include Git-ignored files within the scope.")
    parser.add_argument("--max-findings", type=int, default=80, help="Maximum leads to print (default: 80).")
    parser.add_argument("--max-file-bytes", type=int, default=1_048_576, help="Skip files above this size (default: 1 MiB).")
    parser.add_argument("--stats", action="store_true", help="Write scan coverage as JSON to stderr.")
    args = parser.parse_args()

    if args.max_findings < 0 or args.max_file_bytes < 1:
        parser.error("--max-findings must be nonnegative and --max-file-bytes must be positive")
    try:
        requested = Path(args.root).absolute()
        target = requested.resolve(strict=True)
    except (OSError, RuntimeError):
        parser.error(f"cannot resolve scan target: {args.root}")
    if requested.is_symlink() or not (target.is_dir() or target.is_file()):
        parser.error(f"scan target must be a regular file or directory: {args.root}")
    if target.is_file() and target.suffix.lower() not in TEXT_EXTENSIONS:
        parser.error(f"unsupported source file: {args.root}")

    coverage = Coverage()
    leads = scan(target, DEFAULT_EXCLUDES | set(args.exclude), args.include_ignored, args.max_file_bytes, coverage)
    if args.max_findings:
        findings = heapq.nsmallest(args.max_findings, leads, key=order)
    else:
        for _ in leads:
            pass
        findings = []
    coverage.findings_omitted = coverage.findings_total - len(findings)

    if args.format == "json":
        print(json.dumps([asdict(finding) for finding in findings], indent=2))
    else:
        print(render_markdown(findings, coverage))
    if args.stats:
        stats = {**vars(coverage), "skipped": dict(coverage.skipped)}
        print(json.dumps(stats, sort_keys=True), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
