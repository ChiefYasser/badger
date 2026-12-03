# Ansible: k3s on the shared VPS

`k3s.yml` installs k3s next to the sites already running on the server.

- The host Nginx keeps ports 80 and 443: Traefik and the service load balancer are disabled.
- No public port is opened. The firewall only allows the cluster's internal networks.
- Memory is reserved for the system and the Docker application.
- Both websites and the running containers are checked before and after. If a first installation
  fails a check, k3s is stopped.

## Run it from Linux or WSL

```bash
sudo apt update && sudo apt install -y ansible            # includes community.general
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519                # only if you have no key yet
export BADGER_VPS_HOST=<server address>
ssh-copy-id badger@"$BADGER_VPS_HOST"

# Ansible ignores ansible.cfg in a world-writable folder, so copy the files out of /mnt/c.
rm -rf ~/badger-ansible && cp -r /mnt/c/Users/<you>/Desktop/pfa/infra/ansible ~/badger-ansible
cd ~/badger-ansible

ansible badger_vps -m ping
ansible-playbook k3s.yml -K --check --diff                # dry run, changes nothing
ansible-playbook k3s.yml -K                               # install
```

`-K` asks for the `badger` sudo password.

## Serve the website from k3s

`website.yml` starts the website in the cluster, checks it, then points the host Nginx at it. The
website runs from the container image the pipeline builds and signs (stage 6b), pinned by digest in
`files/website.yaml`. To release a new version, put the new digest there and the commit it was built
from in `website_version` in `website.yml`. The previous Nginx file is restored if a check fails, and
`quarawain.com` is never edited.

```bash
ansible-playbook website.yml -K --check --diff    # dry run
ansible-playbook website.yml -K                   # switch
```

To go back by hand, on the server:

```bash
sudo cp /var/backups/zz-badger.before-k3s /etc/nginx/sites-available/zz-badger
sudo nginx -t && sudo systemctl reload nginx
```

## Only signed images (Kyverno)

`kyverno.yml` installs Kyverno 1.20 (checksum checked) and two policies (`ValidatingPolicy`, `ImageValidatingPolicy`) for the `badger`
namespace: only `ghcr.io/chiefyasser/badger-site`, pinned by digest and signed with the Cosign key in
`files/cosign.pub`, may run. The policy is applied in Audit mode first, then switched to Deny (enforced) and
tested both ways. If a test fails the policy goes back to Audit. Only the admission controller runs,
to save memory on the shared server.

```bash
ansible-playbook kyverno.yml -K --check --diff    # dry run
ansible-playbook kyverno.yml -K                   # install
```

`files/cosign.pub` must stay identical to `deploy/cosign.pub`.

## Automatic releases

`release.yml` lets the pipeline (stage 7) roll out each new signed image. It installs
`/usr/local/sbin/badger-release` (accepts only `sha256:<64 hex>`, updates the Deployment, rolls back if
the pod is not ready), `/usr/local/sbin/badger-ci-gate` (the forced command of the `badger-ci` key: rrsync
or `badger-release <digest>`, nothing else) and `/etc/sudoers.d/badger-release`. The key itself is unchanged.

```bash
ansible-playbook release.yml -K --check --diff    # dry run
ansible-playbook release.yml -K                   # install
```

After this, do not re-run `website.yml` to release: it would put back the digest pinned in `files/website.yaml`.

## Remove k3s

On the server: `sudo /usr/local/bin/k3s-uninstall.sh`
