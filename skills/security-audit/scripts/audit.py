#!/usr/bin/env python3
"""BADGER security-audit: one pass over a codebase, one audit.md.

Usage:  python3 audit.py <project-dir> [--out audit.md] [--json audit.json] [--fail-on high]

The whole audit is a single command: no sub-agents, no repeated tool calls. The script only reads
files. It never executes the audited code and never sends anything over the network.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

SEVERITIES = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build", ".terraform", ".tox"}
MAX_BYTES = 1_000_000
TEXT_SUFFIXES = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rb", ".php", ".cs", ".sh", ".yml", ".yaml",
    ".json", ".toml", ".ini", ".cfg", ".conf", ".env", ".tf", ".txt", ".html", ".xml", ".properties",
}

# ---------------------------------------------------------------- rules
# Secrets: (id, title, regex, severity)
SECRET_RULES = [
    ("secret-aws-key", "AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "CRITICAL"),
    ("secret-private-key", "Private key in the repository",
     re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "CRITICAL"),
    ("secret-github-token", "GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"), "CRITICAL"),
    ("secret-generic", "Hard-coded credential",
     re.compile(r"""(?ix)\b[\w.-]*(?:api[_-]?key|token|secret|passwd|password|credential)[\w.-]*\s*[:=]\s*
                    ["']([A-Za-z0-9_\-+/=.]{12,})["']"""), "CRITICAL"),
]
# Values that are clearly placeholders are not reported.
PLACEHOLDER = re.compile(r"(?i)(changeme|example|placeholder|your[_-]|<.*>|\$\{|os\.environ|getenv|xxxx)")

# Code patterns: (id, title, regex, severity, suffixes, why, fix_old, fix_new)
CODE_RULES = [
    ("sql-injection", "SQL injection",
     re.compile(r"""\.execute(?:many)?\(\s*(?:f(["'])(?:(?!\1).)*\b(?:SELECT|INSERT|UPDATE|DELETE)\b(?:(?!\1).)*\{|(["'])(?:(?!\2).)*\b(?:SELECT|INSERT|UPDATE|DELETE)\b(?:(?!\2).)*\2\s*(?:%|\+|\.format))""", re.I),
     "HIGH", {".py"},
     "A query built from strings lets an attacker change its meaning. Parameterised queries let the driver escape every value.",
     "cur.execute(f\"SELECT ... '{value}'\")", "cur.execute(\"SELECT ... %s\", (value,))"),
    ("unsafe-yaml", "Unsafe YAML parsing",
     re.compile(r"\byaml\.(?:full_load|load|unsafe_load)\((?![^)]*Loader\s*=\s*(?:yaml\.)?SafeLoader)"),
     "HIGH", {".py"},
     "These loaders can build arbitrary Python objects from untrusted input.",
     "yaml.full_load(raw)", "yaml.safe_load(raw)"),
    ("shell-injection", "Command injection through the shell",
     re.compile(r"subprocess\.\w+\([^)]*shell\s*=\s*True"), "HIGH", {".py"},
     "With shell=True a value that reaches the command can add commands of its own.",
     "subprocess.run(\"ping -c 1 \" + host, shell=True)", "subprocess.run([\"ping\", \"-c\", \"1\", host])"),
    ("weak-hash", "Weak hash used for passwords",
     re.compile(r"hashlib\.(?:md5|sha1)\("), "MEDIUM", {".py"},
     "MD5 and SHA-1 are fast and unsalted: leaked hashes are cracked in seconds.",
     "hashlib.md5(password.encode())", "argon2 / bcrypt / scrypt, for example bcrypt.hashpw(password, bcrypt.gensalt())"),
    ("tls-verify-off", "TLS verification disabled",
     re.compile(r"\bverify\s*=\s*False\b"), "MEDIUM", {".py"},
     "Without certificate checks any machine on the path can impersonate the server.",
     "requests.get(url, verify=False)", "requests.get(url)  # verify is on by default"),
    ("eval-use", "Dynamic code execution",
     re.compile(r"(?<![\w.])(?:eval|exec)\("), "HIGH", {".py", ".js"},
     "eval/exec run whatever text they receive.", "eval(value)", "parse the value (json.loads, ast.literal_eval)"),
    ("debug-on", "Debug mode enabled",
     re.compile(r"^\s*DEBUG\s*=\s*True\b"), "MEDIUM", {".py"},
     "Debug pages leak source code, settings and sometimes allow code execution.", "DEBUG = True", "DEBUG = False"),
]

# ---------------------------------------------------------------- dependencies
ADVISORIES = json.loads((Path(__file__).with_name("advisories.json")).read_text(encoding="utf-8"))


def parse_version(text):
    parts = []
    for piece in re.split(r"[.\-+]", text):
        m = re.match(r"\d+", piece)
        if not m:
            break
        parts.append(int(m.group()))
    return tuple(parts)


def is_text(path):
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in {"Dockerfile", "Makefile", ".env"}


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = Path(dirpath) / name
            try:
                if path.stat().st_size > MAX_BYTES or not is_text(path):
                    continue
            except OSError:
                continue
            yield path


def redact(value):
    return value[:3] + "***" if len(value) > 6 else "***"


def scan(root):
    findings = []
    files = 0
    for path in walk(root):
        files += 1
        rel = path.relative_to(root).as_posix()
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        suffix = path.suffix.lower()

        for number, line in enumerate(lines, 1):
            for rule_id, title, regex, severity in SECRET_RULES:
                m = regex.search(line)
                if not m:
                    continue
                value = m.group(1) if m.groups() else m.group(0)
                if PLACEHOLDER.search(line) or PLACEHOLDER.search(value):
                    continue
                findings.append({
                    "id": rule_id, "title": title, "severity": severity, "file": rel, "line": number,
                    "evidence": line.replace(value, redact(value)).strip(),
                    "why": "A secret committed to Git stays in the history even after the line is removed.",
                    "fix_old": line.strip().replace(value, "..."),
                    "fix_new": "read it from the environment, for example os.environ[\"NAME\"]",
                    "note": "Rotate the secret now: removing it from the file does not remove it from Git history.",
                })
                break
            for rule_id, title, regex, severity, suffixes, why, old, new in CODE_RULES:
                if suffix in suffixes and regex.search(line):
                    findings.append({
                        "id": rule_id, "title": title, "severity": severity, "file": rel, "line": number,
                        "evidence": line.strip(), "why": why, "fix_old": old, "fix_new": new, "note": "",
                    })

        if path.name.startswith("requirements") and suffix == ".txt":
            for number, line in enumerate(lines, 1):
                m = re.match(r"\s*([A-Za-z0-9_.\-]+)(?:\[[^\]]*\])?\s*==\s*([0-9][^\s;#]*)", line)
                if not m:
                    continue
                name, version = m.group(1).lower().replace("_", "-"), m.group(2)
                for adv in ADVISORIES.get(name, []):
                    if parse_version(version) < parse_version(adv["fixed"]):
                        findings.append({
                            "id": "dependency-" + adv["cve"].lower(),
                            "title": f"Vulnerable dependency, {adv['cve']}",
                            "severity": adv["severity"], "file": rel, "line": number,
                            "evidence": line.strip(),
                            "why": adv["summary"] + f" (CVSS {adv['cvss']}.)",
                            "fix_old": f"{m.group(1)}=={version}", "fix_new": f"{m.group(1)}=={adv['fixed']} or later",
                            "note": "",
                        })
    order = {s: i for i, s in enumerate(SEVERITIES)}
    findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"]))
    return findings, files


def render(findings, files, target):
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in SEVERITIES}
    out = [f"# Security audit: {target}", "",
           f"Files read: {files}. Findings: {len(findings)}.", "",
           "| Severity | Count |", "|---|---|"]
    out += [f"| {s} | {counts[s]} |" for s in SEVERITIES]
    out.append("")
    for n, f in enumerate(findings, 1):
        out += [f"## {n}. {f['severity']}: {f['title']}", "",
                f"`{f['file']}:{f['line']}` (rule `{f['id']}`)", "",
                "```", f["evidence"], "```", "",
                f"**Why it matters.** {f['why']}", "",
                "**Fix.**", "```diff", f"- {f['fix_old']}", f"+ {f['fix_new']}", "```", ""]
        if f["note"]:
            out += [f"**Note.** {f['note']}", ""]
    if not findings:
        out += ["No finding from the built-in rules.", ""]
    out += ["## What this audit does not cover", "",
            "- Findings that need the code to run (authorisation logic, race conditions, business rules).",
            "- Dependency advisories outside `advisories.json`: run a full scanner such as Trivy for those.",
            "- Languages other than Python and JavaScript for code patterns.",
            "- Secrets that were removed from the files but remain in the Git history.", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--out", default="audit.md")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--fail-on", choices=[s.lower() for s in SEVERITIES])
    args = ap.parse_args()

    root = Path(args.project).resolve()
    if not root.is_dir():
        sys.exit(f"not a directory: {root}")
    findings, files = scan(root)
    Path(args.out).write_text(render(findings, files, root.name), encoding="utf-8")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(findings, indent=2), encoding="utf-8")
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in SEVERITIES}
    print(f"{files} files read, {len(findings)} findings " + ", ".join(f"{s} {counts[s]}" for s in SEVERITIES))
    print(f"report written to {args.out}")
    if args.fail_on:
        limit = SEVERITIES.index(args.fail_on.upper())
        if any(SEVERITIES.index(f["severity"]) <= limit for f in findings):
            sys.exit(1)


if __name__ == "__main__":
    main()
