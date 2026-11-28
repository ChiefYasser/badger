# BADGER backlog

Priority: **P1** is needed for the demo and the defense, **P2** completes the architecture, **P3** is optional.
Weeks are relative and match the [project plan](diagrams/gantt.png).

| ID | Epic | Task | Done when | Priority | Weeks |
|---|---|---|---|---|---|
| B01 | Research | State of the art: SecDevOps and Policy-as-Code | Sources are cited and tools compared | P1 | 1-2 |
| B02 | Research | Study agent skills, ISO 27001 and CIS | Notes list what each skill can and cannot assess | P1 | 1-2 |
| B03 | Conception | Requirements and scope | Requirements and exclusions are written down | P1 | 2 |
| B04 | Conception | Architecture and threat model | Diagrams and threats include malicious skills and scanned code | P1 | 2-3 |
| B05 | Conception | Skill design and test strategy | Report formats and success measures are defined | P1 | 3 |
| B06 | Skills | Write the `security-audit` skill (`SKILL.md`, checklists, scanner scripts, template) | It produces `audit.md` with file, line, severity and fix | P1 | 3-4 |
| B07 | Skills | Write the `grc-iso27001` skill | It produces `compliance.md` with a status and evidence per control | P1 | 4-5 |
| B08 | Skills | Build the vulnerable sample project and skill tests | A broken skill fails the tests | P1 | 4-6 |
| B09 | Pipeline | Secret, code and dependency scans on every pull request | A planted secret blocks the merge | P1 | 3-4 |
| B10 | Pipeline | OPA rules for skills | A skill without a description, or one that runs remote code, is rejected | P1 | 3-4 |
| B11 | Pipeline | Package skills, generate the SBOM, sign releases | A release signature can be verified | P2 | 5-6 |
| B12 | Infrastructure | Configure the VPS and k3s with Ansible | A fresh server is rebuilt from code | P1 | 3-4 |
| B13 | Infrastructure | Cloudflare DNS and WAF with Terraform; origin accepts Cloudflare only | Direct access to the server IP is refused | P2 | 3-4 |
| B14 | Application | Static skills catalog website behind the Nginx ingress | Skills can be browsed and downloaded | P1 | 5-6 |
| B15 | Pipeline | Staging deployment, manual approval, production | Production changes only after approval | P1 | 5-6 |
| B16 | Backup | Proxmox backup VM and WireGuard tunnel | Backups are pulled and encrypted | P2 | 5-6 |
| B17 | Platform | Vault and Kyverno | No static secret in the pipeline; unsigned images are refused | P2 | 6-7 |
| B18 | Observability | Prometheus, Grafana, Loki | One dashboard shows cluster and pipeline health | P3 | 6-7 |
| B19 | Validation | End-to-end tests and security audit of BADGER | Detection results and false alarms are measured | P1 | 6-7 |
| B20 | Validation | Restore test and demo | A restore works; a broken skill is blocked, then fixed and released | P1 | 7-8 |
| B21 | Report | Write the report, chapter by chapter | Results shown are measured on the real setup | P1 | 1-8 |
| B22 | Report | Review and corrections | Supervisor comments are addressed | P1 | 7-8 |
| B23 | Defense | Slides and rehearsal | The demo runs within the allotted time | P1 | 7-8 |
