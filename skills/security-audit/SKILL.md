---
name: security-audit
description: Audits a codebase for exposed secrets, vulnerable dependencies and risky code patterns in a single pass and writes audit.md ranked by severity, with the exact file and line and a fix for each finding. Use when asked for a security audit, a security review of a repository, or to check a project for leaked credentials or vulnerable packages.
---

# Security audit

One command audits the whole project. Do not split the work across sub-agents and do not read the
files one by one: the script has already read all of them.

## Steps

1. Run the audit once, from the root of the project to audit:

   ```bash
   python3 <skill-dir>/scripts/audit.py . --out audit.md
   ```

   `<skill-dir>` is the folder that contains this file. The script only reads files: it does not run
   the audited code and uses no network.

2. Read `audit.md`. Findings are sorted CRITICAL, HIGH, MEDIUM, LOW and each one has the file and
   line, why it matters, and a fix.

3. For every CRITICAL and HIGH finding, open the cited line and confirm it is real. If it is a false
   positive (a test value, an example), say so instead of reporting it as a flaw.

4. Report to the user:
   - the counts by severity,
   - the CRITICAL and HIGH findings, each with its file and line and its fix,
   - the section "What this audit does not cover", unchanged.

## Rules

- Never print a secret in full. The report already shows only its first characters.
- A secret found in a file must be rotated. Removing the line is not enough because the value stays
  in the Git history: always say this.
- Do not claim the project is secure. The audit finds what its rules cover and nothing more.
- If the user needs more coverage, suggest a full scanner (Trivy for dependencies, Semgrep for code,
  Gitleaks for the history) and read its output next to `audit.md`.
