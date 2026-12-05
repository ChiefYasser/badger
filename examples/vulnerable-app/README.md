# `vulnerable-app`, the sample project

A small Python API with eight flaws planted on purpose. It is the fixture the BADGER skills are
demonstrated and tested against: without it, nothing proves that `/badger-audit` finds anything.

**Nothing here is a real credential.** The project is never built, installed or run.

| What | Where |
|---|---|
| The planted flaws, with their file, line and severity | [`expected.json`](expected.json) |
| The check that they are still there | [`../../tests/check_skills.py`](../../tests/check_skills.py) |

## Why the scanners skip this folder

The folder is insecure by design, so the pipeline's own scanners would fail stage 1 and stage 2 on
it. Three exclusions keep the build honest about the rest of the repository:

| Scanner | Exclusion |
|---|---|
| Gitleaks | an allowlist on `^examples/vulnerable-app/` in `.gitleaks.toml` |
| Semgrep | `examples/` in `.semgrepignore` |
| Trivy | `--skip-dirs /src/examples` in the pipeline |

`tests/check_skills.py` fails the build if one of the three is removed, because a missing exclusion
turns a deliberate fixture into a red pipeline for the wrong reason.

Each exclusion was measured on 5 December 2026, in both directions. With the folder exposed,
Gitleaks reports 1 leak (`generic-api-key` at `config/settings.py:42`), Semgrep 5 blocking findings
and Trivy 4 vulnerabilities (3 critical, 1 high). With the exclusions in place, all three report
nothing. None of them is decorative.
