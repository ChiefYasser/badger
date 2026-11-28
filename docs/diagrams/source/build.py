"""Render the BADGER diagrams to ../*.png (3200x1800) with Chrome or Edge in headless mode.

Usage: python docs/diagrams/source/build.py
"""
import base64
import os
import subprocess
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent
LOGOS = OUT / "logos"
W, H = 1600, 900
NAVY, GREY, RED = "#14304f", "#5b6b7f", "#c0392b"
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def text(x, y, value, size=18, weight=400, color=NAVY, anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}">{value}</text>')


def box(x, y, w, h, fill="#ffffff", stroke="#c5d0de", radius=12, width=1.6):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')


def logo(name, x, y, size):
    path = next(p for p in (LOGOS / f"{name}.svg", LOGOS / f"{name}.png") if p.exists())
    mime = "image/svg+xml" if path.suffix == ".svg" else "image/png"
    data = base64.b64encode(path.read_bytes()).decode()
    return (f'<image href="data:{mime};base64,{data}" x="{x}" y="{y}" width="{size}" height="{size}" '
            f'preserveAspectRatio="xMidYMid meet"/>')


def arrow(points, color=NAVY, dashed=False, width=2.6):
    dash = ' stroke-dasharray="10 7"' if dashed else ""
    head = "red" if color == RED else "navy"
    path = " ".join(f"{x},{y}" for x, y in points)
    return (f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="{width}"{dash} '
            f'marker-end="url(#{head})"/>')


def title(main, sub):
    return text(W / 2, 48, main, 34, 700) + text(W / 2, 78, sub, 17, 400, GREY)


def pipeline():
    s = [title("BADGER - SecDevOps Pipeline for Agent Skills", "Every change to a skill is scanned, tested, signed and approved before release")]
    s += [box(570, 104, 460, 62, "#eef4ff", "#9dbbe8"), logo("githubactions", 592, 114, 42),
          text(820, 143, "Orchestrated by GitHub Actions", 20, 600)]
    s.append(box(40, 195, 1520, 295, "#f8fafc", "#dbe3ee", 18))
    s.append(text(64, 224, "Verify", 17, 700, GREY, "start"))
    s.append(box(40, 575, 1520, 285, "#f8fafc", "#dbe3ee", 18))
    s.append(text(64, 604, "Release", 17, 700, GREY, "start"))

    def step(x, y, w, number, logos, lines):
        out = [box(x, y, w, 190)]
        out.append(f'<circle cx="{x + 26}" cy="{y + 26}" r="15" fill="{NAVY}"/>' + text(x + 26, y + 32, number, 16, 700, "#fff"))
        size, gap = 66, 22
        start = x + (w - len(logos) * size - (len(logos) - 1) * gap) / 2
        for i, name in enumerate(logos):
            out.append(logo(name, start + i * (size + gap), y + 34, size) if name in ICONS else glyph(name, start + i * (size + gap), y + 34))
        for i, line in enumerate(lines):
            out.append(text(x + w / 2, y + 134 + i * 25, line, 18, 700 if i == 0 else 400, NAVY if i == 0 else GREY))
        return "".join(out)

    top = [(["github"], ["Developer Push"]), (["gitleaks"], ["Secret Scan", "Gitleaks"]),
           (["semgrep", "trivy"], ["Code and Dependencies", "Semgrep, Trivy"]),
           (["opa"], ["Policy-as-Code", "OPA / Conftest"]), (["flask"], ["Skill Tests", "Vulnerable sample project"])]
    for i, (logos, lines) in enumerate(top):
        x = 62 + i * 303
        s.append(step(x, 240, 248, i + 1, logos, lines))
        if i < 4:
            s.append(arrow([(x + 250, 335), (x + 299, 335)]))
    bottom = [(["syft", "sigstore"], ["Package and Sign", "SBOM: Syft, Cosign"]),
              (["kubernetes"], ["Staging", "Deploy the catalog"]),
              (["check"], ["Manual Approval", "Human decision"]),
              (["rocket"], ["Production", "Published release"])]
    for i, (logos, lines) in enumerate(bottom):
        x = 82 + i * 382
        s.append(step(x, 625, 290, i + 6, logos, lines))
        if i < 3:
            s.append(arrow([(x + 292, 720), (x + 378, 720)]))
    s.append(arrow([(1398, 430), (1398, 532), (227, 532), (227, 621)]))
    s.append(f'<line x1="365" y1="452" x2="1500" y2="452" stroke="{RED}" stroke-width="3" stroke-dasharray="10 7"/>')
    s.append(text(932, 478, "Any failure blocks the release", 18, 700, RED))
    return "".join(s)


ICONS = {"github", "gitleaks", "semgrep", "trivy", "opa", "syft", "sigstore", "kubernetes"}


def glyph(kind, x, y):
    """Simple drawn icons for steps that are not a tool."""
    base = f'<g transform="translate({x},{y})" fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">'
    shapes = {
        "flask": '<path d="M24 8h18M27 8v18L13 52a6 6 0 0 0 5 9h30a6 6 0 0 0 5-9L39 26V8" stroke="#14304f"/><path d="M20 45h26" stroke="#2e86de"/>',
        "check": '<circle cx="33" cy="33" r="29" stroke="#1e8e5a"/><path d="M20 34l9 9 18-19" stroke="#1e8e5a" stroke-width="6"/>',
        "rocket": '<path d="M33 5c13 9 16 25 10 40H23C17 30 20 14 33 5z" stroke="#14304f"/><circle cx="33" cy="25" r="6" stroke="#2e86de"/><path d="M23 35L12 47v10l12-8M43 35l11 12v10l-12-8M28 53l5 10 5-10" stroke="#14304f"/>',
    }
    return base + shapes[kind] + "</g>"


def infrastructure():
    s = [title("BADGER - Infrastructure Architecture", "Cloudflare edge, k3s on a cloud VPS, on-premises backups on Proxmox")]

    # edge
    s += [box(270, 112, 300, 88), '<g fill="#14304f"><circle cx="322" cy="142" r="12"/><path d="M300 178c0-30 44-30 44 0z"/></g>',
          text(452, 162, "Users and Developers", 19, 700)]
    s.append(arrow([(572, 156), (636, 156)]))
    s.append(text(605, 142, "HTTPS", 14, 700, GREY))
    s += [box(640, 112, 320, 88, "#fff8ef", "#f4b26a"), logo("cloudflare", 660, 125, 62),
          text(838, 151, "Cloudflare", 22, 700), text(838, 178, "DNS, CDN, WAF", 16, 400, GREY)]

    # VPS and cluster
    s += [box(270, 245, 1060, 420, "#f6f8fb", "#7f97b5", 18, 2), logo("ubuntu", 292, 257, 38),
          text(344, 283, "LWS VPS - Ubuntu Server", 22, 700, NAVY, "start")]
    s += [box(295, 305, 1010, 340, "#eef4ff", "#7aa7e8", 14), logo("k3s", 312, 317, 40), logo("kubernetes", 360, 317, 40),
          text(412, 344, "Kubernetes (k3s)", 19, 700, NAVY, "start")]
    s += [box(640, 345, 320, 92, "#ffffff", "#009639", 12, 2.4), logo("nginx", 662, 361, 60),
          text(842, 385, "Nginx", 22, 700), text(842, 412, "Ingress Controller", 16, 400, GREY)]
    s.append(arrow([(800, 202), (800, 341)]))

    s += [box(320, 500, 320, 122),
          '<g fill="none" stroke="#2e86de" stroke-width="4"><rect x="344" y="532" width="62" height="52" rx="6"/><path d="M344 546h62M356 561h38M356 572h24"/></g>',
          text(516, 556, "Skills Catalog", 20, 700), text(516, 583, "Website", 20, 700)]
    s.append(arrow([(638, 391), (480, 391), (480, 496)]))

    s += [box(670, 468, 612, 160), text(976, 494, "Security and Observability", 18, 700)]
    tools = [("vault", "Vault"), ("kyverno", "Kyverno"), ("prometheus", "Prometheus"), ("grafana", "Grafana"), ("loki", "Loki")]
    for i, (name, label) in enumerate(tools):
        x = 690 + i * 118
        s += [logo(name, x + 23, 515, 62), text(x + 54, 606, label, 16)]

    # on-premises
    s += [box(270, 745, 1060, 135, "#fff6ef", "#e8883a", 18, 2), logo("proxmox", 292, 752, 34),
          text(340, 776, "Proxmox - On-Premises", 20, 700, NAVY, "start")]
    s += [box(320, 794, 320, 68),
          '<g fill="none" stroke="#14304f" stroke-width="3"><rect x="348" y="806" width="40" height="18" rx="3"/><rect x="348" y="830" width="40" height="18" rx="3"/></g>',
          text(496, 835, "Backup VM", 19, 700)]
    s += [box(760, 794, 500, 68),
          '<g fill="none" stroke="#14304f" stroke-width="3"><rect x="800" y="823" width="38" height="28" rx="4"/><path d="M808 823v-8a11 11 0 0 1 22 0v8"/></g>',
          text(1028, 835, "Encrypted Backup Storage", 19, 700)]
    s.append(arrow([(642, 828), (756, 828)]))
    s.append(arrow([(610, 792), (610, 669)], RED, True, 4))
    s += [logo("wireguard", 630, 682, 46), text(688, 701, "WireGuard Encrypted Tunnel", 18, 700, NAVY, "start"),
          text(688, 724, "Pulls backups", 15, 400, GREY, "start")]

    # automation
    s += [box(1290, 112, 280, 88, "#f6f1ff", "#8e6ad8"), logo("terraform", 1308, 128, 56),
          text(1466, 151, "Terraform", 20, 700), text(1466, 177, "Cloudflare, Proxmox", 15, 400, GREY)]
    s.append(arrow([(1288, 156), (964, 156)], NAVY, True))
    s.append(arrow([(1450, 202), (1450, 812), (1334, 812)], NAVY, True))
    s += [box(30, 390, 195, 150, "#fdf1f1", "#d98080"), logo("ansible", 97, 404, 60),
          text(127, 494, "Ansible", 20, 700), text(127, 520, "VPS configuration", 15, 400, GREY)]
    s.append(arrow([(227, 465), (266, 465)], NAVY, True))
    return "".join(s)


GANTT = [
    ("Research", "#2e6fd0", [
        ("State of the art: SecDevOps and Policy-as-Code", 0, 1.6, []),
        ("Study of agent skills, ISO 27001 and CIS", 0.4, 2, []),
    ]),
    ("Conception", "#0e9a9a", [
        ("Requirements and scope", 1, 2, []),
        ("Architecture and threat model", 1.5, 2.7, []),
        ("Skill design and test strategy", 2, 3, []),
    ]),
    ("Skills", "#7b52c7", [
        ("security-audit skill", 2.5, 4, []),
        ("grc-iso27001 skill", 3.5, 5, []),
        ("Vulnerable sample project and skill tests", 3.5, 5.3, []),
    ]),
    ("Pipeline", "#b0458f", [
        ("Secret, code and policy scans", 2.5, 4, ["githubactions", "gitleaks", "trivy"]),
        ("Packaging, SBOM and signature", 4.5, 5.5, ["sigstore"]),
    ]),
    ("Infrastructure", "#1e8e5a", [
        ("VPS, k3s and Cloudflare", 2.5, 4, ["k3s", "cloudflare"]),
        ("Catalog website and deployment", 4, 5.5, ["nginx"]),
        ("Proxmox, WireGuard and backups", 4.5, 6, ["proxmox", "wireguard"]),
        ("Vault, Kyverno and monitoring", 5, 6.3, ["vault", "kyverno", "grafana"]),
    ]),
    ("Validation", "#d98a12", [
        ("End-to-end tests and security audit", 5.5, 7, []),
        ("Restore test and demo", 6.3, 7.2, []),
    ]),
    ("Report and defense", "#c0392b", [
        ("Report writing, chapter by chapter", 0.5, 7.4, []),
        ("Review and corrections", 6.8, 7.7, []),
        ("Slides and defense rehearsal", 6.5, 8, []),
    ]),
]


def gantt():
    s = [title("BADGER - Project Plan", "From research to defense, in relative weeks")]
    left, top, week, row = 650, 135, 114, 39
    total = sum(len(tasks) for _, _, tasks in GANTT)
    bottom = top + total * row
    for i in range(8):
        x = left + i * week
        if i % 2 == 0:
            s.append(f'<rect x="{x}" y="100" width="{week}" height="{bottom - 100}" fill="#f4f7fb"/>')
        s.append(text(x + week / 2, 122, f"Week {i + 1}", 17, 700))
    for i in range(9):
        x = left + i * week
        s.append(f'<line x1="{x}" y1="100" x2="{x}" y2="{bottom}" stroke="#d5dde8" stroke-width="1"/>')
    y = top
    for section, color, tasks in GANTT:
        height = len(tasks) * row
        s.append(f'<line x1="30" y1="{y}" x2="{left + 8 * week}" y2="{y}" stroke="#aab8ca" stroke-width="1.4"/>')
        s.append(box(30, y + 4, 170, height - 8, color, color, 8))
        s.append(text(115, y + height / 2 + 6, section, 15 if len(section) > 14 else 17, 700, "#fff"))
        for name, start, end, logos in tasks:
            s.append(text(214, y + 25, name, 16, 400, NAVY, "start"))
            for i, icon in enumerate(reversed(logos)):
                s.append(logo(icon, left - 34 - i * 31, y + 7, 25))
            s.append(box(left + start * week + 3, y + 9, (end - start) * week - 6, row - 18, color, color, 6))
            y += row
    s.append(f'<line x1="30" y1="{bottom}" x2="{left + 8 * week}" y2="{bottom}" stroke="#aab8ca" stroke-width="1.4"/>')
    return "".join(s)


def render(name, body, workdir):
    markers = "".join(
        f'<marker id="{key}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" '
        f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{color}"/></marker>'
        for key, color in (("navy", NAVY), ("red", RED))
    )
    page = (
        '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff;overflow:hidden}'
        'svg{display:block;font-family:"Segoe UI",Arial,sans-serif}</style>'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{markers}</defs>{body}</svg>'
    )
    source = Path(workdir) / f"{name}.html"
    source.write_text(page, encoding="utf-8")
    target = OUT / f"{name}.png"
    browser = next(b for b in BROWSERS if os.path.exists(b))
    subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
         f"--window-size={W},{H}", f"--user-data-dir={Path(workdir) / 'profile'}",
         f"--screenshot={target}", source.as_uri()],
        check=True, capture_output=True, timeout=90,
    )
    print(f"written: {target}")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for diagram, builder in (("pipeline", pipeline), ("infrastructure", infrastructure), ("gantt", gantt)):
            render(diagram, builder(), tmp)
