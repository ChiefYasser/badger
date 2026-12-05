# `iso-evidence`, the sample project for `/badger-iso27001`

A small project that carries real evidence for some Annex A controls and deliberately carries none
for others. It is the fixture `/badger-iso27001` is demonstrated against: run

```bash
/badger-iso27001 examples/iso-evidence
```

and the report should find evidence where [`expected.json`](expected.json) says there is some, and
report MISSING where it says there is none.

| What | Where |
|---|---|
| The controls this project evidences, and the ones it deliberately does not | [`expected.json`](expected.json) |
| The check that the evidence is still where it is claimed to be | [`../../tests/check_skill_iso27001.py`](../../tests/check_skill_iso27001.py) |

## What is in it

| File | Controls it speaks to |
|---|---|
| `SECURITY.md` | 5.1 policies, 5.24 incident planning, 6.8 event reporting |
| `LICENSE` | 5.32 intellectual property |
| `CODEOWNERS` | 5.2 roles, 5.3 segregation of duties, 8.4 access to source code |
| `.github/workflows/ci.yml` | 5.15 access control in CI, 5.21 supply chain, 5.36 policy enforcement, 8.8 vulnerabilities, 8.25 secure development, 8.28 secure coding, 8.32 change management |
| `infra/main.tf` | 5.23 cloud services, 7.10 encryption at rest, 8.21 network services, 8.24 cryptography |
| `k8s/app.yaml` | 8.2 privileged access, 8.6 capacity, 8.14 redundancy, 8.19 software installation, 8.20 and 8.22 networks, 8.23 egress filtering |
| `ansible/hardening.yml` | 6.7 remote working, 8.17 clock, 8.18 privileged utilities |
| `app/auth.py` | 5.17 authentication information, 8.3 access restriction, 8.5 secure authentication, 8.11 data masking |
| `docs/runbook.md` | 5.26 incident response, 5.29 disruption, 5.37 operating procedures |
| `docs/backup.md` | 5.30 continuity readiness, 8.13 backup |

## What is deliberately absent

No SBOM, no data classification, no labelling, no logging or monitoring configuration, no
post-incident notes, no retention settings. Those controls must come back MISSING, not COVERED and
not silently dropped. `expected.json` lists them.

**Nothing here is a real credential, a real host or a real key.** The project is never built,
installed or run.

The pipeline's scanners skip `examples/` (see
[`../vulnerable-app/README.md`](../vulnerable-app/README.md)), but unlike the audit sample this one
does not need the exclusion: measured on 5 December 2026 with the folder exposed, Gitleaks reports 0
leaks, Semgrep 0 findings over 428 rules and Trivy 0 misconfigurations at HIGH and CRITICAL. A
project that claims to show good practice should survive the scanners, not hide from them.
