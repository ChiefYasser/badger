# BADGER backlog

Priority: **P1** is needed for the demo, **P2** completes the architecture, **P3** is optional.

| ID | Epic | Task | Done when | Priority | Week of |
|---|---|---|---|---|---|
| B01 | Skills | Write the `security-audit` skill (`SKILL.md`, checklists, report template) | It produces `audit.md` with file, line, severity and fix | P1 | 30 Nov |
| B02 | Skills | Add scanner scripts (Gitleaks, Semgrep, Trivy) | The report cites scanner findings | P1 | 30 Nov |
| B03 | Pipeline | Secret, code and dependency scans on every pull request | A planted secret blocks the merge | P1 | 30 Nov |
| B04 | Pipeline | OPA rules for skills | A skill without a description, or one that runs remote code, is rejected | P1 | 30 Nov |
| B05 | Skills | Build the vulnerable sample project | Planted flaws are listed with expected results | P1 | 7 Dec |
| B06 | Pipeline | Skill tests against the sample project | A broken skill fails the pipeline | P1 | 7 Dec |
| B07 | Skills | Write the `grc-iso27001` skill | It produces `compliance.md` with a status and evidence per control | P1 | 7 Dec |
| B08 | Infrastructure | Configure the VPS and k3s with Ansible | A fresh server is rebuilt from code | P1 | 7 Dec |
| B09 | Infrastructure | Cloudflare DNS and WAF with Terraform; origin accepts Cloudflare only | Direct access to the server IP is refused | P2 | 7 Dec |
| B10 | Pipeline | Package skills, generate the SBOM, sign releases | A release signature can be verified | P2 | 7 Dec |
| B11 | Application | Static skills catalog website | Skills can be browsed and downloaded | P1 | 14 Dec |
| B12 | Pipeline | Staging deployment, manual approval, production | Production changes only after approval | P1 | 14 Dec |
| B13 | Backup | Proxmox backup VM and WireGuard tunnel | Backups are pulled and encrypted | P2 | 14 Dec |
| B14 | Backup | Restore test | A restore from backup is demonstrated | P2 | 14 Dec |
| B15 | Platform | Vault and Kyverno | No static secret in the pipeline; unsigned images are refused | P2 | 14 Dec |
| B16 | Observability | Prometheus, Grafana, Loki | One dashboard shows cluster and pipeline health | P3 | 14 Dec |
| B17 | Delivery | End-to-end demo | A broken skill is blocked, then a fix is released | P1 | 19 Dec |
| B18 | Delivery | Report and defense slides | Results shown are measured on the real setup | P1 | 14 to 27 Dec |
