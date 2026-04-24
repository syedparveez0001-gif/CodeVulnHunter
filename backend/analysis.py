import ast
import logging
import os
import re
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "patterns.db")
logger = logging.getLogger(__name__)

DEFAULT_PATTERNS = [
    # pattern, tag, severity (0-10)
    (r"\beval\(|\bexec\(", "insecure-eval", 9.0),
    (r"os\.system\(|subprocess\.Popen\(|subprocess\.call\(|subprocess\.run\(", "command-injection", 9.5),
    (r"input\(|raw_input\(|sys\.argv", "taint-source", 6.0),
    (r"SELECT .*FROM", "sql-injection-like", 8.0),
]


def _load_patterns_from_db():
    if not os.path.exists(DB_PATH):
        return DEFAULT_PATTERNS
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute("SELECT pattern, tag, severity FROM patterns")
            rows = cur.fetchall()
        if not rows:
            return DEFAULT_PATTERNS
        return [(row[0], row[1], float(row[2])) for row in rows]
    except (sqlite3.Error, OSError, TypeError, ValueError) as error:
        logger.warning("Database error while loading patterns: %s", error)
        return DEFAULT_PATTERNS


def analyze_python(code):
    patterns = _load_patterns_from_db()
    matches = []

    # Regex based matches
    for pat, tag, severity in patterns:
        try:
            if re.search(pat, code, re.IGNORECASE | re.DOTALL):
                matches.append({"tag": tag, "pattern": pat, "severity": severity, "source": "regex"})
        except re.error as error:
            logger.warning("Skipping invalid regex pattern '%s': %s", pat, error)

    # AST-based simple checks
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                # detect use of exec/eval
                if isinstance(node.func, ast.Name) and node.func.id in ("eval", "exec"):
                    matches.append({"tag": "insecure-eval", "pattern": "ast:eval/exec", "severity": 9.0, "source": "ast"})
                # detect subprocess and os.system command execution
                if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                    module_name = node.func.value.id
                    function_name = node.func.attr
                    if (module_name == "subprocess" and function_name in {"Popen", "call", "run"}) or (
                        module_name == "os" and function_name == "system"
                    ):
                        matches.append(
                            {
                                "tag": "command-injection",
                                "pattern": "ast:subprocess/os.system",
                                "severity": 9.5,
                                "source": "ast",
                            }
                        )
    except SyntaxError:
        # If code can't parse, fall back to regex results.
        pass

    # deduplicate by tag
    unique = {}
    for match in matches:
        existing = unique.get(match["tag"])
        if existing is None or match["severity"] > existing["severity"]:
            unique[match["tag"]] = match
    return list(unique.values())


def analyze_code(code):
    return analyze_python(code)
