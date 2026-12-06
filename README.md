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
| `/badger-audit` | Reads a codebase, runs the scanners that are installed, explains and ranks the findings | `audit.md` |
| `/badger-iso27001` | Maps repository evidence (and `audit.md`) to ISO/IEC 27001:2022 Annex A controls: a gap assessment, not a certification | `compliance.md` |

Both skills are free and open source under the [MIT License](LICENSE).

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

## Protecting the server before infrastructure changes

The VPS also hosts another application. Before installing k3s, we secured a way back in case a change breaks it.

### 6. Create a snapshot

A snapshot freezes the complete state of the server at one moment, so it can be rolled back from the LWS panel. This is the creation of the checkpoint.

![Creating a snapshot in the LWS panel](docs/screenshots/06-lws-snapshot.png)

### 7. Check the server backups

The LWS panel lists the available disk backups that can be restored. The most recent one shown is from 1 December 2026.

![Available server backups in the LWS panel](docs/screenshots/07-lws-backups.png)

Restoring a snapshot or a backup returns the whole server, including the other application's data, to that moment.

## Configuring the server with Ansible

We run Ansible from **WSL** on our own machine. The playbooks and their safety checks are in [infra/ansible/](infra/ansible/).

### 8. Install Ansible in WSL and give it access to the server

```bash
sudo apt update && sudo apt install -y ansible
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519
export BADGER_VPS_HOST=<server address>
ssh-copy-id badger@$BADGER_VPS_HOST
```

![Installing Ansible in WSL](docs/screenshots/08-ansible-install.png)

### 9. Test the connection

The server address is not committed. Set it in each new shell, then copy the files out of the Windows folder (Ansible ignores a configuration file in a folder that everyone can write to) and test the connection:

```bash
export BADGER_VPS_HOST=<server address>
rm -rf ~/badger-ansible && cp -r /mnt/c/Users/DELL/Desktop/pfa/infra/ansible ~/badger-ansible
cd ~/badger-ansible
ansible badger_vps -m ping
```

Result on 1 December 2026, with Ansible core 2.19:

```
vps | SUCCESS => {
    "changed": false,
    "ping": "pong"
}
```

![Ansible reaching the VPS](docs/screenshots/09-ansible-ping.png)

### 10. Dry run of the k3s installation

A dry run changes nothing on the server. `-K` asks for the sudo password.

```bash
ansible-playbook k3s.yml -K --check --diff
```

This capture shows the beginning of the run: the system checks passed and the network checks started.

![Beginning of the k3s dry run](docs/screenshots/10-ansible-dry-run.png)

The full dry run ended with `failed=0` and `unreachable=0`.

### 11. Install k3s

```bash
ansible-playbook k3s.yml -K 2>&1 | tee ~/k3s-install.log
```

End of the run on 1 December 2026:

```
TASK [Show the result]
ok: [vps] => {
    "msg": "k3s v1.37.2+k3s1 is ready. Websites and containers are unchanged."
}

PLAY RECAP
vps : ok=19  changed=6  unreachable=0  failed=0  skipped=1  rescued=0  ignored=0
```

### 12. Check the server

```bash
sudo k3s kubectl get nodes
sudo k3s kubectl get pods -A
free -h
sudo docker ps --format 'table {{.Names}}	{{.Status}}'
```

The node is `Ready`, the system pods are `Running` (one is a one-time job, shown as `Completed`), and 4.0 GB of memory is still available.

![k3s node, system pods and memory on the VPS](docs/screenshots/11-k3s-server-check.png)

The four containers of the other application stayed up:

```
NAMES                  STATUS
quarawain-frontend-1   Up 3 days
quarawain-backend-1    Up 3 days (healthy)
quarawain-postgres-1   Up 5 days (healthy)
quarawain-redis-1      Up 5 days (healthy)
```

Checked from outside the server: both websites answered `200`, and the cluster ports 6443 and 10250 were not reachable.

## Running the website in k3s

The website is now served from the cluster. The host Nginx keeps ports 80 and 443 and forwards only `badger.snmi.sarl` to an internal cluster address, so no new public port is opened and the other application's configuration is never edited. [website.yml](infra/ansible/website.yml) does the work; the Kubernetes objects are in [files/website.yaml](infra/ansible/files/website.yaml).

### 13. Dry run

```bash
ansible-playbook website.yml -K --check --diff
```

It changed nothing and ended with `failed=0`. The only difference shown for Nginx was the switch from serving files to `proxy_pass http://10.43.100.80`.

### 14. Switch the website to k3s

```bash
ansible-playbook website.yml -K 2>&1 | tee ~/website-switch.log
```

```
TASK [Show the result]
ok: [vps] => {
    "msg": "badger.snmi.sarl is served by k3s (version a7df123b7d67599f4c1d5107ef2638bd3339ebf6). quarawain.com answers 200."
}

PLAY RECAP
vps : ok=15  changed=5  unreachable=0  failed=0  skipped=0  rescued=0  ignored=0
```

The playbook starts the pod first, checks that it serves the published version, and only then switches Nginx. If a check fails after the switch, the previous Nginx configuration is restored automatically.

### 15. Check from outside

Every response from the website now carries `X-Served-By: badger-k3s`, set by the web server running in the cluster. On 2 December 2026 the page and its files all answered `200` with that header, the other application answered `200`, and ports 6443 and 10250 were not reachable from the internet.

### Known limits

- The pod mounts the folder the pipeline publishes to (`/var/www/badger`) read-only. This is a transition: the next step is for the pipeline to build and sign a container image.
- The web server runs as a non-root user with a read-only filesystem, no privileges, memory and CPU limits, and a network policy that forbids any outgoing connection.


## Managing Cloudflare with Terraform

### 16. Create a limited API token

Terraform needs a token to talk to Cloudflare. The token is created in **My Profile → API tokens → Create custom token**, with these limits:

- Scope: the single zone `snmi.sarl`, never all zones or any account policy.
- Permissions: Zone read, DNS, Zone Settings, Firewall Services and Zone WAF.
- Expiration: 90 days.

![Cloudflare token summary](docs/screenshots/12-cloudflare-token.png)

The token is never written in a file or in the repository. It is typed into the WSL terminal and kept in an environment variable for that session only.

### 17. Initialise Terraform and read the plan

Terraform 1.12.2 is installed in WSL from the official release, after checking its SHA-256 checksum. The Cloudflare provider is pinned to v5.29.0 by the lock file.

```bash
cd ~/badger-terraform
terraform init
terraform plan
```

![Terraform init and the first reads](docs/screenshots/13-terraform-init.png)

The plan reads the zone and the `badger` DNS record, which is a proxied `A` record, and changes nothing yet:

```
Plan: 5 to add, 0 to change, 0 to destroy.
```

The five additions are four zone settings (SSL mode Full strict, minimum TLS 1.2, TLS 1.3, always HTTPS) and one WAF ruleset with two rules that only apply to `badger.snmi.sarl`. Nothing existing is changed or destroyed.

### 18. Apply the policies and check them

```bash
terraform plan -out=tfplan
terraform apply tfplan
```

```
Apply complete! Resources: 5 added, 0 changed, 0 destroyed.
```

The plan is saved first, so `apply` runs exactly what was reviewed. Checks from outside right after:

| Request | Answer | Meaning |
|---|---|---|
| `GET https://badger.snmi.sarl/` | 200 | the website still works |
| `POST https://badger.snmi.sarl/` | 403 | blocked by the WAF: read-only methods |
| `GET https://badger.snmi.sarl/.env` | 403 | blocked by the WAF: probes for secrets |
| `GET https://quarawain.com/` | 200 | the other application is untouched |

The Terraform state stays on the administrator's machine and is never committed.

### 19. Keep the policies from being weakened

`policies/cloudflare.rego` is checked in the pipeline (stage 3) against the Terraform code. The build fails if SSL mode is not `strict`, if the minimum TLS version is below 1.2, if HTTPS is not forced, or if a WAF rule skips protection or does not name the host it applies to. Tests for these rules run in the same stage, and a weakened setting was confirmed to fail the check.

## Signing the website image

### 20. Build and sign a container image in the pipeline

Stage 6b of the pipeline turns the website into a container image, pushes it to the GitHub registry (`ghcr.io/chiefyasser/badger-site`) and signs it with Cosign. The image holds only the public website files and runs as a non-root user.

**The key pair.** It was created once, on an administrator's machine and outside the repository:

```bash
docker run --rm -it -v "${PWD}:/k" -w /k ghcr.io/sigstore/cosign/cosign:v2.5.3 generate-key-pair
```

| File | Where it lives |
|---|---|
| `cosign.key` (private) | only in the GitHub secret `COSIGN_PRIVATE_KEY`, with its password in `COSIGN_PASSWORD`. Never committed. |
| `cosign.pub` (public) | in the repository at `deploy/cosign.pub`, so anyone can verify. |

**What stage 6b does**

1. Builds the image from `deploy/Dockerfile`. The commit SHA is written into `version.txt`.
2. Pushes it to the registry and records its digest, the exact fingerprint of the image.
3. Signs that digest with the private key.
4. Verifies the signature again with the public key. If this fails, the pipeline stops.

![All seven stages green, including 6b which builds and signs the image](docs/screenshots/14-pipeline-image-stage.png)

The signed image of the commit that documents this step was checked from outside the pipeline with the public key. Cosign confirmed that the claims were validated and that the signature matches `deploy/cosign.pub`:

```
ghcr.io/chiefyasser/badger-site@sha256:c647de8a004558ea62f47dcc00cd30939c67d59d004804631e377514ad53e429
```

Signing uses a key pair and does not upload anything to the public Sigstore log (`--tlog-upload=false`), because a keyless signature would publish the name of this private repository.

**Verify an image by hand**, with the digest shown in the summary of the pipeline run:

```bash
docker run --rm -v "$PWD/deploy:/k:ro" ghcr.io/sigstore/cosign/cosign:v2.5.3 \
  verify --key /k/cosign.pub --insecure-ignore-tlog=true \
  ghcr.io/chiefyasser/badger-site@sha256:<digest>
```

The result lists the signature that matched. The next steps use this signature: the cluster pulls the image by its digest, and Kyverno refuses any image that was not signed with this key.

### 21. Run the website from the signed image

The website pod now runs the signed image, pinned by its digest in `infra/ansible/files/website.yaml`. The folder that was mounted from the server is gone, so no file on the server can change what the cluster serves.

```bash
ansible-playbook website.yml -K --check --diff    # dry run: only the manifest changes
ansible-playbook website.yml -K
```

```
TASK [Show the result]
ok: [vps] => {
    "msg": "badger.snmi.sarl is served by k3s (version 4cec306166dbefa0d4fa53fd306836aeed8bb00e). quarawain.com answers 200."
}

PLAY RECAP
vps : ok=13  changed=2  unreachable=0  failed=0  skipped=1  rescued=0  ignored=0
```

The playbook starts the new pod, checks that it serves the expected version, and only then touches Nginx. The old pod keeps serving until the new one is ready, so visitors see no interruption. After the switch, every file of the site answers `200` with `X-Served-By: badger-k3s`, the other application answers `200`, and a `POST` is still blocked by the WAF with `403`.

**Releases are now automatic** (step 24): this playbook is only needed for the first setup.

## Only signed images may run

### 22. Install Kyverno and refuse unsigned images

Kyverno is the guard at the cluster's door. It is installed from a pinned release (1.20.0, checksum checked) with only the admission controller running, to save memory on the shared server. Two policies protect the `badger` namespace:

| Policy | Rule |
|---|---|
| `badger-only-our-image` (`ValidatingPolicy`) | only `ghcr.io/chiefyasser/badger-site`, pinned by digest, may run |
| `badger-signed-images` (`ImageValidatingPolicy`) | that image must be signed with the key of `deploy/cosign.pub` |

```bash
ansible-playbook kyverno.yml -K
```

The playbook applies the policies in Audit mode first and checks that the real website image passes. It then switches to Deny and tests both ways: an unsigned image must be refused and the signed one accepted. If a test fails, the policies go back to Audit. The unsigned `nginx` image was refused:

```
Error from server: admission webhook "vpol.validate.kyverno.svc-fail" denied the request:
Policy badger-only-our-image failed: Only ghcr.io/chiefyasser/badger-site, pinned by digest,
may run in this namespace.

PLAY RECAP
vps : ok=21  changed=6  unreachable=0  failed=0  skipped=0  rescued=0  ignored=0
```

Both websites kept answering `200` before and after.

**Notes.** Kyverno 1.20 only accepts the CEL policy types, so the older `ClusterPolicy` format was replaced (the first attempt was refused, and the rollback left the cluster as it was). The background, cleanup and reports controllers are switched off, so policy reports are not produced.

## The skills

### 23. The `/badger-audit` skill

The first BADGER skill is a Claude Code skill: you type **`/badger-audit`** and the agent audits the project. There is no script to run and nothing to configure. The skill is three plain files in `.claude/skills/badger-audit/`:

| File | Role |
|---|---|
| `SKILL.md` | makes the `/badger-audit` command and lists the steps: map the project, run the scanners that are installed, review the code, rank the findings, write `audit.md`, sum up in the chat |
| `checklist.md` | what to look for (secrets, vulnerable dependencies, injections, cryptography, access control, Docker, Kubernetes and CI configuration) and the CRITICAL / HIGH / MEDIUM / LOW scale |
| `template.md` | the exact layout of `audit.md`: summary, each finding with its `file:line`, why it matters and a fix as a diff, then what was and was not covered |

The rules the agent follows: it never runs or changes the audited code (`audit.md` is the only file it writes), it never prints a secret in full, it opens each cited line to confirm a finding before reporting it, and it never claims that a project is secure. If Gitleaks, Semgrep or Trivy are installed it runs them and checks their results in the code; if not, it audits by reading the code and says so in the report.

**Use it.** Inside this repository the skill is already there: open Claude Code and type `/badger-audit` (or `/badger-audit some/folder`).

**Install it anywhere.** The skill is downloaded from this GitHub repository as a zip, [`downloads/badger-audit.zip`](downloads/badger-audit.zip). The website shows these commands with a download button:

```bash
# macOS, Linux, WSL
mkdir -p ~/.claude/skills
curl -fsSL -o /tmp/badger-audit.zip https://github.com/ChiefYasser/badger/raw/main/downloads/badger-audit.zip
unzip -o /tmp/badger-audit.zip -d ~/.claude/skills
```

```powershell
# Windows PowerShell
$zip = "$env:TEMP\badger-audit.zip"
Invoke-WebRequest https://github.com/ChiefYasser/badger/raw/main/downloads/badger-audit.zip -OutFile $zip
Expand-Archive $zip "$HOME\.claude\skills" -Force
```

**The zip never goes stale.** `python deploy/build_skill_zip.py` rebuilds the zips the same way every time (sorted files, fixed dates), and stage 4 runs it with `--check`, which fails the build if a zip no longer matches its skill folder. Each zip also carries the MIT `LICENSE`.

**Checksum-verified install.** The website shows the SHA-256 of each zip and the size of each file in it, and its install commands check the hash before unpacking (`shasum -a 256 -c` on macOS/Linux, `Get-FileHash` on Windows): a zip changed in transit is not installed. Building the zips writes these values into the page, and `--check` fails the pipeline if the page and the zips disagree. The honeypots in the install section are a small joke with a true message: each one stands for a path bots really request (`/.env`, `/.git/config`, `/wp-admin`), and clicking it says what the Cloudflare WAF answers (403).

## Automatic releases

### 24. The pipeline rolls out every signed image

Before this step a new website version needed a manual Ansible run. Now every green run on `main` puts its own signed image live:

1. Stage 6b builds the image, signs it with Cosign and passes its digest to stage 7.
2. Stage 7 connects as `badger-ci` and sends one command: `badger-release sha256:<digest>`.
3. On the server, `badger-release` checks that the argument is a digest (`sha256:` and 64 hex characters, nothing else) and updates the website Deployment. If the new pod does not become ready, it rolls back.
4. Kyverno checks the image signature at admission, so an image not signed with our key is refused.
5. Stage 7 waits until the live site serves the new commit from the cluster (`version.txt` and the `X-Served-By: badger-k3s` header).

**Least privilege.** The `badger-ci` key stays forced to a single command, `badger-ci-gate`. That gate allows two things only: the `rrsync` upload it had before, and `badger-release <digest>`. Its sudo right covers that one script and nothing else. The key and the GitHub secrets are unchanged. So even a stolen CI key could only run an image that we signed.

Installed once with Ansible (`infra/ansible/release.yml`). The playbook also checks that a malformed digest is refused and that `badger-ci` has no other root right:

```bash
ansible-playbook release.yml -K --check --diff    # dry run
ansible-playbook release.yml -K
```

The release script was tested before installing, in a container with fake `k3s` and `sudo`. Inputs such as `sha256:x; reboot`, `<digest>;id`, `$(id)` and upper-case hex are refused with exit code 2. Any other command goes to `rrsync` as before, a digest already running changes nothing, and a new digest updates the Deployment.

### 25. The `/badger-iso27001` skill

The second skill is built like the first: three plain files in `.claude/skills/badger-iso27001/`, started by typing **`/badger-iso27001`**. It writes `compliance.md`, a gap assessment of the repository against ISO/IEC 27001:2022 Annex A.

| File | Role |
|---|---|
| `SKILL.md` | makes the `/badger-iso27001` command, the rules and the steps: map the project, reuse `audit.md` if `/badger-audit` already ran, assess each control, write `compliance.md` |
| `controls.md` | the Annex A controls a repository can give evidence for (10 organisational, 21 technological), with the evidence to look for, and the controls that are never assessable from code |
| `template.md` | the exact layout of `compliance.md`: summary by status, each control with its evidence, what is missing and the next step |

Each control gets one status: **COVERED** (clear evidence, cited as `file:line`), **PARTIAL** (part of the control is missing, and the report says which), **MISSING** (the control applies and there is no evidence) or **NOT ASSESSABLE** (a repository cannot prove it: people controls 6.1 to 6.8, physical controls 7.1 to 7.14, and organisational controls that need signed documents or interviews).

The honest limits are part of the skill. It never writes that a project is compliant or certified, because only an accredited body can certify an organisation's ISMS, not a repository. A document that only states an intention, such as a training plan, is cited as a lead but does not make a control COVERED.

Install it from the website or with the same commands as step 23, using `badger-iso27001.zip`:

```bash
mkdir -p ~/.claude/skills
curl -fsSL -o /tmp/badger-iso27001.zip https://github.com/ChiefYasser/badger/raw/main/downloads/badger-iso27001.zip
unzip -o /tmp/badger-iso27001.zip -d ~/.claude/skills
```

## Testing the running system

The pipeline tests the code (Gitleaks, Semgrep, Trivy, OPA) and the finished image (step 27). What the pipeline does not do is attack the running site, so this was done by hand, twice: once from outside with no knowledge of the system (black box, step 26) and once with access to the image and the code (white box, step 27). It is manual dynamic testing, done once on 6 December 2026. It is not a DAST step that runs on every release.

### 26. Black-box test through Cloudflare

Scope: `https://badger.snmi.sarl/` only. The other application on the server was not touched, and the server itself was not scanned. Seven tools were used:

![Tools used for the black-box test: Nuclei, OWASP ZAP, httpx, Katana, ffuf, WhatWeb and testssl.sh](docs/screenshots/15-pentest-tools.png)

| Tool | Used for |
|---|---|
| httpx, WhatWeb | what answers: status, headers, technologies |
| Katana | mapping the pages and files reachable from the home page |
| ffuf | guessing paths: `.env`, `.git/*`, `phpmyadmin`, `wp-admin` |
| Nuclei, OWASP ZAP | known vulnerabilities and web misconfigurations |
| testssl.sh | TLS: protocols, ciphers, certificate |

Two reports were produced, both in French: an [executive summary](docs/pentest/black-box-executive-summary.pdf) (26 findings) and a [technical report](docs/pentest/black-box-technical-report.pdf) (38 findings). The 12 extra findings in the technical report all come from testssl.sh. Both are drafts and the tool's own severities are kept as it wrote them.

| Severity | Executive | Technical |
|---|---|---|
| CRITICAL | 1 | 1 |
| HIGH | 5 | 5 |
| MEDIUM | 0 | 5 |
| LOW | 13 | 20 |
| INFO | 7 | 7 |

**The CRITICAL and the 5 HIGH are not real exposures.** They are `/.env` and five `/.git/*` paths, and ffuf rated them by their names. Every one answered `403` with exactly the same body, 4911 bytes and 661 words. That body is the Cloudflare block page, so the WAF rule `badger-waf` stopped the request at the edge and no file was served:

![The Cloudflare block page returned for the probes](docs/screenshots/16-cloudflare-block-page.png)

The 13 other `403` results (`.gitignore`, `.gitconfig`, `phpmyadmin`, `wp-admin` and similar) are the same block page. As a second check, the website image itself answers `404` for `/.env` and `/.git/config`, so there is nothing behind the WAF to find. The INFO findings are the site's own public files (`index.html`, `assets`), two answers that Cloudflare itself serves (`robots.txt` and `/.well-known/http-opportunistic`, which are not files of this repository) and the technologies seen (Cloudflare, HTTP/3).

What is left is TLS configuration, and it all belongs to the Cloudflare edge:

| Finding | Verdict |
|---|---|
| HSTS not offered | **Real, to do.** Add it in Cloudflare. It is not set yet, and it must not apply to the other application on the same domain without checking. |
| Legacy CBC ciphers (LUCKY13) and an obsolete cipher list offered | Real but low. Minimum TLS is already 1.2 (step 18). The cipher list can be restricted in Cloudflare. |
| BREACH, compression detected | Not exploitable here. It needs a secret or token reflected in the page, and this site is static. Accepted. |
| Certificate expires 2027-01-20 (44 days) | Cloudflare renews edge certificates itself. Nothing to do, but worth checking again before that date. |
| `Server: cloudflare` header, no post-quantum key exchange, wildcard certificate, QUIC not tested | Informational. |

**Limit of this test.** Every request went through Cloudflare, and Cloudflare blocks most of what a scanner sends. The test therefore shows that the edge holds. It does not show that the server behind it is secure, which is why the white-box test follows.

### 27. White-box test and the nginx patch

The white-box test looked at what the pipeline builds, not at the website from outside: the Dockerfile and a Trivy scan of the finished image. It found two problems.

| | Image before | Image after |
|---|---|---|
| Base | `nginx-unprivileged:1.29-alpine` | Alpine 3.24 with the Alpine nginx package |
| nginx | 1.29.8 | **1.30.8** |
| Fixable HIGH and CRITICAL findings | 71 (1 CRITICAL in `brotli-libs`, 70 HIGH in `curl`, `libexpat`, `libxml2`, `openssl`, `pcre2` and others) | **0** |

**CVE-2026-123007 (CRITICAL)** affects nginx 1.30.6 and is fixed in 1.30.7. Four CRITICAL and two HIGH nginx findings share that fix (CVE-2026-113425, 118899, 121810, 123007, 123633 and 123634). The first fix attempt was to move to the Docker Hub image `nginx-unprivileged:1.30.6-alpine`, but that tag is the stable one and still contains the vulnerable version. Docker Hub has no 1.30.7 or 1.30.8 tag of that image. Alpine's own repository does have **nginx 1.30.8**, so the image is now built directly on Alpine.

What changed, in [deploy/Dockerfile](deploy/Dockerfile):

- The base is `alpine:3.24`, pinned by digest, with `apk upgrade` and `apk add "nginx>=1.30.8"`. If the patched version is not available, the build fails. It never falls back to a vulnerable one.
- The main nginx configuration is written in the Dockerfile. All temporary files and the PID file go to `/tmp`, and the logs go to the console, so the container runs with a read-only filesystem. The site configuration, [deploy/nginx.conf](deploy/nginx.conf), is unchanged.
- The container still runs as user 101 on port 8080, as the cluster's security settings require (step 21).

The new image was tested the way the cluster runs it: non-root user, read-only root filesystem, no capabilities and no privilege escalation. The home page, style, scripts, the video and the images answered `200`, `.env` and `.git/config` answered `404`, and Trivy found nothing to fix.

Two steps were added to stage 6b so that this cannot silently come back:

1. **Scan the image with Trivy before it is pushed or signed.** The stage fails on any fixable HIGH or CRITICAL finding, so a vulnerable image is never signed and Kyverno never has a signed one to admit.
2. **Start the image the way the cluster does** and check the home page and the published version.

The temporary Nginx used to check the release in stage 6 now also runs `nginx:1.30.8-alpine`.

One side effect to know about: because the image is scanned at every release, a new fixable vulnerability published in Alpine can stop a release until the next build picks up the fix. This is on purpose.

## The backup node (Proxmox)

### 28. Proxmox on the old laptop

The off-site backup runs on Proxmox VE 9.1.1, installed on an old laptop at home, behind a home router. It is built by hand and is not managed by Terraform or Ansible yet. It is not connected to the VPS: the WireGuard tunnel and the encrypted backups shown in the architecture are still to be done.

![Proxmox running on the old laptop](docs/screenshots/20-proxmox-old-laptop.png)

What exists and works:

- A node called `pve` with two virtual machines, `100 (Ubuntu-Server)` and `101 (Ubuntu-V2)`. VM 100 has 2 CPUs, 2 GiB of memory and a 25 GiB disk.

![The virtual machine Ubuntu-Server on the node pve](docs/screenshots/17-proxmox-vm-100.png)

- A snapshot called `Stable-State` on VM 101, so the machine can be rolled back to a known good state.

![The Stable-State snapshot of VM 101](docs/screenshots/18-proxmox-snapshot.png)

- A scheduled backup job for all machines on the `local` storage, running every 30 minutes.

![The scheduled backup job in Proxmox](docs/screenshots/19-proxmox-backup-job.png)

The screenshots were taken on 12 January 2026.
