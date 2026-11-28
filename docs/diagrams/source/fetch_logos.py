"""Download the tool logos used by the diagrams into ../logos. Existing files are kept."""
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "logos"
I = "https://api.iconify.design"
D = "https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg"
S = "https://cdn.jsdelivr.net/npm/simple-icons@latest/icons"
C = "https://raw.githubusercontent.com/cncf/artwork/main/projects"

LOGOS = {
    "github": [f"{I}/logos/github-icon.svg"],
    "githubactions": [f"{I}/logos/github-actions.svg", f"{I}/devicon/githubactions.svg"],
    "gitleaks": [f"{D}/gitleaks.svg", f"{S}/gitleaks.svg"],
    "semgrep": [f"{D}/semgrep.svg", f"{S}/semgrep.svg"],
    "trivy": [f"{I}/logos/trivy.svg", f"{D}/trivy.svg", f"{S}/trivy.svg"],
    "opa": [f"{C}/open-policy-agent/icon/color/open-policy-agent-icon-color.svg", f"{C}/opa/icon/color/opa-icon-color.svg", f"{S}/openpolicyagent.svg"],
    "syft": [f"{D}/syft.svg", f"{S}/anchore.svg"],
    "sigstore": [f"{C}/sigstore/icon/color/sigstore-icon-color.svg", f"{S}/sigstore.svg"],
    "kubernetes": [f"{I}/logos/kubernetes.svg"],
    "k3s": [f"{I}/logos/k3s.svg", f"{C}/k3s/icon/color/k3s-icon-color.svg"],
    "cloudflare": [f"{I}/logos/cloudflare-icon.svg"],
    "ubuntu": [f"{I}/logos/ubuntu.svg"],
    "nginx": [f"{I}/logos/nginx.svg", f"{I}/devicon/nginx.svg"],
    "vault": [f"{I}/logos/vault-icon.svg"],
    "kyverno": [f"{C}/kyverno/icon/color/kyverno-icon-color.svg", f"{D}/kyverno.svg"],
    "prometheus": [f"{I}/logos/prometheus.svg"],
    "grafana": [f"{I}/logos/grafana.svg"],
    "loki": [f"{D}/loki.svg", f"{D}/grafana-loki.svg"],
    "proxmox": [f"{D}/proxmox.svg", f"{S}/proxmox.svg"],
    "wireguard": [f"{I}/logos/wireguard.svg", f"{D}/wireguard.svg"],
    "terraform": [f"{I}/logos/terraform-icon.svg"],
    "ansible": [f"{I}/logos/ansible.svg"],
}


# Projects without an SVG in the sources above: official GitHub organisation avatar (PNG).
AVATARS = {"gitleaks": "gitleaks", "semgrep": "semgrep", "opa": "open-policy-agent", "syft": "anchore", "sigstore": "sigstore"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, urls in LOGOS.items():
        target = OUT / f"{name}.svg"
        if target.exists():
            continue
        for url in urls:
            try:
                request = urllib.request.Request(url, headers={"User-Agent": "diagram-builder"})
                # Fixed https addresses defined above, no user input.
                # nosemgrep: python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected
                data = urllib.request.urlopen(request, timeout=20).read()
            except OSError:
                continue
            if b"<svg" in data:
                target.write_bytes(data)
                print(f"{name} <- {url}")
                break
        else:
            if name not in AVATARS:
                print(f"MISSING {name}")
    for name, org in AVATARS.items():
        target = OUT / f"{name}.png"
        if target.exists() or (OUT / f"{name}.svg").exists():
            continue
        request = urllib.request.Request(f"https://github.com/{org}.png?size=200", headers={"User-Agent": "diagram-builder"})
        # Fixed https addresses defined above, no user input.
        # nosemgrep: python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected
        data = urllib.request.urlopen(request, timeout=20).read()
        if data.startswith((bytes.fromhex("89504e47"), bytes.fromhex("ffd8ff"))):
            target.write_bytes(data)
            print(f"{name} <- github.com/{org}")
        else:
            print(f"MISSING {name}")


if __name__ == "__main__":
    main()
