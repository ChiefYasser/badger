#!/usr/bin/env python3
"""Checks the security-audit skill: it must find every flaw planted in the sample project,
must not raise a false alarm on safe code, and must stay a single read-only command.

Usage: python3 tests/check_skills.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIT = ROOT / "skills" / "security-audit" / "scripts" / "audit.py"
SAMPLE = ROOT / "examples" / "vulnerable-app"

# (file, line, rule, severity): the flaws planted in examples/vulnerable-app
EXPECTED = [
    ("config/settings.py", 42, "secret-generic", "CRITICAL"),
    ("requirements.txt", 3, "dependency-cve-2020-1747", "CRITICAL"),
    ("requirements.txt", 4, "dependency-cve-2019-10906", "HIGH"),
    ("api/users.py", 19, "unsafe-yaml", "HIGH"),
    ("api/users.py", 24, "shell-injection", "HIGH"),
    ("api/users.py", 47, "sql-injection", "HIGH"),
    ("api/users.py", 14, "weak-hash", "MEDIUM"),
    ("api/users.py", 28, "tls-verify-off", "MEDIUM"),
]

SAFE_PROJECT = {
    "app.py": (
        "import os\n"
        "import yaml\n"
        "TOKEN = os.environ['API_TOKEN']\n"
        "def load(raw):\n    return yaml.safe_load(raw)\n"
        "def find(cur, email):\n    cur.execute('SELECT * FROM users WHERE email = %s', (email,))\n"
        "def count(cur):\n    cur.execute('SELECT count(*) FROM users')\n"
    ),
    "requirements.txt": "PyYAML==6.0.2\nJinja2==3.1.4\n",
}


def run(project, out, extra=()):
    return subprocess.run(
        [sys.executable, str(AUDIT), str(project), "--out", str(out), *extra],
        capture_output=True, text=True,
    )


def main():
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        # 1. every planted flaw is found, with the right file, line and severity
        report, data = tmp / "audit.md", tmp / "audit.json"
        result = run(SAMPLE, report, ["--json", str(data)])
        if result.returncode != 0:
            errors.append(f"audit failed: {result.stderr.strip()}")
        found = {(f["file"], f["line"], f["id"], f["severity"]) for f in json.loads(data.read_text())}
        for item in EXPECTED:
            if item not in found:
                errors.append(f"missed: {item}")
        extra = found - set(EXPECTED)
        if extra:
            errors.append(f"unexpected findings: {sorted(extra)}")

        # 2. the report carries what the skill promises
        text = report.read_text()
        for needle in ("## 1. CRITICAL", "config/settings.py:42", "```diff", "What this audit does not cover"):
            if needle not in text:
                errors.append(f"report lacks: {needle}")
        if "hardcoded-token-value" in text:
            errors.append("the report prints a secret in full")

        # 3. no false alarm on safe code
        safe = tmp / "safe"
        safe.mkdir()
        for name, content in SAFE_PROJECT.items():
            (safe / name).write_text(content)
        safe_data = tmp / "safe.json"
        run(safe, tmp / "safe.md", ["--json", str(safe_data)])
        false_alarms = json.loads(safe_data.read_text())
        if false_alarms:
            errors.append(f"false alarms on safe code: {[(f['file'], f['line'], f['id']) for f in false_alarms]}")

        # 4. --fail-on turns findings into a failing exit code
        if run(SAMPLE, tmp / "x.md", ["--fail-on", "high"]).returncode != 1:
            errors.append("--fail-on high did not fail on the sample")
        if run(safe, tmp / "y.md", ["--fail-on", "low"]).returncode != 0:
            errors.append("--fail-on low failed on safe code")

    # 5. the script stays read-only and offline
    source = AUDIT.read_text()
    for forbidden in ("import socket", "import urllib", "import requests", "import subprocess",
                      "from subprocess", "from urllib", "from socket", "os.system(", "os.popen("):
        if forbidden in source:
            errors.append(f"audit.py must stay read-only and offline, found: {forbidden}")

    for e in errors:
        print("ERROR:", e)
    print(f"{len(EXPECTED)} planted flaws checked, {len(errors)} error(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
