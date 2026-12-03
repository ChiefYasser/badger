# Annex A controls a repository can give evidence for

ISO/IEC 27001:2022 Annex A has 93 controls in four themes: organisational (5.1 to 5.37), people
(6.1 to 6.8), physical (7.1 to 7.14) and technological (8.1 to 8.34). The controls below are the ones
a repository can support or contradict. Assess each one. Every other control goes in the "Not
assessable from a repository" section of the report.

## Organisational controls

| Control | Title | Evidence to look for |
|---|---|---|
| 5.1 | Policies for information security | `SECURITY.md`, a security policy in `docs/`, policy-as-code rules (OPA, Kyverno, Conftest) |
| 5.8 | Information security in project management | security tasks in a backlog, threat model, security acceptance criteria |
| 5.9 | Inventory of information and other associated assets | SBOM generation (Syft, CycloneDX), lock files, an asset list for infrastructure |
| 5.15 | Access control | branch protection or CODEOWNERS, least-privilege `permissions:` in CI, RBAC in Kubernetes |
| 5.17 | Authentication information | no secret in code (see `audit.md`), secrets from a vault or CI secrets, secret scanning in CI |
| 5.21 | Managing information security in the ICT supply chain | pinned dependencies and actions (full SHA), image digests, signature checks (Cosign) |
| 5.23 | Information security for use of cloud services | cloud configuration as code (Terraform) with security settings: TLS, WAF, least privilege |
| 5.24 | Information security incident management planning and preparation | `SECURITY.md` with a contact and a reporting process, an incident runbook |
| 5.32 | Intellectual property rights | `LICENSE`, licence scanning of dependencies |
| 5.37 | Documented operating procedures | runbooks, deployment and rollback steps in docs |

## Technological controls

| Control | Title | Evidence to look for |
|---|---|---|
| 8.2 | Privileged access rights | containers not running as root, no `privileged: true`, narrow sudo rules, CI tokens with minimal scopes |
| 8.4 | Access to source code | CODEOWNERS, protected branches, signed commits or required reviews |
| 8.5 | Secure authentication | MFA or 2FA in the app, password hashing with argon2/bcrypt/scrypt, session settings |
| 8.7 | Protection against malware | image scanning, file upload checks, dependency scanning |
| 8.8 | Management of technical vulnerabilities | dependency and image scanners in CI (Trivy, Dependabot, Grype), a failing gate on HIGH/CRITICAL |
| 8.9 | Configuration management | infrastructure as code, pinned versions, configuration in Git with review |
| 8.12 | Data leakage prevention | secret scanning (Gitleaks), `.gitignore` for env files and keys, log redaction |
| 8.13 | Information backup | backup jobs or scripts, documented restore tests |
| 8.15 | Logging | application or infrastructure logging configuration, log shipping (Loki, ELK) |
| 8.16 | Monitoring activities | monitoring and alerting configuration (Prometheus, Grafana, alert rules) |
| 8.20 | Networks security | firewall rules, Kubernetes NetworkPolicy, WAF rules |
| 8.22 | Segregation of networks | separate networks or namespaces, deny-by-default network policies |
| 8.24 | Use of cryptography | TLS settings (minimum version 1.2), no disabled certificate checks, key management |
| 8.25 | Secure development life cycle | a CI pipeline with security stages, required checks before merge |
| 8.26 | Application security requirements | documented security requirements, input validation rules |
| 8.27 | Secure system architecture and engineering principles | architecture docs with trust boundaries, defence in depth |
| 8.28 | Secure coding | SAST in CI (Semgrep, CodeQL), linters, no injection findings in `audit.md` |
| 8.29 | Security testing in development and acceptance | security tests in CI, staging smoke tests, DAST |
| 8.31 | Separation of development, test and production environments | distinct environments in CI or IaC, production deploys gated |
| 8.32 | Change management | pull requests, reviews, CI before deploy, release history |
| 8.33 | Test information | no real personal data in fixtures or test databases |

## Always NOT ASSESSABLE from a repository

- **People (6.1 to 6.8):** screening, terms of employment, awareness and training, disciplinary
  process, responsibilities after termination, confidentiality agreements, remote working, event
  reporting by staff.
- **Physical (7.1 to 7.14):** perimeters, entry controls, offices, monitoring, protection against
  physical threats, secure areas, clear desk, equipment siting, off-site assets, storage media,
  supporting utilities, cabling, equipment maintenance, disposal of equipment.
- **Organisational controls not listed above** (for example 5.2 roles, 5.4 management
  responsibilities, 5.19 and 5.20 supplier agreements, 5.35 independent review): they need
  interviews and signed documents.

A document in the repository (for example a training plan) can be cited as a lead, but the control
stays NOT ASSESSABLE: the file shows an intention, not that it is applied.
