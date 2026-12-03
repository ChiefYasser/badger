# Template for audit.md

Copy this layout. Replace everything in `<...>`. Repeat the finding block for each finding, in
severity order, and number them.

````markdown
# Security audit: <project name>

Date: <YYYY-MM-DD> · Audited by: BADGER `/badger-audit`

## Summary

| Severity | Count |
|---|---|
| CRITICAL | <n> |
| HIGH | <n> |
| MEDIUM | <n> |
| LOW | <n> |

<Two or three sentences: the most serious problem and what to fix first.>

## Findings

### 1. <SEVERITY>: <short title>

**Location:** `<path/to/file>:<line>`
**Found by:** <manual review | Gitleaks | Semgrep | Trivy>

```<language>
<the line, with any secret redacted as abc***>
```

**Why it matters.** <What an attacker can do, in one or two sentences.>

**Fix.**

```diff
- <current code>
+ <fixed code>
```

<Only for a secret: **Rotate this secret now.** Removing it from the file does not remove it from the Git history.>

## Coverage

- **Files reviewed:** <n>, languages: <list>
- **Scanners run:** <list, or "none installed: manual review only">
- **Not covered:** <what was not checked, for example logic that needs the app to run, dependencies with no known advisory checked, the Git history if Gitleaks did not run>
````
