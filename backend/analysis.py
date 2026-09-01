import ast
import logging
import os
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor

DB_PATH = os.path.join(os.path.dirname(__file__), "patterns.db")
logger = logging.getLogger(__name__)

DEFAULT_PATTERNS = [
    (r"\beval\(|\bexec\(", "insecure-eval", 9.0),
    (r"os\.system\(|subprocess\.Popen\(|subprocess\.call\(|subprocess\.run\(", "command-injection", 9.5),
    (r"\.execute\(|\.executemany\(|cursor\.execute\(", "sql-injection-like", 8.0),
]

_EXECUTOR = ThreadPoolExecutor(max_workers=4)


def _safe_re_search(pattern, code, flags=0, timeout=2):
    future = _EXECUTOR.submit(re.search, pattern, code, flags)
    try:
        return future.result(timeout=timeout)
    except TimeoutError:
        logger.warning("Regex timed out for pattern: %s", pattern)
        return None
    except Exception as error:
        logger.warning("Regex error for pattern '%s': %s", pattern, error)
        return None


def get_db_connection():
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


def _load_patterns_from_db():
    if not os.path.exists(DB_PATH):
        return tuple(DEFAULT_PATTERNS)
    try:
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT pattern, tag, severity FROM patterns")
            rows = cur.fetchall()
        if not rows:
            return tuple(DEFAULT_PATTERNS)
        return tuple((row[0], row[1], float(row[2])) for row in rows)
    except (sqlite3.Error, OSError, TypeError, ValueError) as error:
        logger.warning("Database error while loading patterns: %s", error)
        return tuple(DEFAULT_PATTERNS)


def analyze_python(code):
    patterns = _load_patterns_from_db()
    matches = []

    for pat, tag, severity in patterns:
        try:
            if _safe_re_search(pat, code, re.IGNORECASE | re.DOTALL):
                matches.append({"tag": tag, "pattern": pat, "severity": severity, "source": "regex"})
        except re.error as error:
            logger.warning("Skipping invalid regex pattern '%s': %s", pat, error)

    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in ("eval", "exec"):
                    matches.append({
                        "tag": "insecure-eval",
                        "pattern": "ast:eval/exec",
                        "severity": 9.0,
                        "source": "ast",
                    })
                if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                    module_name = node.func.value.id
                    function_name = node.func.attr
                    if (module_name == "subprocess" and function_name in {"Popen", "call", "run"}) or (
                        module_name == "os" and function_name == "system"
                    ):
                        matches.append({
                            "tag": "command-injection",
                            "pattern": "ast:subprocess/os.system",
                            "severity": 9.5,
                            "source": "ast",
                        })
    except SyntaxError:
        pass

    return matches


def analyze_code(code):
    return analyze_python(code)
