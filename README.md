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

BADGER is a set of **cybersecurity agent skills** and the **DevSecOps pipeline that ships them safely**.

| Skill | What it does | Output |
|---|---|---|
| `security-audit` | Reads a codebase, runs scanners, explains and ranks the findings | `audit.md` |
| `grc-iso27001` | Maps findings and repository evidence to ISO/IEC 27001 Annex A controls (gap assessment, not certification) | `compliance.md` |

## Pipeline architecture

```mermaid
flowchart LR
    dev[Developer push] --> secrets[Gitleaks]
    secrets --> sast[Semgrep and Trivy]
    sast --> policy[OPA / Conftest<br/>skill rules]
    policy --> tests[Skill tests on a<br/>vulnerable sample project]
    tests --> pack[Package, SBOM<br/>and signature]
    pack --> staging[Deploy catalog<br/>to staging]
    staging --> gate{Manual approval}
    gate --> prod[Production]
```

## Infrastructure

```mermaid
flowchart TB
    users[Users and developers] -->|HTTPS| cf[Cloudflare<br/>DNS, CDN, WAF]
    cf --> ingress
    subgraph vps[LWS VPS, Ubuntu, k3s]
        ingress[Ingress] --> catalog[Skills catalog website]
        platform[Vault, Kyverno]
        obs[Prometheus, Grafana, Loki]
    end
    subgraph onprem[Proxmox, on-premises]
        backup[Backup VM<br/>encrypted storage]
    end
    backup -->|pulls backups over WireGuard| vps
```

Terraform manages Cloudflare and Proxmox. Ansible configures the VPS.

## Planning

```mermaid
gantt
    title BADGER plan
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Skills
    security-audit skill           :s1, 2026-11-30, 7d
    Vulnerable sample and tests    :s2, after s1, 5d
    grc-iso27001 skill             :s3, after s1, 7d
    section Pipeline
    Scans and policies             :p1, 2026-11-30, 7d
    Package, SBOM and signature    :p2, after s2, 4d
    section Infrastructure
    VPS, k3s and Cloudflare        :i1, 2026-12-07, 7d
    Catalog website and deployment :i2, after i1, 5d
    Proxmox, WireGuard and backups :i3, after i1, 7d
    Vault, Kyverno and monitoring  :i4, after i2, 5d
    section Delivery
    End-to-end tests and demo      :d1, 2026-12-19, 4d
    Report and defense slides      :d2, 2026-12-14, 14d
```

The task list is in [docs/backlog.md](docs/backlog.md).


