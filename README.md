# BADGER Build Automation, Detection, Governance, Evaluation & Reporting#

<img width="622" height="401" alt="image" src="https://github.com/user-attachments/assets/6b577880-3758-487b-8b95-7997c190b8c8" />


End-of-Year Project | 5IIR5 | SecDevOps

BADGER is an end-of-year project focused on the field of **SecDevOps**, aiming to integrate security into the software development and deployment lifecycle through automation, continuous detection, governance, evaluation, and reporting.

The name **BADGER** is more than just an animal reference. Inspired by the honey badger, it represents **boldness, resilience, determination, and the ability to face challenges without backing down** — values that align with our approach to cybersecurity.

It also serves as an acronym for:

- **B** — Build
- **A** — Automation
- **D** — Detection
- **G** — Governance
- **E** — Evaluation
- **R** — Reporting

Together, these principles define the project's vision: building a security-driven pipeline that continuously identifies risks, enforces security practices, evaluates vulnerabilities, and delivers actionable reports throughout the development lifecycle.


## DNS setup

create a subdomain of my own personel domaine in cloudflare  : <img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/e3e2e3ba-294f-447f-8949-55c7d73fff26" />
testing the resolving of the dns : but later we gon put the real ip of the sever <img width="637" height="857" alt="image" src="https://github.com/user-attachments/assets/05568fb9-7320-4a38-a28f-f81dcd5a3ca2" />

## What we build

BADGER is a set of **cybersecurity agent skills** and the **SecDevOps, Policy-as-Code pipeline that ships them safely**.

| Skill | What it does | Output |
|---|---|---|
| `security-audit` | Reads a codebase, runs scanners, explains and ranks the findings | `audit.md` |
| `grc-iso27001` | Maps findings and repository evidence to ISO/IEC 27001 Annex A controls (gap assessment, not certification) | `compliance.md` |

## Tools

| Area | Tools |
|---|---|
| Source and CI | <img src="docs/diagrams/logos/github.svg" alt="GitHub" title="GitHub" width="34" height="34"> GitHub &nbsp; <img src="docs/diagrams/logos/githubactions.svg" alt="GitHub Actions" title="GitHub Actions" width="34" height="34"> GitHub Actions |
| Security scans and policies | <img src="docs/diagrams/logos/gitleaks.png" alt="Gitleaks" title="Gitleaks" width="34" height="34"> Gitleaks &nbsp; <img src="docs/diagrams/logos/semgrep.png" alt="Semgrep" title="Semgrep" width="34" height="34"> Semgrep &nbsp; <img src="docs/diagrams/logos/trivy.svg" alt="Trivy" title="Trivy" width="34" height="34"> Trivy &nbsp; <img src="docs/diagrams/logos/opa.png" alt="OPA / Conftest" title="OPA / Conftest" width="34" height="34"> OPA / Conftest |
| Supply chain | <img src="docs/diagrams/logos/syft.png" alt="Syft (Anchore)" title="Syft (Anchore)" width="34" height="34"> Syft (Anchore) &nbsp; <img src="docs/diagrams/logos/sigstore.png" alt="Sigstore Cosign" title="Sigstore Cosign" width="34" height="34"> Sigstore Cosign |
| Infrastructure | <img src="docs/diagrams/logos/cloudflare.svg" alt="Cloudflare" title="Cloudflare" width="34" height="34"> Cloudflare &nbsp; <img src="docs/diagrams/logos/ubuntu.svg" alt="Ubuntu" title="Ubuntu" width="34" height="34"> Ubuntu &nbsp; <img src="docs/diagrams/logos/k3s.svg" alt="k3s" title="k3s" width="34" height="34"> k3s &nbsp; <img src="docs/diagrams/logos/kubernetes.svg" alt="Kubernetes" title="Kubernetes" width="34" height="34"> Kubernetes &nbsp; <img src="docs/diagrams/logos/nginx.svg" alt="Nginx" title="Nginx" width="34" height="34"> Nginx &nbsp; <img src="docs/diagrams/logos/terraform.svg" alt="Terraform" title="Terraform" width="34" height="34"> Terraform &nbsp; <img src="docs/diagrams/logos/ansible.svg" alt="Ansible" title="Ansible" width="34" height="34"> Ansible |
| Secrets, admission and monitoring | <img src="docs/diagrams/logos/vault.svg" alt="Vault" title="Vault" width="34" height="34"> Vault &nbsp; <img src="docs/diagrams/logos/kyverno.svg" alt="Kyverno" title="Kyverno" width="34" height="34"> Kyverno &nbsp; <img src="docs/diagrams/logos/prometheus.svg" alt="Prometheus" title="Prometheus" width="34" height="34"> Prometheus &nbsp; <img src="docs/diagrams/logos/grafana.svg" alt="Grafana" title="Grafana" width="34" height="34"> Grafana &nbsp; <img src="docs/diagrams/logos/loki.svg" alt="Loki" title="Loki" width="34" height="34"> Loki |
| Backup | <img src="docs/diagrams/logos/proxmox.svg" alt="Proxmox" title="Proxmox" width="34" height="34"> Proxmox &nbsp; <img src="docs/diagrams/logos/wireguard.svg" alt="WireGuard" title="WireGuard" width="34" height="34"> WireGuard |

## Pipeline architecture

![BADGER pipeline](docs/diagrams/pipeline.png)

## Infrastructure

![BADGER infrastructure](docs/diagrams/infrastructure.png)

Terraform manages Cloudflare and Proxmox. Ansible configures the VPS.

## Planning

![BADGER project plan](docs/diagrams/gantt.png)

The diagrams are generated by `python docs/diagrams/source/build.py`.

The task list is in [docs/backlog.md](docs/backlog.md).

## Deployment walkthrough

BADGER is deployed to the VPS automatically by [GitHub Actions](.github/workflows/pipeline.yml). The one-time preparation looked like this.

### 1. Connect to the VPS as root

![Connecting to the VPS as root](docs/screenshots/01-root-login.png)

### 2. Generate an SSH key

This first attempt ran the Windows commands on the server itself. The key for automated deployments was then generated on the laptop.

![Generating an SSH key](docs/screenshots/02-key-generation.png)

### 3. Create a dedicated user

![Creating the badger user](docs/screenshots/03-user-creation.png)

### 4. The `badger` user is ready

![Logged in as the badger user](docs/screenshots/04-badger-user-ready.png)

### 5. Add the VPS credentials to GitHub Actions secrets

![Repository secrets in GitHub](docs/screenshots/05-github-secrets.png)
