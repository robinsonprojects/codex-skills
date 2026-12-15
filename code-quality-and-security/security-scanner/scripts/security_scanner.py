#!/usr/bin/env python3
"""
Security Code Review Scanner

A lightweight static analysis tool that scans project directories for common
security vulnerabilities including hardcoded secrets, injection patterns,
weak cryptography, and sensitive file exposure.

Usage:
    python3 security_scanner.py /path/to/project
    python3 security_scanner.py . --json > report.json
    python3 security_scanner.py . --min-severity high
    python3 security_scanner.py . --sarif > report.sarif
    python3 security_scanner.py . --update-baseline
    python3 security_scanner.py . --ci
    python3 security_scanner.py . --ci --preview-url https://preview.example.netlify.app
    python3 security_scanner.py . --enable-validators  # trusted repos only

Dependencies:
    Optional: pip install pathspec
    Optional CI tooling: npm, pip-audit, gitleaks, bandit, semgrep
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import hashlib
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from enum import IntEnum
from pathlib import Path
from typing import Callable, Generator

try:
    import pathspec
except ImportError:
    pathspec = None  # Will use basic ignore patterns


class Severity(IntEnum):
    """Severity levels for findings."""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

    def __str__(self) -> str:
        return self.name


@dataclass
class Finding:
    """A single security finding."""
    rule_id: str
    file: str
    line: int
    severity: Severity
    category: str
    message: str
    snippet: str
    remediation: str

    @property
    def fingerprint(self) -> str:
        """Stable fingerprint used for baseline/suppressions."""
        raw = f"{self.rule_id}|{self.file}|{self.line}|{self.message}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON output."""
        return {
            "rule_id": self.rule_id,
            "fingerprint": self.fingerprint,
            "file": self.file,
            "line": self.line,
            "severity": self.severity.name,
            "category": self.category,
            "message": self.message,
            "snippet": self.snippet.strip(),
            "remediation": self.remediation
        }


@dataclass
class SecurityRule:
    """A security rule with pattern and metadata."""
    name: str
    pattern: re.Pattern
    severity: Severity
    category: str
    message: str
    remediation: str
    file_patterns: list[str] = field(default_factory=list)  # Empty = all files


@dataclass
class SuppressionRules:
    """Suppression/baseline entries loaded from .security-scan-ignore."""
    fingerprints: set[str] = field(default_factory=set)
    rule_ids: set[str] = field(default_factory=set)
    file_globs: list[str] = field(default_factory=list)
    message_contains: list[str] = field(default_factory=list)

    def matches(self, finding: Finding) -> bool:
        if finding.fingerprint in self.fingerprints:
            return True
        if finding.rule_id in self.rule_ids:
            return True
        if any(fnmatch.fnmatch(finding.file, pattern) for pattern in self.file_globs):
            return True
        lowered = finding.message.lower()
        if any(fragment.lower() in lowered for fragment in self.message_contains):
            return True
        return False


@dataclass
class ValidatorHooks:
    """Optional hook functions loaded from .security_validators.py."""
    validate_finding: Callable[[Finding], bool | None] | None = None
    validate_secret_candidate: Callable[[str, str, str, int], bool | None] | None = None


@dataclass
class CICheckResult:
    """Result for a single CI gate check."""
    name: str
    status: str  # pass | fail | warn | skip
    message: str
    command: str = ""
    details: dict = field(default_factory=dict)
    stdout_excerpt: str = ""
    stderr_excerpt: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "status": self.status,
            "message": self.message,
            "command": self.command,
            "details": self.details,
            "stdout_excerpt": self.stdout_excerpt,
            "stderr_excerpt": self.stderr_excerpt,
        }


@dataclass
class CIGateReport:
    """Unified output for pre-deploy CI checks."""
    project: str
    overall_status: str
    duration_seconds: float
    checks: list[CICheckResult] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "project": self.project,
            "overall_status": self.overall_status,
            "duration_seconds": round(self.duration_seconds, 3),
            "checks": [check.to_dict() for check in self.checks],
        }


# ==============================================================================
# Security Rules Definition
# ==============================================================================

SECURITY_RULES: list[SecurityRule] = [
    # -------------------------------------------------------------------------
    # HARDCODED SECRETS
    # -------------------------------------------------------------------------
    SecurityRule(
        name="hardcoded_api_key",
        pattern=re.compile(
            r'''(?:api[_-]?key|apikey)\s*[:=]\s*["\']([a-zA-Z0-9_\-]{20,})["\']''',
            re.IGNORECASE
        ),
        severity=Severity.CRITICAL,
        category="Secrets",
        message="Hardcoded API key detected",
        remediation="Move to environment variable: os.environ.get('API_KEY')"
    ),
    SecurityRule(
        name="hardcoded_password",
        pattern=re.compile(
            r'''(?:password|passwd|pwd|secret)\s*[:=]\s*["\'](?![\s\*]+["\'])[^"\']{4,}["\']''',
            re.IGNORECASE
        ),
        severity=Severity.CRITICAL,
        category="Secrets",
        message="Hardcoded password or secret detected",
        remediation="Use environment variables or a secrets manager"
    ),
    SecurityRule(
        name="aws_access_key",
        pattern=re.compile(r'''AKIA[0-9A-Z]{16}'''),
        severity=Severity.CRITICAL,
        category="Secrets",
        message="AWS Access Key ID detected",
        remediation="Remove immediately and rotate the key. Use IAM roles or environment variables."
    ),
    SecurityRule(
        name="aws_secret_key",
        pattern=re.compile(r'''(?:aws_secret|secret_access_key)\s*[:=]\s*["\']([A-Za-z0-9/+=]{40})["\']''', re.IGNORECASE),
        severity=Severity.CRITICAL,
        category="Secrets",
        message="AWS Secret Access Key detected",
        remediation="Remove immediately and rotate the key. Use IAM roles or environment variables."
    ),
    SecurityRule(
        name="github_token",
        pattern=re.compile(r'''(?:ghp_[a-zA-Z0-9]{36}|github_pat_[a-zA-Z0-9]{22}_[a-zA-Z0-9]{59})'''),
        severity=Severity.CRITICAL,
        category="Secrets",
        message="GitHub Personal Access Token detected",
        remediation="Remove and regenerate the token. Use GITHUB_TOKEN environment variable."
    ),
    SecurityRule(
        name="private_key",
        pattern=re.compile(r'''-----BEGIN (?:RSA |DSA |EC |OPENSSH )?PRIVATE KEY-----'''),
        severity=Severity.CRITICAL,
        category="Secrets",
        message="Private key embedded in code",
        remediation="Remove private key from code. Store securely and reference via path."
    ),
    SecurityRule(
        name="jwt_secret",
        pattern=re.compile(
            r'''(?:jwt[_-]?secret|token[_-]?secret)\s*[:=]\s*["\']([^"\']{8,})["\']''',
            re.IGNORECASE
        ),
        severity=Severity.CRITICAL,
        category="Secrets",
        message="Hardcoded JWT secret detected",
        remediation="Move JWT secret to environment variable or secrets manager"
    ),
    SecurityRule(
        name="generic_secret_assignment",
        pattern=re.compile(
            r'''(?:secret|token|bearer|auth)[_-]?(?:key|token)?\s*[:=]\s*["\']([a-zA-Z0-9_\-]{16,})["\']''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Secrets",
        message="Potential hardcoded secret or token",
        remediation="Review if this is a real secret. If so, move to environment variable."
    ),

    # -------------------------------------------------------------------------
    # SQL INJECTION
    # -------------------------------------------------------------------------
    SecurityRule(
        name="sql_injection_fstring",
        pattern=re.compile(
            r'''(?:execute|cursor\.execute|query)\s*\(\s*f["\'].*?(?:SELECT|INSERT|UPDATE|DELETE|WHERE).*?\{.*?\}''',
            re.IGNORECASE | re.DOTALL
        ),
        severity=Severity.CRITICAL,
        category="Injection",
        message="SQL injection via f-string interpolation",
        remediation="Use parameterized queries: cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))"
    ),
    SecurityRule(
        name="sql_injection_format",
        pattern=re.compile(
            r'''(?:execute|query)\s*\(\s*["\'].*?(?:SELECT|INSERT|UPDATE|DELETE).*?%s.*?["\'].*?%''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Injection",
        message="Potential SQL injection via string formatting",
        remediation="Use parameterized queries instead of string formatting"
    ),
    SecurityRule(
        name="sql_injection_concat",
        pattern=re.compile(
            r'''["\'].*?(?:SELECT|INSERT|UPDATE|DELETE|WHERE).*?["\']\s*\+\s*(?!["\'0-9])''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Injection",
        message="Potential SQL injection via string concatenation",
        remediation="Use parameterized queries instead of string concatenation"
    ),

    # -------------------------------------------------------------------------
    # COMMAND INJECTION
    # -------------------------------------------------------------------------
    SecurityRule(
        name="command_injection_system",
        pattern=re.compile(
            r'''os\.system\s*\([^)]*(?:\+|\.format|f["\']|\%)''',
            re.IGNORECASE
        ),
        severity=Severity.CRITICAL,
        category="Injection",
        message="Command injection via os.system with dynamic input",
        remediation="Use subprocess with shell=False and pass arguments as a list"
    ),
    SecurityRule(
        name="command_injection_shell_true",
        pattern=re.compile(
            r'''subprocess\.(?:call|run|Popen)\s*\([^)]*shell\s*=\s*True''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Injection",
        message="Subprocess with shell=True is vulnerable to injection",
        remediation="Use shell=False and pass command as a list: subprocess.run(['ls', '-la'])"
    ),
    SecurityRule(
        name="command_injection_eval",
        pattern=re.compile(r'''(?<![\w.])eval\s*\([^)]*(?:\+|\.format|f["\']|request|input)'''),
        severity=Severity.CRITICAL,
        category="Injection",
        message="eval() with dynamic input allows arbitrary code execution",
        remediation="Avoid eval(). Use ast.literal_eval() for data or find a safer alternative."
    ),
    SecurityRule(
        name="command_injection_exec",
        pattern=re.compile(r'''(?<![\w.])exec\s*\([^)]*(?:\+|\.format|f["\']|request|input)'''),
        severity=Severity.CRITICAL,
        category="Injection",
        message="exec() with dynamic input allows arbitrary code execution",
        remediation="Avoid exec() with user input. Find a safer alternative."
    ),

    # -------------------------------------------------------------------------
    # WEAK CRYPTOGRAPHY
    # -------------------------------------------------------------------------
    SecurityRule(
        name="weak_hash_md5",
        pattern=re.compile(r'''(?:hashlib\.md5|MD5\.new|md5\()'''),
        severity=Severity.MEDIUM,
        category="Cryptography",
        message="MD5 is cryptographically broken",
        remediation="Use SHA-256 or better: hashlib.sha256(). For passwords, use bcrypt or argon2."
    ),
    SecurityRule(
        name="weak_hash_sha1",
        pattern=re.compile(r'''(?:hashlib\.sha1|SHA\.new|sha1\()'''),
        severity=Severity.MEDIUM,
        category="Cryptography",
        message="SHA-1 is cryptographically weak",
        remediation="Use SHA-256 or better. For passwords, use bcrypt or argon2."
    ),
    SecurityRule(
        name="weak_random",
        pattern=re.compile(
            r'''(?:random\.(?:random|randint|choice|sample))\s*\(.*?(?:token|secret|password|key|salt|nonce)''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Cryptography",
        message="Using random module for security-sensitive values",
        remediation="Use secrets module: secrets.token_hex(), secrets.token_urlsafe()"
    ),
    SecurityRule(
        name="ecb_mode",
        pattern=re.compile(r'''(?:MODE_ECB|AES\.new\([^)]*,\s*AES\.MODE_ECB)'''),
        severity=Severity.HIGH,
        category="Cryptography",
        message="ECB mode is insecure - identical blocks produce identical ciphertext",
        remediation="Use AES-GCM or AES-CBC with proper IV"
    ),

    # -------------------------------------------------------------------------
    # PATH TRAVERSAL / FILE ACCESS
    # -------------------------------------------------------------------------
    SecurityRule(
        name="path_traversal",
        pattern=re.compile(
            r'''(?:^|[^\w.])open\s*\([^)]*(?:request|input|argv|args)''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Path Traversal",
        message="File open with user-controlled path may allow directory traversal",
        remediation="Validate paths: use os.path.realpath() and check prefix against allowed directory"
    ),
    SecurityRule(
        name="path_join_unsafe",
        pattern=re.compile(
            r'''os\.path\.join\s*\([^)]*(?:request|input)''',
            re.IGNORECASE
        ),
        severity=Severity.MEDIUM,
        category="Path Traversal",
        message="Path join with user input - verify path stays within intended directory",
        remediation="After joining, verify: os.path.realpath(path).startswith(allowed_base)"
    ),

    # -------------------------------------------------------------------------
    # UNSAFE DESERIALIZATION
    # -------------------------------------------------------------------------
    SecurityRule(
        name="pickle_load",
        pattern=re.compile(r"""pickle\.loads?\s*\("""),
        severity=Severity.HIGH,
        category="Deserialization",
        message="pickle.load can execute arbitrary code during deserialization",
        remediation="Avoid pickle for untrusted data. Use JSON or other safe formats."
    ),
    SecurityRule(
        name="yaml_unsafe_load",
        pattern=re.compile(r'''yaml\.load\s*\((?![^)]*Loader\s*=\s*yaml\.SafeLoader)'''),
        severity=Severity.HIGH,
        category="Deserialization",
        message="yaml.load without SafeLoader can execute arbitrary code",
        remediation="Use yaml.safe_load() or yaml.load(data, Loader=yaml.SafeLoader)"
    ),

    # -------------------------------------------------------------------------
    # XSS / TEMPLATE INJECTION
    # -------------------------------------------------------------------------
    SecurityRule(
        name="xss_innerHTML",
        pattern=re.compile(r'''\.innerHTML\s*=(?!\s*["\'][^"\']*["\'])'''),
        severity=Severity.HIGH,
        category="XSS",
        message="innerHTML with dynamic content may enable XSS",
        remediation="Use textContent for text, or sanitize HTML with DOMPurify",
        file_patterns=["*.js", "*.ts", "*.jsx", "*.tsx", "*.html"]
    ),
    SecurityRule(
        name="xss_document_write",
        pattern=re.compile(r'''document\.write\s*\((?!\s*["\'])'''),
        severity=Severity.HIGH,
        category="XSS",
        message="document.write with dynamic content may enable XSS",
        remediation="Use DOM manipulation methods instead",
        file_patterns=["*.js", "*.ts", "*.html"]
    ),
    SecurityRule(
        name="template_unescaped",
        pattern=re.compile(r'''\{\{\{.*?\}\}\}|\{%\s*autoescape\s+false'''),
        severity=Severity.HIGH,
        category="XSS",
        message="Unescaped template output may enable XSS",
        remediation="Use escaped output {{ }} or ensure content is pre-sanitized",
        file_patterns=["*.html", "*.jinja", "*.jinja2", "*.hbs", "*.mustache"]
    ),

    # -------------------------------------------------------------------------
    # MISCELLANEOUS
    # -------------------------------------------------------------------------
    SecurityRule(
        name="debug_enabled",
        pattern=re.compile(r'''DEBUG\s*=\s*True'''),
        severity=Severity.MEDIUM,
        category="Configuration",
        message="Debug mode enabled - may expose sensitive information in production",
        remediation="Set DEBUG=False in production or use environment variable"
    ),
    SecurityRule(
        name="binding_all_interfaces",
        pattern=re.compile(r'''(?:host|bind)\s*[:=]\s*["\']0\.0\.0\.0["\']'''),
        severity=Severity.LOW,
        category="Configuration",
        message="Binding to 0.0.0.0 exposes service to all network interfaces",
        remediation="Bind to 127.0.0.1 for local-only access or use firewall rules"
    ),
    SecurityRule(
        name="cors_allow_all",
        pattern=re.compile(
            r'''(?:Access-Control-Allow-Origin|cors.*origin)\s*[:=]\s*["\']\*["\']''',
            re.IGNORECASE
        ),
        severity=Severity.MEDIUM,
        category="Configuration",
        message="CORS configured to allow all origins",
        remediation="Restrict to specific trusted origins in production"
    ),
    SecurityRule(
        name="ssl_verify_disabled",
        pattern=re.compile(
            r'''(?:requests|httpx)\.(?:request|get|post|put|patch|delete|head|options)\s*\([^)]*?\bverify\s*=\s*False\b''',
            re.IGNORECASE | re.DOTALL
        ),
        severity=Severity.HIGH,
        category="Configuration",
        message="SSL certificate verification disabled",
        remediation="Enable SSL verification: verify=True or verify='/path/to/cert'",
        file_patterns=["*.py"]
    ),
    SecurityRule(
        name="postmessage_wildcard_origin",
        pattern=re.compile(
            r'''(?:window\.)?postMessage\s*\([^,\n]+,\s*["']\*["']''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Frontend Security",
        message="postMessage() uses wildcard origin '*'",
        remediation="Specify a strict trusted origin instead of '*'.",
        file_patterns=["*.js", "*.ts", "*.jsx", "*.tsx", "*.html"]
    ),
    SecurityRule(
        name="sensitive_data_in_web_storage",
        pattern=re.compile(
            r'''(?:localStorage|sessionStorage)\.setItem\s*\(\s*["'][^"']*(?:token|secret|jwt|auth|password|api[_-]?key)[^"']*["']''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="Frontend Security",
        message="Potential sensitive data stored in localStorage/sessionStorage",
        remediation="Avoid storing secrets in web storage; prefer secure, HttpOnly cookies.",
        file_patterns=["*.js", "*.ts", "*.jsx", "*.tsx"]
    ),
    SecurityRule(
        name="inline_script_template_interpolation",
        pattern=re.compile(
            r'''<script\b[^>]*>[\s\S]*?(?:\{\{.*?\}\}|<%=?[\s\S]*?%>|\$\{[^}]+\})[\s\S]*?</script>''',
            re.IGNORECASE
        ),
        severity=Severity.HIGH,
        category="XSS",
        message="Template interpolation inside inline <script> may enable XSS",
        remediation="Avoid injecting template variables into inline scripts; pass data safely via JSON and strict encoding.",
        file_patterns=["*.html", "*.htm", "*.jinja", "*.jinja2", "*.hbs", "*.mustache"]
    ),
    SecurityRule(
        name="hardcoded_internal_or_staging_url",
        pattern=re.compile(
            r'''https?://(?:localhost|127\.0\.0\.1|0\.0\.0\.0|[A-Za-z0-9.-]*(?:internal|staging|dev|qa)[A-Za-z0-9.-]*)''',
            re.IGNORECASE
        ),
        severity=Severity.MEDIUM,
        category="Configuration",
        message="Hardcoded internal/staging URL detected",
        remediation="Use environment-specific configuration and avoid exposing internal endpoints in public builds."
    ),
    SecurityRule(
        name="assert_used",
        pattern=re.compile(r'''^\s*assert\s+.*(?:request|user|input|auth)''', re.MULTILINE | re.IGNORECASE),
        severity=Severity.MEDIUM,
        category="Logic",
        message="Assert statements can be disabled with python -O flag",
        remediation="Use proper if/raise for security checks, not assert"
    ),
]


# ==============================================================================
# Sensitive File Detection
# ==============================================================================

SENSITIVE_FILE_PATTERNS = [
    ("sensitive_env_file", re.compile(r'''\.env(?:\.[a-z]+)?$''', re.IGNORECASE), Severity.CRITICAL, "Environment file may contain secrets"),
    ("sensitive_ssh_key_file", re.compile(r'''(?:id_rsa|id_dsa|id_ecdsa|id_ed25519)(?:\.pub)?$'''), Severity.CRITICAL, "SSH key file"),
    ("sensitive_pem_file", re.compile(r'''\.pem$'''), Severity.HIGH, "PEM certificate/key file"),
    ("sensitive_private_key_file", re.compile(r'''\.key$'''), Severity.HIGH, "Private key file"),
    ("sensitive_credentials_json", re.compile(r'''credentials\.json$'''), Severity.CRITICAL, "Credentials file"),
    ("sensitive_secrets_config", re.compile(r'''secrets\.(?:json|yaml|yml|toml)$'''), Severity.CRITICAL, "Secrets configuration file"),
    ("sensitive_htpasswd", re.compile(r'''\.htpasswd$'''), Severity.HIGH, "Apache password file"),
    ("sensitive_docker_compose", re.compile(r'''docker-compose.*\.ya?ml$'''), Severity.MEDIUM, "Docker Compose may contain secrets"),
    ("public_source_map", re.compile(r'''\.js\.map$''', re.IGNORECASE), Severity.MEDIUM, "Public source map file may expose source code and sensitive logic"),
]

# Entropy-based secret heuristics
SECRET_NAME_HINTS = re.compile(
    r"""(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|auth|private[_-]?key|client[_-]?secret)""",
    re.IGNORECASE
)
ASSIGNMENT_SECRET_PATTERN = re.compile(
    r"""(?P<name>[A-Za-z_][A-Za-z0-9_-]{1,80})\s*[:=]\s*["'](?P<value>[^"'\\]{20,})["']""",
    re.IGNORECASE
)
MIN_SECRET_ENTROPY = 3.5


# ==============================================================================
# File Discovery
# ==============================================================================

# Extensions to scan
SCAN_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rb", ".php",
    ".sh", ".bash", ".zsh", ".yaml", ".yml", ".json", ".toml", ".ini",
    ".cfg", ".conf", ".config", ".env", ".html", ".htm", ".xml",
    ".sql", ".cs", ".cpp", ".c", ".h", ".rs", ".swift", ".kt", ".scala"
}

# Common extensionless files that frequently contain code or configuration.
SCAN_FILENAMES = {
    "Dockerfile", "Containerfile", "Jenkinsfile", "Makefile", "Procfile",
    "Gemfile", "Rakefile", "Vagrantfile", "Brewfile", "Tiltfile", "justfile",
    "_headers", "_redirects",
}

# Directories to skip (supports glob-style patterns)
SKIP_DIRS = {
    "node_modules", "venv", ".venv", "env", ".env", "__pycache__",
    ".git", ".svn", ".hg", "dist", "build", ".tox", ".pytest_cache",
    ".mypy_cache", "vendor", "target", "bin", "obj", ".idea", ".vscode",
    "coverage", ".coverage", "htmlcov", ".eggs", "*.egg-info"
}

# Built-in ignore globs used when .gitignore or pathspec are unavailable
FALLBACK_IGNORE_PATTERNS = [
    "**/node_modules/**",
    "**/dist/**",
    "**/build/**",
    "**/.git/**",
    "**/.hg/**",
    "**/.svn/**",
    "**/.tox/**",
    "**/.mypy_cache/**",
    "**/.pytest_cache/**",
    "**/.eggs/**",
    "**/*.egg-info/**",
    "**/vendor/**",
    "**/.idea/**",
    "**/.vscode/**",
    "**/venv/**",
    "**/.venv/**",
]

# File size and binary guards for content scanning
MAX_FILE_SIZE_BYTES = 2_000_000
BINARY_SAMPLE_SIZE = 2048
DEFAULT_SUPPRESSIONS_FILE = ".security-scan-ignore"
DEFAULT_CI_TIMEOUT_SECONDS = 180

REQUIRED_SECURITY_HEADERS = {
    "content-security-policy",
    "x-frame-options",
    "x-content-type-options",
    "referrer-policy",
}

NETLIFY_REQUIRED_HEADERS = REQUIRED_SECURITY_HEADERS
NETLIFY_REDIRECT_PATTERN = re.compile(r'''^\s*(\S+)\s+(\S+)\s+(\d{3}!?)(?:\s+.*)?$''')
INTERNAL_OR_STAGING_URL_PATTERN = re.compile(
    r'''https?://(?:localhost|127\.0\.0\.1|0\.0\.0\.0|[A-Za-z0-9.-]*(?:internal|staging|dev|qa)[A-Za-z0-9.-]*)''',
    re.IGNORECASE,
)


def load_gitignore(project_root: Path) -> tuple[pathspec.PathSpec | None, str | None]:
    """
    Load .gitignore patterns if available, including nested .gitignore files.

    Returns a tuple of (PathSpec or None, warning message or None).
    """
    if pathspec is None:
        return None, "pathspec not installed; using built-in ignore patterns"

    gitignore_files = [
        path
        for path in project_root.rglob(".gitignore")
        if ".git" not in path.parts
    ]
    if not gitignore_files:
        return None, "No .gitignore found; using built-in ignore patterns"

    patterns: list[str] = []
    try:
        for gitignore_path in gitignore_files:
            parent_rel = gitignore_path.parent.relative_to(project_root).as_posix()
            with open(gitignore_path, "r", encoding="utf-8", errors="ignore") as f:
                for raw_line in f.read().splitlines():
                    line = raw_line.strip()
                    if not line or line.startswith("#"):
                        continue

                    negated = line.startswith("!")
                    token = line[1:] if negated else line

                    if parent_rel and parent_rel != ".":
                        if token.startswith("/"):
                            token = f"{parent_rel}{token}"
                        else:
                            token = f"{parent_rel}/{token}"

                    if negated:
                        token = f"!{token}"
                    patterns.append(token)

        return pathspec.PathSpec.from_lines("gitwildmatch", patterns), None
    except Exception as exc:
        return None, f"Could not read .gitignore ({exc}); using built-in ignore patterns"


def should_skip_dir(dirname: str) -> bool:
    """Check if directory should be skipped."""
    return any(fnmatch.fnmatch(dirname, pattern) for pattern in SKIP_DIRS)


def shannon_entropy(value: str) -> float:
    """Compute Shannon entropy for secret heuristics."""
    if not value:
        return 0.0
    frequency = {char: value.count(char) / len(value) for char in set(value)}
    return -sum(p * math.log2(p) for p in frequency.values())


def load_suppressions(project_root: Path, suppressions_file: str) -> tuple[SuppressionRules, str | None]:
    """Load baseline/suppression rules from .security-scan-ignore style file."""
    rules = SuppressionRules()
    suppressions_path = Path(suppressions_file)
    if not suppressions_path.is_absolute():
        suppressions_path = project_root / suppressions_file

    if not suppressions_path.exists():
        return rules, None

    try:
        with open(suppressions_path, "r", encoding="utf-8", errors="ignore") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("fingerprint="):
                    rules.fingerprints.add(line.split("=", 1)[1].strip())
                elif line.startswith("rule="):
                    rules.rule_ids.add(line.split("=", 1)[1].strip())
                elif line.startswith("file="):
                    rules.file_globs.append(line.split("=", 1)[1].strip())
                elif line.startswith("message~="):
                    rules.message_contains.append(line.split("=", 1)[1].strip())
                else:
                    # Backward-compatibility: treat bare lines as fingerprints.
                    rules.fingerprints.add(line)
        return rules, None
    except Exception as exc:
        return SuppressionRules(), f"Could not read {suppressions_path.name} ({exc}); suppressions disabled"


def load_validator_hooks(project_root: Path) -> tuple[ValidatorHooks, str | None]:
    """
    Load optional validator hooks from .security_validators.py in project root.

    Optional functions:
      - validate_finding(finding: Finding) -> bool | None
      - validate_secret_candidate(name: str, value: str, file: str, line: int) -> bool | None

    Security note:
      Loading validators executes project-local Python code.
    """
    hooks_path = project_root / ".security_validators.py"
    if not hooks_path.exists():
        return ValidatorHooks(), None

    try:
        spec = importlib.util.spec_from_file_location("security_validators", hooks_path)
        if spec is None or spec.loader is None:
            return ValidatorHooks(), f"Could not load {hooks_path.name}; validators disabled"
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        validate_finding = getattr(module, "validate_finding", None)
        validate_secret_candidate = getattr(module, "validate_secret_candidate", None)
        return ValidatorHooks(
            validate_finding=validate_finding if callable(validate_finding) else None,
            validate_secret_candidate=validate_secret_candidate if callable(validate_secret_candidate) else None,
        ), None
    except Exception as exc:
        return ValidatorHooks(), f"Could not import {hooks_path.name} ({exc}); validators disabled"


@dataclass
class ASTIssue:
    """Issue generated from Python AST/taint analysis."""
    rule_id: str
    line: int
    severity: Severity
    category: str
    message: str
    remediation: str
    snippet: str


class PythonTaintAnalyzer(ast.NodeVisitor):
    """Lightweight taint-style analysis for high-risk Python sinks."""

    def __init__(self, lines: list[str]):
        self.lines = lines
        self.tainted_vars: set[str] = set()
        self.issues: list[ASTIssue] = []

    def _line_snippet(self, line: int) -> str:
        if 0 < line <= len(self.lines):
            return self.lines[line - 1]
        return ""

    def _add_issue(
        self,
        rule_id: str,
        node: ast.AST,
        severity: Severity,
        category: str,
        message: str,
        remediation: str,
    ) -> None:
        line = getattr(node, "lineno", 0)
        self.issues.append(
            ASTIssue(
                rule_id=rule_id,
                line=line,
                severity=severity,
                category=category,
                message=message,
                remediation=remediation,
                snippet=self._line_snippet(line),
            )
        )

    def _call_name(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            parent = self._call_name(node.value)
            return f"{parent}.{node.attr}" if parent else node.attr
        return ""

    def _is_request_expr(self, expr: ast.AST) -> bool:
        if isinstance(expr, ast.Name):
            return expr.id in {"request", "req"}
        if isinstance(expr, ast.Attribute):
            return self._is_request_expr(expr.value)
        if isinstance(expr, ast.Subscript):
            return self._is_request_expr(expr.value)
        return False

    def _is_user_input_source(self, expr: ast.AST) -> bool:
        if isinstance(expr, ast.Call):
            call_name = self._call_name(expr.func)
            if call_name in {"input", "sys.argv"}:
                return True
            if call_name.endswith(".get") and expr.args and self._is_request_expr(expr.func):
                return True
            if self._is_request_expr(expr.func):
                return True
            return any(self._is_user_input_source(arg) for arg in expr.args)
        if self._is_request_expr(expr):
            return True
        if isinstance(expr, ast.Subscript):
            return self._is_user_input_source(expr.value)
        return False

    def _is_tainted(self, expr: ast.AST) -> bool:
        if self._is_user_input_source(expr):
            return True
        if isinstance(expr, ast.Name):
            return expr.id in self.tainted_vars
        if isinstance(expr, ast.JoinedStr):
            return any(self._is_tainted(v.value) for v in expr.values if isinstance(v, ast.FormattedValue))
        if isinstance(expr, ast.BinOp):
            return self._is_tainted(expr.left) or self._is_tainted(expr.right)
        if isinstance(expr, ast.Call):
            call_name = self._call_name(expr.func)
            if call_name.endswith(".format"):
                return any(self._is_tainted(arg) for arg in expr.args)
            return any(self._is_tainted(arg) for arg in expr.args)
        if isinstance(expr, ast.Attribute):
            return self._is_tainted(expr.value)
        if isinstance(expr, ast.Subscript):
            return self._is_tainted(expr.value)
        if isinstance(expr, (ast.Tuple, ast.List, ast.Set)):
            return any(self._is_tainted(item) for item in expr.elts)
        if isinstance(expr, ast.Dict):
            return any(self._is_tainted(v) for v in expr.values if v is not None)
        return False

    def _is_static_string(self, expr: ast.AST) -> bool:
        return isinstance(expr, ast.Constant) and isinstance(expr.value, str)

    def _is_file_open_call(self, call_name: str, node: ast.Call) -> bool:
        if call_name == "open":
            return True
        if call_name.endswith(".open"):
            base = call_name[:-5]
            if base.endswith("Path"):
                return True
            if (
                isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Call)
                and self._call_name(node.func.value.func) == "Path"
            ):
                return True
        return False

    def visit_Assign(self, node: ast.Assign) -> None:
        tainted = self._is_tainted(node.value)
        for target in node.targets:
            if isinstance(target, ast.Name):
                if tainted:
                    self.tainted_vars.add(target.id)
                elif target.id in self.tainted_vars:
                    self.tainted_vars.remove(target.id)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None and isinstance(node.target, ast.Name):
            tainted = self._is_tainted(node.value)
            if tainted:
                self.tainted_vars.add(node.target.id)
            elif node.target.id in self.tainted_vars:
                self.tainted_vars.remove(node.target.id)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        call_name = self._call_name(node.func)

        if (call_name.endswith(".execute") or call_name.endswith(".query")) and node.args:
            query_arg = node.args[0]
            tainted_query = self._is_tainted(query_arg) or isinstance(query_arg, (ast.JoinedStr, ast.BinOp))
            has_params = len(node.args) > 1 or any(
                kw.arg in {"params", "parameters"} for kw in node.keywords if kw.arg
            )
            if tainted_query and not has_params:
                self._add_issue(
                    "ast_sql_injection",
                    node,
                    Severity.CRITICAL,
                    "Injection",
                    "Potential SQL injection: dynamic/tainted query passed to execute() without parameters",
                    "Use parameterized queries and keep SQL string static where possible.",
                )

        if call_name == "os.system" and node.args:
            cmd = node.args[0]
            if self._is_tainted(cmd) or not self._is_static_string(cmd):
                self._add_issue(
                    "ast_command_injection",
                    node,
                    Severity.CRITICAL,
                    "Injection",
                    "Command injection risk: os.system called with dynamic or tainted input",
                    "Use subprocess.run([...], shell=False) and strict argument validation.",
                )

        if call_name in {
            "subprocess.run",
            "subprocess.call",
            "subprocess.Popen",
            "subprocess.check_output",
            "subprocess.check_call",
        }:
            shell_true = any(
                kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True
                for kw in node.keywords
            )
            if shell_true:
                self._add_issue(
                    "ast_shell_true",
                    node,
                    Severity.HIGH,
                    "Injection",
                    "subprocess called with shell=True",
                    "Set shell=False and pass command/args as a list.",
                )
            if node.args and self._is_tainted(node.args[0]):
                self._add_issue(
                    "ast_subprocess_tainted_input",
                    node,
                    Severity.HIGH,
                    "Injection",
                    "subprocess command includes tainted input",
                    "Validate/sanitize user input and avoid constructing commands dynamically.",
                )

        if call_name in {"eval", "exec"} and node.args:
            value = node.args[0]
            if self._is_tainted(value) or not self._is_static_string(value):
                self._add_issue(
                    "ast_eval_exec_tainted",
                    node,
                    Severity.CRITICAL,
                    "Injection",
                    f"{call_name}() with tainted/dynamic input may allow arbitrary code execution",
                    "Avoid eval/exec with runtime input; use safe parsers and explicit logic.",
                )

        if self._is_file_open_call(call_name, node) and node.args:
            if self._is_tainted(node.args[0]):
                self._add_issue(
                    "ast_path_traversal",
                    node,
                    Severity.HIGH,
                    "Path Traversal",
                    "File operation path appears tainted by user input",
                    "Normalize and validate path against an allowlisted base directory.",
                )

        self.generic_visit(node)


def discover_files(
    project_root: Path,
    ignore_spec: pathspec.PathSpec | None = None,
    fallback_patterns: list[str] | None = None
) -> Generator[Path, None, None]:
    """Discover files in the project, honoring ignore rules."""
    fallback_patterns = fallback_patterns or []
    
    for root, dirs, files in os.walk(project_root):
        # Filter directories in-place to prevent walking into them
        dirs[:] = [d for d in dirs if not should_skip_dir(d)]
        
        root_path = Path(root)
        
        for filename in files:
            file_path = root_path / filename
            relative_path = file_path.relative_to(project_root)
            relative_str = str(relative_path)
            
            # Skip if matched by ignore spec or fallback patterns
            if ignore_spec and ignore_spec.match_file(relative_str):
                continue
            if not ignore_spec and fallback_patterns:
                if any(fnmatch.fnmatch(relative_str, pattern) for pattern in fallback_patterns):
                    continue
            
            yield file_path


# ==============================================================================
# Scanner Engine
# ==============================================================================

class SecurityScanner:
    """Main security scanner class."""

    def __init__(
        self,
        project_root: Path,
        min_severity: Severity = Severity.LOW,
        include_patterns: list[str] | None = None,
        suppressions_file: str = DEFAULT_SUPPRESSIONS_FILE,
        enable_validators: bool = False,
    ):
        self.project_root = project_root.resolve()
        self.min_severity = min_severity
        self.include_patterns = include_patterns or []
        self.suppressions_file = suppressions_file
        self.findings: list[Finding] = []
        self._finding_keys: set[tuple[str, str, int, str]] = set()
        self.files_scanned = 0
        self.suppressed_count = 0
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self._netlify_indicator_found = False
        self._netlify_headers_seen = False
        self.suppressions, suppression_warning = load_suppressions(self.project_root, suppressions_file)
        if suppression_warning:
            self.warnings.append(suppression_warning)
        if suppressions_file == DEFAULT_SUPPRESSIONS_FILE and not (self.project_root / suppressions_file).exists():
            self.warnings.append(f"No {DEFAULT_SUPPRESSIONS_FILE} found; baseline suppressions are disabled")

        self.validators = ValidatorHooks()
        if enable_validators:
            self.warnings.append(
                "Validator hooks are enabled and execute project-local Python code; only enable for trusted repositories."
            )
            self.validators, validator_warning = load_validator_hooks(self.project_root)
            if validator_warning:
                self.warnings.append(validator_warning)
        elif (self.project_root / ".security_validators.py").exists():
            self.warnings.append(
                "Found .security_validators.py but validators are disabled by default. "
                "Use --enable-validators only for trusted repositories."
            )

    def _add_finding(self, finding: Finding) -> None:
        """Apply dedupe/suppressions and append finding."""
        if finding.severity < self.min_severity:
            return

        # Keep AST-based sink findings over overlapping regex findings at the same location.
        ast_to_regex_overlap = {
            "ast_command_injection": {"command_injection_system"},
            "ast_shell_true": {"command_injection_shell_true"},
            "ast_eval_exec_tainted": {"command_injection_eval", "command_injection_exec"},
            "ast_sql_injection": {"sql_injection_fstring", "sql_injection_format", "sql_injection_concat"},
            "ast_path_traversal": {"path_traversal"},
        }
        regex_to_ast_overlap = {
            regex_rule: ast_rule
            for ast_rule, regex_rules in ast_to_regex_overlap.items()
            for regex_rule in regex_rules
        }

        overlapping_regex_rules = ast_to_regex_overlap.get(finding.rule_id)
        if overlapping_regex_rules:
            retained_findings: list[Finding] = []
            for existing in self.findings:
                if (
                    existing.file == finding.file
                    and existing.line == finding.line
                    and existing.rule_id in overlapping_regex_rules
                ):
                    self._finding_keys.discard(
                        (existing.rule_id, existing.file, existing.line, existing.message)
                    )
                    continue
                retained_findings.append(existing)
            self.findings = retained_findings

        overlapping_ast_rule = regex_to_ast_overlap.get(finding.rule_id)
        if overlapping_ast_rule:
            for existing in self.findings:
                if (
                    existing.file == finding.file
                    and existing.line == finding.line
                    and existing.rule_id == overlapping_ast_rule
                ):
                    return

        finding_key = (finding.rule_id, finding.file, finding.line, finding.message)
        if finding_key in self._finding_keys:
            return

        if self.validators.validate_finding:
            try:
                decision = self.validators.validate_finding(finding)
                if decision is False:
                    self.suppressed_count += 1
                    return
            except Exception as exc:
                self.warnings.append(f"validate_finding hook failed: {exc}")

        if self.suppressions.matches(finding):
            self.suppressed_count += 1
            return

        self._finding_keys.add(finding_key)
        self.findings.append(finding)

    def scan(self) -> list[Finding]:
        """Scan the project and return findings."""
        ignore_spec, ignore_warning = load_gitignore(self.project_root)
        fallback_patterns: list[str] = []
        if ignore_spec is None:
            fallback_patterns = FALLBACK_IGNORE_PATTERNS
        if ignore_warning:
            self.warnings.append(ignore_warning)
        
        # Single walk for both filename-based and content-based checks
        for file_path in discover_files(self.project_root, ignore_spec, fallback_patterns):
            if file_path.name in {"netlify.toml", "_headers", "_redirects"}:
                self._netlify_indicator_found = True
            relative_path = str(file_path.relative_to(self.project_root))
            self._check_sensitive_filename(file_path, relative_path)
            if not self._is_scannable_file(file_path, relative_path):
                continue
            self._scan_file(file_path, relative_path)

        if self._netlify_indicator_found and not self._netlify_headers_seen:
            self._add_finding(Finding(
                rule_id="netlify_missing_headers_file",
                file="_headers",
                line=0,
                severity=Severity.HIGH,
                category="Netlify Configuration",
                message="Netlify project appears to be missing a _headers file",
                snippet="File not found: _headers",
                remediation="Add a _headers file with CSP, X-Frame-Options, X-Content-Type-Options, and Referrer-Policy.",
            ))
        
        # Sort by severity (critical first)
        self.findings.sort(key=lambda f: (-f.severity, f.file, f.line))
        return self.findings

    def _check_sensitive_filename(self, file_path: Path, relative_path: str) -> None:
        """Check a single file name against sensitive file patterns."""
        filename = file_path.name

        for rule_id, pattern, severity, message in SENSITIVE_FILE_PATTERNS:
            if pattern.search(filename):
                self._add_finding(Finding(
                    rule_id=rule_id,
                    file=relative_path,
                    line=0,
                    severity=severity,
                    category="Sensitive File",
                    message=message,
                    snippet=f"File: {filename}",
                    remediation="Add to .gitignore and remove from repository history if already committed"
                ))
                break

    def _matches_include_patterns(self, relative_path: str, filename: str) -> bool:
        if not self.include_patterns:
            return False
        return any(
            fnmatch.fnmatch(relative_path, pattern) or fnmatch.fnmatch(filename, pattern)
            for pattern in self.include_patterns
        )

    def _is_scannable_file(self, file_path: Path, relative_path: str) -> bool:
        """Return True if the file should be scanned for content-based rules."""
        suffix = file_path.suffix.lower()
        filename = file_path.name
        return (
            suffix in SCAN_EXTENSIONS
            or filename.startswith(".env")
            or filename in SCAN_FILENAMES
            or self._matches_include_patterns(relative_path, filename)
        )

    def _validator_allows_secret(self, name: str, value: str, relative_path: str, line_num: int) -> bool:
        if not self.validators.validate_secret_candidate:
            return True
        try:
            decision = self.validators.validate_secret_candidate(name, value, relative_path, line_num)
            if decision is False:
                self.suppressed_count += 1
                return False
            return True
        except Exception as exc:
            self.warnings.append(f"validate_secret_candidate hook failed: {exc}")
            return True

    def _should_skip_rule_match(self, rule: SecurityRule, relative_path: str, snippet: str) -> bool:
        stripped = snippet.strip()
        if not stripped:
            return False
        if relative_path.endswith(".py") and stripped.startswith("#"):
            return True
        if rule.name in {"ecb_mode", "weak_hash_md5", "weak_hash_sha1"} and "re.compile" in snippet:
            return True
        return False

    def _scan_entropy_secrets(self, relative_path: str, lines: list[str]) -> None:
        """Entropy + name-hint secret detector."""
        for index, line in enumerate(lines, start=1):
            for match in ASSIGNMENT_SECRET_PATTERN.finditer(line):
                secret_name = match.group("name")
                secret_value = match.group("value")
                if not SECRET_NAME_HINTS.search(secret_name):
                    continue
                if len(secret_value) < 20:
                    continue
                entropy = shannon_entropy(secret_value)
                if entropy < MIN_SECRET_ENTROPY:
                    continue
                if not any(char.isdigit() for char in secret_value):
                    continue
                if not any(char.isalpha() for char in secret_value):
                    continue
                if not self._validator_allows_secret(secret_name, secret_value, relative_path, index):
                    continue

                self._add_finding(Finding(
                    rule_id="entropy_secret_assignment",
                    file=relative_path,
                    line=index,
                    severity=Severity.HIGH,
                    category="Secrets",
                    message=f"High-entropy secret-like assignment detected for '{secret_name}'",
                    snippet=line,
                    remediation="Move secret to environment variables or a dedicated secrets manager.",
                ))

    def _scan_python_ast(self, relative_path: str, content: str, lines: list[str]) -> None:
        """AST-based checks to catch dynamic sinks that regex misses."""
        try:
            tree = ast.parse(content)
        except SyntaxError:
            return
        except Exception as exc:
            self.warnings.append(f"AST parse failed for {relative_path}: {exc}")
            return

        analyzer = PythonTaintAnalyzer(lines)
        try:
            analyzer.visit(tree)
        except Exception as exc:
            self.warnings.append(f"AST analysis failed for {relative_path}: {exc}")
            return

        for issue in analyzer.issues:
            self._add_finding(Finding(
                rule_id=issue.rule_id,
                file=relative_path,
                line=issue.line,
                severity=issue.severity,
                category=issue.category,
                message=issue.message,
                snippet=issue.snippet,
                remediation=issue.remediation,
            ))

    def _scan_netlify_headers(self, relative_path: str, lines: list[str]) -> None:
        """
        Validate Netlify _headers file for baseline security headers.

        Expected format:
          /*
            Header-Name: value
        """
        declared_headers: dict[str, int] = {}
        header_line_pattern = re.compile(r'''^\s*([A-Za-z0-9-]+)\s*:\s*(.+)$''')

        for line_num, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            if not line[:1].isspace() and ":" not in stripped:
                # Path block declaration such as "/*"
                continue

            header_match = header_line_pattern.match(stripped)
            if not header_match:
                continue

            header_name = header_match.group(1).lower()
            header_value = header_match.group(2).strip()
            declared_headers.setdefault(header_name, line_num)

            if header_name == "access-control-allow-origin" and header_value == "*":
                self._add_finding(Finding(
                    rule_id="netlify_headers_cors_wildcard",
                    file=relative_path,
                    line=line_num,
                    severity=Severity.HIGH,
                    category="Netlify Configuration",
                    message="Netlify _headers sets Access-Control-Allow-Origin: *",
                    snippet=line,
                    remediation="Restrict Access-Control-Allow-Origin to trusted domains.",
                ))

            if header_name == "content-security-policy" and "unsafe-inline" in header_value.lower():
                has_nonce_or_hash = any(token in header_value for token in ("nonce-", "sha256-", "sha384-", "sha512-"))
                if not has_nonce_or_hash:
                    self._add_finding(Finding(
                        rule_id="netlify_headers_csp_unsafe_inline",
                        file=relative_path,
                        line=line_num,
                        severity=Severity.HIGH,
                        category="Netlify Configuration",
                        message="CSP contains unsafe-inline without nonce/hash",
                        snippet=line,
                        remediation="Remove unsafe-inline or use nonce/hash-based allowances.",
                    ))

        missing = sorted(NETLIFY_REQUIRED_HEADERS - set(declared_headers.keys()))
        if missing:
            self._add_finding(Finding(
                rule_id="netlify_headers_missing_required",
                file=relative_path,
                line=1 if lines else 0,
                severity=Severity.HIGH,
                category="Netlify Configuration",
                message=f"Netlify _headers missing required headers: {', '.join(missing)}",
                snippet=lines[0] if lines else "Empty _headers file",
                remediation="Add the missing security headers in the _headers file.",
            ))

    def _scan_netlify_redirects(self, relative_path: str, lines: list[str]) -> None:
        """Scan Netlify _redirects for risky targets."""
        for line_num, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            match = NETLIFY_REDIRECT_PATTERN.match(stripped)
            if not match:
                continue

            target = match.group(2)
            if target.startswith("http://"):
                self._add_finding(Finding(
                    rule_id="netlify_redirect_insecure_http_target",
                    file=relative_path,
                    line=line_num,
                    severity=Severity.HIGH,
                    category="Netlify Configuration",
                    message="Netlify redirect/proxy target uses insecure HTTP",
                    snippet=line,
                    remediation="Use HTTPS for redirect/proxy targets.",
                ))

            if INTERNAL_OR_STAGING_URL_PATTERN.search(target):
                self._add_finding(Finding(
                    rule_id="netlify_redirect_internal_target",
                    file=relative_path,
                    line=line_num,
                    severity=Severity.MEDIUM,
                    category="Netlify Configuration",
                    message="Netlify redirect/proxy target appears to be internal/staging",
                    snippet=line,
                    remediation="Avoid exposing internal/staging targets in public redirect rules.",
                ))

    def _scan_file(self, file_path: Path, relative_path: str) -> None:
        """Scan a single file for security issues."""
        if not self._is_scannable_file(file_path, relative_path):
            return

        try:
            stat_result = file_path.stat()
        except OSError as e:
            self.errors.append(f"Could not stat {relative_path}: {e}")
            return
        
        if stat_result.st_size > MAX_FILE_SIZE_BYTES:
            self.errors.append(
                f"Skipped large file {relative_path} ({stat_result.st_size} bytes > {MAX_FILE_SIZE_BYTES})"
            )
            return
        
        try:
            with open(file_path, "rb") as f:
                sample = f.read(BINARY_SAMPLE_SIZE)
        except Exception as e:
            self.errors.append(f"Could not read {relative_path}: {e}")
            return
        
        if b"\0" in sample:
            self.errors.append(f"Skipped binary file {relative_path}")
            return
        
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                lines = content.splitlines()
        except Exception as e:
            self.errors.append(f"Could not read {relative_path}: {e}")
            return
        
        self.files_scanned += 1
        
        for rule in SECURITY_RULES:
            # Check file pattern filter
            if rule.file_patterns:
                matched = any(
                    fnmatch.fnmatch(relative_path, pattern) or fnmatch.fnmatch(file_path.name, pattern)
                    for pattern in rule.file_patterns
                )
                if not matched:
                    continue
            
            # Search for pattern
            for match in rule.pattern.finditer(content):
                # Find line number
                line_num = content[:match.start()].count("\n") + 1
                
                # Get snippet (the matching line)
                if 0 < line_num <= len(lines):
                    snippet = lines[line_num - 1]
                else:
                    snippet = match.group(0)[:100]

                if self._should_skip_rule_match(rule, relative_path, snippet):
                    continue

                self._add_finding(Finding(
                    rule_id=rule.name,
                    file=relative_path,
                    line=line_num,
                    severity=rule.severity,
                    category=rule.category,
                    message=rule.message,
                    snippet=snippet,
                    remediation=rule.remediation
                ))

        if file_path.name == "_headers":
            self._netlify_headers_seen = True
            self._scan_netlify_headers(relative_path, lines)
        elif file_path.name == "_redirects":
            self._scan_netlify_redirects(relative_path, lines)

        self._scan_entropy_secrets(relative_path, lines)
        if file_path.suffix.lower() == ".py":
            self._scan_python_ast(relative_path, content, lines)


# ==============================================================================
# Reporting
# ==============================================================================

def format_text_report(scanner: SecurityScanner) -> str:
    """Format findings as a human-readable text report."""
    lines = []
    
    # Header
    lines.append("=" * 70)
    lines.append("SECURITY SCAN REPORT")
    lines.append("=" * 70)
    lines.append(f"Project: {scanner.project_root}")
    lines.append(f"Files scanned: {scanner.files_scanned}")
    lines.append(f"Issues found: {len(scanner.findings)}")
    lines.append(f"Suppressed findings: {scanner.suppressed_count}")
    lines.append("")
    
    if not scanner.findings:
        lines.append("✅ No security issues detected!")
        lines.append("")
        lines.append("Note: This is a static pattern-based scan. It may miss")
        lines.append("complex vulnerabilities or have false negatives.")
        if scanner.warnings:
            lines.append("")
            lines.append("WARNINGS:")
            lines.append("-" * 40)
            for warning in scanner.warnings:
                lines.append(f"  ⚠️  {warning}")
        if scanner.errors:
            lines.append("")
            lines.append("SCAN ERRORS:")
            lines.append("-" * 40)
            for error in scanner.errors:
                lines.append(f"  ⚠️  {error}")
        return "\n".join(lines)
    
    # Summary by severity
    severity_counts = {s: 0 for s in Severity}
    for finding in scanner.findings:
        severity_counts[finding.severity] += 1
    
    lines.append("SUMMARY BY SEVERITY:")
    lines.append("-" * 40)
    for severity in reversed(Severity):
        count = severity_counts[severity]
        if count > 0:
            emoji = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🔵"}
            lines.append(f"  {emoji.get(severity.name, '')} {severity.name}: {count}")
    lines.append("")
    
    # Detailed findings
    lines.append("DETAILED FINDINGS:")
    lines.append("-" * 40)
    
    current_file = None
    for finding in scanner.findings:
        if finding.file != current_file:
            current_file = finding.file
            lines.append("")
            lines.append(f"📄 {finding.file}")
        
        lines.append(f"   Line {finding.line}: [{finding.severity.name}] {finding.message}")
        lines.append(f"   Rule: {finding.rule_id} (fingerprint: {finding.fingerprint})")
        lines.append(f"   Category: {finding.category}")
        lines.append(f"   Code: {finding.snippet.strip()[:80]}")
        lines.append(f"   Fix: {finding.remediation}")
        lines.append("")
    
    # Warnings
    if scanner.warnings:
        lines.append("")
        lines.append("WARNINGS:")
        lines.append("-" * 40)
        for warning in scanner.warnings:
            lines.append(f"  ⚠️  {warning}")
    
    # Errors
    if scanner.errors:
        lines.append("")
        lines.append("SCAN ERRORS:")
        lines.append("-" * 40)
        for error in scanner.errors:
            lines.append(f"  ⚠️  {error}")
    
    # Footer
    lines.append("")
    lines.append("=" * 70)
    lines.append("Scan complete. Review findings and apply remediations as needed.")
    lines.append("This is a pattern-based scan - manual review is still recommended.")
    lines.append("=" * 70)
    
    return "\n".join(lines)


def format_json_report(scanner: SecurityScanner) -> str:
    """Format findings as JSON for CI/CD integration."""
    report = {
        "project": str(scanner.project_root),
        "files_scanned": scanner.files_scanned,
        "total_findings": len(scanner.findings),
        "suppressed_findings": scanner.suppressed_count,
        "summary": {
            severity.name: sum(1 for f in scanner.findings if f.severity == severity)
            for severity in Severity
        },
        "findings": [f.to_dict() for f in scanner.findings],
        "warnings": scanner.warnings,
        "errors": scanner.errors
    }
    return json.dumps(report, indent=2)


def format_sarif_report(scanner: SecurityScanner) -> str:
    """Format findings as SARIF 2.1.0 for code scanning integrations."""
    severity_to_level = {
        Severity.CRITICAL: "error",
        Severity.HIGH: "error",
        Severity.MEDIUM: "warning",
        Severity.LOW: "note",
    }

    sarif_rules: dict[str, dict] = {}
    sarif_results: list[dict] = []

    for finding in scanner.findings:
        if finding.rule_id not in sarif_rules:
            sarif_rules[finding.rule_id] = {
                "id": finding.rule_id,
                "name": finding.rule_id,
                "shortDescription": {"text": finding.message},
                "fullDescription": {"text": f"{finding.category} issue"},
                "help": {"text": finding.remediation},
                "properties": {
                    "category": finding.category,
                    "severity": finding.severity.name,
                },
            }

        location: dict[str, dict] = {
            "physicalLocation": {
                "artifactLocation": {"uri": finding.file}
            }
        }
        if finding.line > 0:
            location["physicalLocation"]["region"] = {"startLine": finding.line}

        sarif_results.append({
            "ruleId": finding.rule_id,
            "level": severity_to_level[finding.severity],
            "message": {"text": finding.message},
            "locations": [location],
            "partialFingerprints": {"primaryLocationLineHash": finding.fingerprint},
            "properties": {
                "severity": finding.severity.name,
                "category": finding.category,
                "fingerprint": finding.fingerprint,
                "snippet": finding.snippet.strip()[:300],
                "remediation": finding.remediation,
            },
        })

    sarif_report = {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "Security Code Review Scanner",
                    "version": "2.0.0",
                    "rules": list(sarif_rules.values()),
                }
            },
            "results": sarif_results,
            "invocations": [{
                "executionSuccessful": len(scanner.errors) == 0,
            }],
            "properties": {
                "project": str(scanner.project_root),
                "filesScanned": scanner.files_scanned,
                "suppressedFindings": scanner.suppressed_count,
                "warnings": scanner.warnings,
                "errors": scanner.errors,
            },
        }],
    }
    return json.dumps(sarif_report, indent=2)


def write_baseline_file(scanner: SecurityScanner, output_path: Path) -> None:
    """Write finding fingerprints to a suppressions file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fingerprints = sorted({finding.fingerprint for finding in scanner.findings})
    lines = [
        "# Baseline suppressions generated by security_scanner.py",
        "# Remove entries as findings are remediated.",
        "",
    ]
    lines.extend(f"fingerprint={fingerprint}" for fingerprint in fingerprints)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ==============================================================================
# CI Gate
# ==============================================================================

def _truncate_output(text: str, max_chars: int = 1200) -> str:
    cleaned = text.strip()
    if len(cleaned) <= max_chars:
        return cleaned
    return f"{cleaned[:max_chars]}... [truncated]"


def _project_has_any_file(project_root: Path, file_names: set[str]) -> bool:
    return any((project_root / name).exists() for name in file_names)


def _project_has_extension(project_root: Path, suffix: str) -> bool:
    for root, dirs, files in os.walk(project_root):
        dirs[:] = [d for d in dirs if not should_skip_dir(d)]
        for filename in files:
            if filename.endswith(suffix):
                return True
    return False


def _run_command(command: list[str], cwd: Path, timeout_seconds: int) -> tuple[int, str, str, float, bool]:
    started = time.time()
    try:
        process = subprocess.run(
            command,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        duration = time.time() - started
        return process.returncode, process.stdout, process.stderr, duration, False
    except subprocess.TimeoutExpired as exc:
        duration = time.time() - started
        stdout = exc.stdout if isinstance(exc.stdout, str) else (exc.stdout or b"").decode("utf-8", errors="ignore")
        stderr = exc.stderr if isinstance(exc.stderr, str) else (exc.stderr or b"").decode("utf-8", errors="ignore")
        return 124, stdout, stderr, duration, True


def _missing_tool_result(tool: str, check_name: str, require_tools: bool) -> CICheckResult:
    status = "fail" if require_tools else "warn"
    message = f"Required tool '{tool}' is not installed"
    if not require_tools:
        message = f"Optional tool '{tool}' not installed (install to improve coverage)"
    return CICheckResult(
        name=check_name,
        status=status,
        message=message,
        command=tool,
        details={"missing_tool": tool},
    )


def _scanner_ci_check(scanner: SecurityScanner) -> CICheckResult:
    high_or_critical = sum(1 for finding in scanner.findings if finding.severity >= Severity.HIGH)
    status = "fail" if high_or_critical > 0 else "pass"
    message = (
        f"Built-in scanner found {high_or_critical} HIGH/CRITICAL issues"
        if high_or_critical > 0
        else "Built-in scanner found no HIGH/CRITICAL issues"
    )
    details = {
        "files_scanned": scanner.files_scanned,
        "total_findings": len(scanner.findings),
        "high_or_critical_findings": high_or_critical,
        "suppressed_findings": scanner.suppressed_count,
    }
    if scanner.findings:
        details["top_findings"] = [
            {
                "rule_id": finding.rule_id,
                "severity": finding.severity.name,
                "file": finding.file,
                "line": finding.line,
                "message": finding.message,
            }
            for finding in scanner.findings[:10]
        ]
    if scanner.warnings:
        details["scanner_warnings"] = scanner.warnings[:10]
    if scanner.errors:
        details["scanner_errors"] = scanner.errors[:10]
    return CICheckResult(
        name="Static Pattern + AST Scan",
        status=status,
        message=message,
        command="security_scanner.py",
        details=details,
    )


def _run_npm_audit(project_root: Path, timeout_seconds: int, require_tools: bool) -> CICheckResult:
    if not (project_root / "package.json").exists():
        return CICheckResult(
            name="npm audit",
            status="skip",
            message="Skipped: package.json not found",
            command="npm audit --audit-level=high --json",
        )
    if shutil.which("npm") is None:
        return _missing_tool_result("npm", "npm audit", require_tools)

    command = ["npm", "audit", "--audit-level=high", "--json"]
    returncode, stdout, stderr, duration, timed_out = _run_command(command, project_root, timeout_seconds)
    if timed_out:
        return CICheckResult(
            name="npm audit",
            status="fail",
            message=f"Timed out after {timeout_seconds}s",
            command=" ".join(command),
            details={"duration_seconds": round(duration, 3)},
            stdout_excerpt=_truncate_output(stdout),
            stderr_excerpt=_truncate_output(stderr),
        )

    vulnerabilities = None
    try:
        parsed = json.loads(stdout) if stdout.strip() else {}
        vulnerabilities = (
            parsed.get("metadata", {})
            .get("vulnerabilities", {})
        )
    except json.JSONDecodeError:
        vulnerabilities = None

    high_count = 0
    critical_count = 0
    if isinstance(vulnerabilities, dict):
        high_count = int(vulnerabilities.get("high", 0) or 0)
        critical_count = int(vulnerabilities.get("critical", 0) or 0)

    status = "pass" if returncode == 0 and (high_count + critical_count == 0) else "fail"
    message = "No HIGH/CRITICAL npm advisories detected"
    if status == "fail":
        if high_count + critical_count > 0:
            message = f"Detected {high_count} HIGH and {critical_count} CRITICAL npm advisories"
        else:
            message = f"npm audit failed (exit={returncode})"

    return CICheckResult(
        name="npm audit",
        status=status,
        message=message,
        command=" ".join(command),
        details={
            "duration_seconds": round(duration, 3),
            "return_code": returncode,
            "high": high_count,
            "critical": critical_count,
        },
        stdout_excerpt=_truncate_output(stdout),
        stderr_excerpt=_truncate_output(stderr),
    )


def _run_pip_audit(project_root: Path, timeout_seconds: int, require_tools: bool) -> CICheckResult:
    manifest_files = {
        "requirements.txt", "requirements-dev.txt", "pyproject.toml",
        "poetry.lock", "Pipfile", "Pipfile.lock",
    }
    if not _project_has_any_file(project_root, manifest_files):
        return CICheckResult(
            name="pip-audit",
            status="skip",
            message="Skipped: no Python dependency manifest found",
            command="pip-audit -f json",
        )
    if shutil.which("pip-audit") is None:
        return _missing_tool_result("pip-audit", "pip-audit", require_tools)

    command = ["pip-audit", "-f", "json"]
    returncode, stdout, stderr, duration, timed_out = _run_command(command, project_root, timeout_seconds)
    if timed_out:
        return CICheckResult(
            name="pip-audit",
            status="fail",
            message=f"Timed out after {timeout_seconds}s",
            command=" ".join(command),
            details={"duration_seconds": round(duration, 3)},
            stdout_excerpt=_truncate_output(stdout),
            stderr_excerpt=_truncate_output(stderr),
        )

    vulnerabilities_count = None
    parse_error = None
    try:
        parsed = json.loads(stdout) if stdout.strip() else []
        if isinstance(parsed, list):
            vulnerabilities_count = sum(len(item.get("vulns", [])) for item in parsed if isinstance(item, dict))
    except json.JSONDecodeError as exc:
        parse_error = str(exc)

    if vulnerabilities_count is not None:
        status = "fail" if vulnerabilities_count > 0 else "pass"
        message = (
            f"Detected {vulnerabilities_count} Python dependency vulnerabilities"
            if vulnerabilities_count > 0
            else "No Python dependency vulnerabilities detected"
        )
    else:
        status = "fail" if returncode != 0 else "warn"
        message = f"pip-audit produced non-JSON output (exit={returncode})"

    details = {
        "duration_seconds": round(duration, 3),
        "return_code": returncode,
    }
    if vulnerabilities_count is not None:
        details["vulnerabilities"] = vulnerabilities_count
    if parse_error:
        details["parse_error"] = parse_error

    return CICheckResult(
        name="pip-audit",
        status=status,
        message=message,
        command=" ".join(command),
        details=details,
        stdout_excerpt=_truncate_output(stdout),
        stderr_excerpt=_truncate_output(stderr),
    )


def _run_gitleaks(project_root: Path, timeout_seconds: int, require_tools: bool) -> CICheckResult:
    if shutil.which("gitleaks") is None:
        return _missing_tool_result("gitleaks", "gitleaks", require_tools)

    with tempfile.TemporaryDirectory(prefix="security-scan-gitleaks-") as tmpdir:
        report_path = Path(tmpdir) / "gitleaks.json"
        command = [
            "gitleaks",
            "detect",
            "--no-git",
            "--source",
            str(project_root),
            "--report-format",
            "json",
            "--report-path",
            str(report_path),
        ]
        returncode, stdout, stderr, duration, timed_out = _run_command(command, project_root, timeout_seconds)
        if timed_out:
            return CICheckResult(
                name="gitleaks",
                status="fail",
                message=f"Timed out after {timeout_seconds}s",
                command=" ".join(command),
                details={"duration_seconds": round(duration, 3)},
                stdout_excerpt=_truncate_output(stdout),
                stderr_excerpt=_truncate_output(stderr),
            )

        findings_count = None
        parse_error = None
        if report_path.exists():
            try:
                parsed = json.loads(report_path.read_text(encoding="utf-8"))
                if isinstance(parsed, list):
                    findings_count = len(parsed)
            except Exception as exc:
                parse_error = str(exc)

        if findings_count is not None:
            status = "fail" if findings_count > 0 else "pass"
            message = (
                f"Detected {findings_count} leaked secrets candidates"
                if findings_count > 0
                else "No leaked secrets candidates detected"
            )
        else:
            status = "fail" if returncode != 0 else "warn"
            message = f"gitleaks did not produce a parseable JSON report (exit={returncode})"

        details = {
            "duration_seconds": round(duration, 3),
            "return_code": returncode,
        }
        if findings_count is not None:
            details["findings"] = findings_count
        if parse_error:
            details["parse_error"] = parse_error

        return CICheckResult(
            name="gitleaks",
            status=status,
            message=message,
            command=" ".join(command),
            details=details,
            stdout_excerpt=_truncate_output(stdout),
            stderr_excerpt=_truncate_output(stderr),
        )


def _run_bandit(project_root: Path, timeout_seconds: int, require_tools: bool) -> CICheckResult:
    if not _project_has_extension(project_root, ".py"):
        return CICheckResult(
            name="bandit",
            status="skip",
            message="Skipped: no Python source files found",
            command=f"bandit -r {project_root} -f json -q",
        )
    if shutil.which("bandit") is None:
        return _missing_tool_result("bandit", "bandit", require_tools)

    command = ["bandit", "-r", str(project_root), "-f", "json", "-q"]
    returncode, stdout, stderr, duration, timed_out = _run_command(command, project_root, timeout_seconds)
    if timed_out:
        return CICheckResult(
            name="bandit",
            status="fail",
            message=f"Timed out after {timeout_seconds}s",
            command=" ".join(command),
            details={"duration_seconds": round(duration, 3)},
            stdout_excerpt=_truncate_output(stdout),
            stderr_excerpt=_truncate_output(stderr),
        )

    issues_count = None
    parse_error = None
    try:
        parsed = json.loads(stdout) if stdout.strip() else {}
        issues_count = len(parsed.get("results", [])) if isinstance(parsed, dict) else None
    except json.JSONDecodeError as exc:
        parse_error = str(exc)

    if issues_count is not None:
        status = "fail" if issues_count > 0 else "pass"
        message = f"Detected {issues_count} Bandit findings" if issues_count > 0 else "No Bandit findings detected"
    else:
        status = "fail" if returncode != 0 else "warn"
        message = f"bandit produced non-JSON output (exit={returncode})"

    details = {
        "duration_seconds": round(duration, 3),
        "return_code": returncode,
    }
    if issues_count is not None:
        details["issues"] = issues_count
    if parse_error:
        details["parse_error"] = parse_error

    return CICheckResult(
        name="bandit",
        status=status,
        message=message,
        command=" ".join(command),
        details=details,
        stdout_excerpt=_truncate_output(stdout),
        stderr_excerpt=_truncate_output(stderr),
    )


def _run_semgrep(project_root: Path, timeout_seconds: int, require_tools: bool) -> CICheckResult:
    if shutil.which("semgrep") is None:
        return _missing_tool_result("semgrep", "semgrep", require_tools)

    command = ["semgrep", "--config", "p/owasp-top-ten", "--error", "--json", str(project_root)]
    returncode, stdout, stderr, duration, timed_out = _run_command(command, project_root, timeout_seconds)
    if timed_out:
        return CICheckResult(
            name="semgrep",
            status="fail",
            message=f"Timed out after {timeout_seconds}s",
            command=" ".join(command),
            details={"duration_seconds": round(duration, 3)},
            stdout_excerpt=_truncate_output(stdout),
            stderr_excerpt=_truncate_output(stderr),
        )

    findings_count = None
    parse_error = None
    try:
        parsed = json.loads(stdout) if stdout.strip() else {}
        findings_count = len(parsed.get("results", [])) if isinstance(parsed, dict) else None
    except json.JSONDecodeError as exc:
        parse_error = str(exc)

    if findings_count is not None:
        status = "fail" if findings_count > 0 else "pass"
        message = f"Detected {findings_count} Semgrep findings" if findings_count > 0 else "No Semgrep findings detected"
    else:
        status = "fail" if returncode != 0 else "warn"
        message = f"semgrep produced non-JSON output (exit={returncode})"

    details = {
        "duration_seconds": round(duration, 3),
        "return_code": returncode,
    }
    if findings_count is not None:
        details["findings"] = findings_count
    if parse_error:
        details["parse_error"] = parse_error

    return CICheckResult(
        name="semgrep",
        status=status,
        message=message,
        command=" ".join(command),
        details=details,
        stdout_excerpt=_truncate_output(stdout),
        stderr_excerpt=_truncate_output(stderr),
    )


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Disable automatic redirect following for preview URL checks."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        return None


def _run_header_check(preview_url: str, timeout_seconds: int) -> CICheckResult:
    command = f"HTTP GET {preview_url}"
    try:
        opener = urllib.request.build_opener(_NoRedirectHandler())
        request = urllib.request.Request(preview_url, method="GET", headers={"User-Agent": "security-scanner-ci/1.0"})
        with opener.open(request, timeout=min(timeout_seconds, 30)) as response:
            headers = {key.lower(): value for key, value in response.headers.items()}
            missing = sorted(REQUIRED_SECURITY_HEADERS - set(headers.keys()))

            status = "pass" if not missing else "fail"
            message = (
                "Security headers present"
                if not missing
                else f"Missing required security headers: {', '.join(missing)}"
            )
            details: dict[str, list[str] | str] = {"url": preview_url, "missing_headers": missing}
            if preview_url.lower().startswith("https://") and "strict-transport-security" not in headers:
                details["advisory"] = "Consider adding Strict-Transport-Security header for HTTPS deployments"
                if status == "pass":
                    status = "warn"
                    message = "Required headers present; HSTS header advisory"

            return CICheckResult(
                name="Preview Security Headers",
                status=status,
                message=message,
                command=command,
                details=details,
            )
    except urllib.error.HTTPError as exc:
        if 300 <= exc.code < 400:
            location = exc.headers.get("Location", "")
            return CICheckResult(
                name="Preview Security Headers",
                status="fail",
                message=f"Redirect blocked for preview URL (HTTP {exc.code})",
                command=command,
                details={
                    "url": preview_url,
                    "redirect_location": location,
                    "note": "Header checks intentionally do not follow redirects to avoid scanning unintended targets.",
                },
            )
        return CICheckResult(
            name="Preview Security Headers",
            status="fail",
            message=f"HTTP error checking preview URL: {exc.code}",
            command=command,
            details={"url": preview_url},
        )
    except urllib.error.URLError as exc:
        return CICheckResult(
            name="Preview Security Headers",
            status="fail",
            message=f"Could not reach preview URL: {exc}",
            command=command,
            details={"url": preview_url},
        )
    except Exception as exc:
        return CICheckResult(
            name="Preview Security Headers",
            status="fail",
            message=f"Header check failed: {exc}",
            command=command,
            details={"url": preview_url},
        )


def run_ci_gate(
    project_root: Path,
    scanner: SecurityScanner,
    timeout_seconds: int = DEFAULT_CI_TIMEOUT_SECONDS,
    preview_url: str | None = None,
    require_tools: bool = False,
) -> CIGateReport:
    """Run a multi-tool CI security gate and return a unified report."""
    started = time.time()
    checks: list[CICheckResult] = []

    checks.append(_scanner_ci_check(scanner))
    checks.append(_run_npm_audit(project_root, timeout_seconds, require_tools))
    checks.append(_run_pip_audit(project_root, timeout_seconds, require_tools))
    checks.append(_run_gitleaks(project_root, timeout_seconds, require_tools))
    checks.append(_run_bandit(project_root, timeout_seconds, require_tools))
    checks.append(_run_semgrep(project_root, timeout_seconds, require_tools))

    if preview_url:
        checks.append(_run_header_check(preview_url, timeout_seconds))
    else:
        checks.append(CICheckResult(
            name="Preview Security Headers",
            status="skip",
            message="Skipped: no preview URL provided (--preview-url)",
            command="HTTP GET <preview_url>",
        ))

    has_failures = any(check.status == "fail" for check in checks)
    has_warnings = any(check.status == "warn" for check in checks)
    if has_failures:
        overall_status = "fail"
    elif has_warnings:
        overall_status = "pass_with_warnings"
    else:
        overall_status = "pass"

    return CIGateReport(
        project=str(project_root),
        overall_status=overall_status,
        duration_seconds=time.time() - started,
        checks=checks,
    )


def format_ci_text_report(report: CIGateReport) -> str:
    lines = []
    lines.append("=" * 70)
    lines.append("SECURITY CI GATE REPORT")
    lines.append("=" * 70)
    lines.append(f"Project: {report.project}")
    lines.append(f"Overall status: {report.overall_status.upper()}")
    lines.append(f"Duration: {report.duration_seconds:.2f}s")
    lines.append("")

    icon = {
        "pass": "PASS",
        "fail": "FAIL",
        "warn": "WARN",
        "skip": "SKIP",
    }

    for check in report.checks:
        lines.append(f"[{icon.get(check.status, check.status.upper())}] {check.name}")
        lines.append(f"  {check.message}")
        if check.command:
            lines.append(f"  Command: {check.command}")
        if check.details:
            lines.append(f"  Details: {json.dumps(check.details, ensure_ascii=True)}")
        if check.stdout_excerpt:
            lines.append(f"  Stdout: {_truncate_output(check.stdout_excerpt, 500)}")
        if check.stderr_excerpt:
            lines.append(f"  Stderr: {_truncate_output(check.stderr_excerpt, 500)}")
        lines.append("")

    lines.append("=" * 70)
    lines.append("Gate complete.")
    lines.append("=" * 70)
    return "\n".join(lines)


def format_ci_json_report(report: CIGateReport) -> str:
    return json.dumps(report.to_dict(), indent=2)


# ==============================================================================
# CLI Entry Point
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Scan a project for security vulnerabilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s .                        Scan current directory
  %(prog)s /path/to/project         Scan specific project
  %(prog)s . --json                 Output as JSON
  %(prog)s . --sarif                Output SARIF for CI security tools
  %(prog)s . --ci                   Run pre-deploy CI security gate
  %(prog)s . --ci --json            CI gate output as JSON
  %(prog)s . --ci --preview-url https://example.netlify.app
  %(prog)s . --enable-validators    Enable project-local validators (trusted repos)
  %(prog)s . --min-severity high    Only show HIGH and CRITICAL
  %(prog)s . --include '*.env.*'    Add custom include glob
  %(prog)s . --update-baseline      Write fingerprints to .security-scan-ignore
        """
    )
    parser.add_argument(
        "path",
        type=Path,
        help="Path to the project directory to scan"
    )
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON"
    )
    output_group.add_argument(
        "--sarif",
        action="store_true",
        help="Output results as SARIF 2.1.0 JSON"
    )
    parser.add_argument(
        "--min-severity",
        choices=["low", "medium", "high", "critical"],
        default="low",
        help="Minimum severity level to report (default: low)"
    )
    parser.add_argument(
        "--include",
        action="append",
        default=[],
        metavar="GLOB",
        help="Additional include glob for content scanning (repeatable)"
    )
    parser.add_argument(
        "--suppressions-file",
        default=DEFAULT_SUPPRESSIONS_FILE,
        help=f"Suppression/baseline file path (default: {DEFAULT_SUPPRESSIONS_FILE})"
    )
    parser.add_argument(
        "--update-baseline",
        action="store_true",
        help="Overwrite suppression file with fingerprints from current findings"
    )
    parser.add_argument(
        "--enable-validators",
        action="store_true",
        help="Enable .security_validators.py hooks (trusted repositories only; executes project-local Python)"
    )
    parser.add_argument(
        "--no-validators",
        action="store_true",
        help=argparse.SUPPRESS
    )
    parser.add_argument(
        "--ci",
        action="store_true",
        help="Run pre-deploy CI checks (scanner + dependency + secret + SAST tools)"
    )
    parser.add_argument(
        "--ci-timeout",
        type=int,
        default=DEFAULT_CI_TIMEOUT_SECONDS,
        help=f"Timeout in seconds per CI command (default: {DEFAULT_CI_TIMEOUT_SECONDS})"
    )
    parser.add_argument(
        "--ci-require-tools",
        action="store_true",
        help="Fail CI gate if recommended external tools are missing"
    )
    parser.add_argument(
        "--preview-url",
        help="Optional preview URL for runtime security header checks (for Netlify previews)"
    )
    
    args = parser.parse_args()

    if args.enable_validators and args.no_validators:
        print("Error: cannot use both --enable-validators and --no-validators.", file=sys.stderr)
        sys.exit(2)

    if args.ci and args.sarif:
        print("Error: --sarif is not supported with --ci. Use --json for CI output.", file=sys.stderr)
        sys.exit(2)
    
    # Validate path
    project_path = args.path.resolve()
    if not project_path.exists():
        print(f"Error: Path does not exist: {project_path}", file=sys.stderr)
        sys.exit(1)
    if not project_path.is_dir():
        print(f"Error: Path is not a directory: {project_path}", file=sys.stderr)
        sys.exit(1)
    
    # Map severity string to enum
    severity_map = {
        "low": Severity.LOW,
        "medium": Severity.MEDIUM,
        "high": Severity.HIGH,
        "critical": Severity.CRITICAL
    }
    min_severity = severity_map[args.min_severity]
    
    # Run scan
    scanner = SecurityScanner(
        project_path,
        min_severity=min_severity,
        include_patterns=args.include,
        suppressions_file=args.suppressions_file,
        enable_validators=args.enable_validators and not args.no_validators,
    )
    scanner.scan()

    if args.update_baseline:
        baseline_path = Path(args.suppressions_file)
        if not baseline_path.is_absolute():
            baseline_path = project_path / baseline_path
        write_baseline_file(scanner, baseline_path)
        scanner.warnings.append(f"Baseline updated: {baseline_path}")

    if args.ci:
        ci_report = run_ci_gate(
            project_root=project_path,
            scanner=scanner,
            timeout_seconds=max(1, args.ci_timeout),
            preview_url=args.preview_url,
            require_tools=args.ci_require_tools,
        )
        if args.json:
            print(format_ci_json_report(ci_report))
        else:
            print(format_ci_text_report(ci_report))
        sys.exit(1 if ci_report.overall_status == "fail" else 0)

    # Output report
    if args.sarif:
        print(format_sarif_report(scanner))
    elif args.json:
        print(format_json_report(scanner))
    else:
        print(format_text_report(scanner))

    # Exit with non-zero if critical or high findings
    critical_or_high = sum(
        1 for f in scanner.findings
        if f.severity >= Severity.HIGH
    )
    sys.exit(1 if critical_or_high > 0 else 0)


if __name__ == "__main__":
    main()
