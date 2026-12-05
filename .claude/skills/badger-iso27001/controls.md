# The 93 Annex A controls, and what a repository can show for each

ISO/IEC 27001:2022 Annex A has 93 controls in four themes: organisational (5.1 to 5.37), people
(6.1 to 6.8), physical (7.1 to 7.14) and technological (8.1 to 8.34).

**Every one of the 93 appears below.** 63 of them have evidence to look for in a repository: assess
those and give each a status. The other 30 have the reason a repository cannot prove them: report
those as NOT ASSESSABLE **with that reason**, never as COVERED and never as MISSING.

A control is in the second list because of what it is about, not because it was inconvenient. If a
repository happens to hold a document for one of them, cite it as a lead and leave the status
NOT ASSESSABLE: a file shows an intention, not that the control is applied.

## Organisational controls, 5.1 to 5.37

### Assessable from a repository (28)

| Control | Title | Evidence to look for |
|---|---|---|
| 5.1 | Policies for information security | `SECURITY.md`, a security policy in `docs/`, policy-as-code rules (OPA, Kyverno, Conftest) |
| 5.2 | Information security roles and responsibilities | `CODEOWNERS`, a maintainers or owners file, named owners in a backlog, an on-call rota in docs |
| 5.3 | Segregation of duties | required reviews so an author cannot approve their own change, deploy credentials separate from build credentials, a CI gate one person cannot bypass |
| 5.7 | Threat intelligence | automated advisory feeds (Dependabot, Renovate, Trivy database updates), security advisories enabled, a documented source of CVE information |
| 5.8 | Information security in project management | security tasks in a backlog, threat model, security acceptance criteria |
| 5.9 | Inventory of information and other associated assets | SBOM generation (Syft, CycloneDX), lock files, an asset list for infrastructure |
| 5.12 | Classification of information | data classification in docs or schemas, classification labels on resources in infrastructure code |
| 5.13 | Labelling of information | tags or labels on resources in infrastructure code, confidentiality markers in document headers |
| 5.14 | Information transfer | TLS enforced on every transfer, SSH or SFTP instead of plaintext protocols, no FTP or Telnet, signed artefacts for transfer |
| 5.15 | Access control | branch protection or CODEOWNERS, least-privilege `permissions:` in CI, RBAC in Kubernetes |
| 5.16 | Identity management | identities created as code (IAM, Ansible users, service accounts), one identity per person or service, no shared account |
| 5.17 | Authentication information | no secret in code (see `audit.md`), secrets from a vault or CI secrets, secret scanning in CI |
| 5.18 | Access rights | RBAC and role definitions in code, a joiner or leaver script, a documented review of who has access |
| 5.21 | Managing information security in the ICT supply chain | pinned dependencies and actions (full SHA), image digests, signature checks (Cosign) |
| 5.23 | Information security for use of cloud services | cloud configuration as code (Terraform) with security settings: TLS, WAF, least privilege |
| 5.24 | Information security incident management planning and preparation | `SECURITY.md` with a contact and a reporting process, an incident runbook |
| 5.25 | Assessment and decision on information security events | alert rules with a severity and a destination, thresholds that say which event is an incident |
| 5.26 | Response to information security incidents | runbooks with the steps to take, automated rollback, a break-glass procedure |
| 5.27 | Learning from information security incidents | post-incident notes in docs, issues labelled as incidents with the fix commit that followed |
| 5.28 | Collection of evidence | log retention settings, append-only or immutable logs, signed artefacts, SBOM and scan reports kept per release |
| 5.29 | Information security during disruption | rollback blocks in the deployment code, failover or standby configuration, a documented degraded mode |
| 5.30 | ICT readiness for business continuity | backup jobs with a schedule, a restore that has been tested and written up, redundancy in infrastructure code |
| 5.31 | Legal, statutory, regulatory and contractual requirements | a register of applicable requirements in docs, licence scanning, technical measures tied to a named regulation (retention, residency) |
| 5.32 | Intellectual property rights | `LICENSE`, licence scanning of dependencies |
| 5.33 | Protection of records | retention settings on logs and records, immutable or write-once storage, an audit trail that cannot be edited |
| 5.34 | Privacy and protection of PII | where personal data is handled in the code, retention and deletion code, no real personal data in fixtures, a privacy notice |
| 5.36 | Compliance with policies, rules and standards for information security | policy-as-code gates that enforce the policies automatically (Conftest, Kyverno), a failing build when a rule is broken |
| 5.37 | Documented operating procedures | runbooks, deployment and rollback steps in docs |

### Not assessable from a repository (9)

| Control | Title | Why a repository cannot prove it |
|---|---|---|
| 5.4 | Management responsibilities | it needs management to have required and supported the work, which is shown by minutes and attestations, not by files |
| 5.5 | Contact with authorities | it needs records of the contact with regulators and law enforcement, kept outside the code |
| 5.6 | Contact with special interest groups | it needs membership and participation records |
| 5.10 | Acceptable use of information and other associated assets | it needs a rule accepted by each user; a document in the repository shows the rule, not its acceptance |
| 5.11 | Return of assets | it needs the records of what was handed back when someone left |
| 5.19 | Information security in supplier relationships | it needs the supplier selection and review process, which lives in contracts and meetings |
| 5.20 | Addressing information security within supplier agreements | it needs the signed agreements themselves |
| 5.22 | Monitoring, review and change management of supplier services | it needs the supplier's own reports and the review that followed; an uptime check shows availability, not a security review |
| 5.35 | Independent review of information security | it needs a review by someone independent of the work, with their report |

## People controls, 6.1 to 6.8

### Assessable from a repository (2)

| Control | Title | Evidence to look for |
|---|---|---|
| 6.7 | Remote working | VPN or WireGuard configuration, SSH restricted to keys with a forced command, MFA on remote access, a bastion or jump host defined in code |
| 6.8 | Information security event reporting | a reporting channel in `SECURITY.md`, an issue template for security reports, alert routing that reaches a person |

### Not assessable from a repository (6)

| Control | Title | Why a repository cannot prove it |
|---|---|---|
| 6.1 | Screening | it needs background checks on people, done before they are hired |
| 6.2 | Terms and conditions of employment | it needs the signed employment terms |
| 6.3 | Information security awareness, education and training | it needs people to have been trained; material in the repository shows the plan, not the attendance |
| 6.4 | Disciplinary process | it needs a process applied to people, with its records |
| 6.5 | Responsibilities after termination or change of employment | it needs what was communicated to the person who left |
| 6.6 | Confidentiality or non-disclosure agreements | it needs the signed agreements |

## Physical controls, 7.1 to 7.14

### Assessable from a repository (1)

| Control | Title | Evidence to look for |
|---|---|---|
| 7.10 | Storage media | encryption at rest declared in infrastructure code (encrypted volumes, disks or buckets), and a wipe step in a decommission script. Only the encryption part is visible: how media are handled, moved and destroyed stays outside the repository, so COVERED is almost never right here |

### Not assessable from a repository (13)

| Control | Title | Why a repository cannot prove it |
|---|---|---|
| 7.1 | Physical security perimeters | it is about walls, doors and the building |
| 7.2 | Physical entry | it needs the entry controls at the site and their logs |
| 7.3 | Securing offices, rooms and facilities | it is about the rooms themselves |
| 7.4 | Physical security monitoring | it needs the cameras and alarms, and their records |
| 7.5 | Protecting against physical and environmental threats | it is about fire, water, power and where the site is |
| 7.6 | Working in secure areas | it needs the rules applied inside a physical area |
| 7.7 | Clear desk and clear screen | it is observed at the desk, not in a file |
| 7.8 | Equipment siting and protection | it is about where the hardware sits |
| 7.9 | Security of assets off-premises | it needs the records of equipment taken off site |
| 7.11 | Supporting utilities | it is about power, cooling and water at the site |
| 7.12 | Cabling security | it is about the cables in the building |
| 7.13 | Equipment maintenance | it needs the maintenance records for the hardware |
| 7.14 | Secure disposal or re-use of equipment | it needs the certificates and records of what was destroyed or re-used |

## Technological controls, 8.1 to 8.34

### Assessable from a repository (32)

| Control | Title | Evidence to look for |
|---|---|---|
| 8.2 | Privileged access rights | containers not running as root, no `privileged: true`, narrow sudo rules, CI tokens with minimal scopes |
| 8.3 | Information access restriction | authorisation checks in the code before data is returned, RBAC or row-level rules, object ACLs, no endpoint that trusts a client-supplied identifier |
| 8.4 | Access to source code | CODEOWNERS, protected branches, signed commits or required reviews |
| 8.5 | Secure authentication | MFA or 2FA in the app, password hashing with argon2/bcrypt/scrypt, session settings |
| 8.6 | Capacity management | resource requests and limits, autoscaling configuration, alerts on saturation, a documented capacity margin |
| 8.7 | Protection against malware | image scanning, file upload checks, dependency scanning |
| 8.8 | Management of technical vulnerabilities | dependency and image scanners in CI (Trivy, Dependabot, Grype), a failing gate on HIGH/CRITICAL |
| 8.9 | Configuration management | infrastructure as code, pinned versions, configuration in Git with review |
| 8.10 | Information deletion | retention or TTL settings, a deletion endpoint or job, log rotation, cleanup of temporary data |
| 8.11 | Data masking | redaction in logs and reports, masking in the code, anonymised or synthetic fixtures |
| 8.12 | Data leakage prevention | secret scanning (Gitleaks), `.gitignore` for env files and keys, log redaction |
| 8.13 | Information backup | backup jobs or scripts, documented restore tests |
| 8.14 | Redundancy of information processing facilities | more than one replica, a standby or failover declared in infrastructure code, health checks that remove a failed instance |
| 8.15 | Logging | application or infrastructure logging configuration, log shipping (Loki, ELK) |
| 8.16 | Monitoring activities | monitoring and alerting configuration (Prometheus, Grafana, alert rules) |
| 8.17 | Clock synchronisation | NTP or chrony configured in the server code or in cloud-init, one time source behind the logs |
| 8.18 | Use of privileged utility programs | restricted sudoers, a forced command on an SSH key, no shell in the container image, dropped Linux capabilities |
| 8.19 | Installation of software on operational systems | packages pinned and installed by the configuration code, a read-only root filesystem, admission control that refuses an unapproved image, no ad hoc install step |
| 8.20 | Networks security | firewall rules, Kubernetes NetworkPolicy, WAF rules |
| 8.21 | Security of network services | TLS on every exposed service, a short and declared list of open ports, provider-side security settings for the service |
| 8.22 | Segregation of networks | separate networks or namespaces, deny-by-default network policies |
| 8.23 | Web filtering | WAF rules, an egress allowlist, a deny-all egress policy, a proxy that limits outbound destinations |
| 8.24 | Use of cryptography | TLS settings (minimum version 1.2), no disabled certificate checks, key management |
| 8.25 | Secure development life cycle | a CI pipeline with security stages, required checks before merge |
| 8.26 | Application security requirements | documented security requirements, input validation rules |
| 8.27 | Secure system architecture and engineering principles | architecture docs with trust boundaries, defence in depth |
| 8.28 | Secure coding | SAST in CI (Semgrep, CodeQL), linters, no injection findings in `audit.md` |
| 8.29 | Security testing in development and acceptance | security tests in CI, staging smoke tests, DAST |
| 8.31 | Separation of development, test and production environments | distinct environments in CI or IaC, production deploys gated |
| 8.32 | Change management | pull requests, reviews, CI before deploy, release history |
| 8.33 | Test information | no real personal data in fixtures or test databases |
| 8.34 | Protection of information systems during audit testing | audit and scan tooling that is read-only and says so, scans scoped to a copy or to a non-production environment, a scan schedule that avoids production load |

### Not assessable from a repository (2)

| Control | Title | Why a repository cannot prove it |
|---|---|---|
| 8.1 | User endpoint devices | it is about the laptops and phones people use, managed outside the repository |
| 8.30 | Outsourced development | it needs the agreement with the outside developer and the oversight of their work |

## Counting the report

Every assessment covers all 93 controls: 63 given a status from the evidence, and 30 reported as
NOT ASSESSABLE with the reason above. The four themes add up to 37, 8, 14 and 34. If the summary
does not add up to 93, a control was skipped.
