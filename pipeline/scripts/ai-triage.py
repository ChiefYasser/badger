#!/usr/bin/env python3
"""FR : Assistance IA locale au tri des resultats du pipeline. Lit les rapports de l'etape 3 et 5
     (Checkov et Trivy en SARIF, Conftest en JSON), les deduplique, retire les donnees sensibles
     (adresses IP, secrets), puis demande au modele local (Ollama, zone Z6, aucune sortie reseau) une
     explication en francais de chaque ecart, le controle du catalogue concerne et une proposition de
     correction. Produit un commentaire Markdown pour la pull request. L'IA n'a aucun pouvoir de
     blocage : la decision reste a OPA, Checkov, Trivy et au relecteur humain.
EN : Local AI assistance for pipeline findings triage. Reads stage 3 and 5 reports (Checkov and Trivy
     SARIF, Conftest JSON), deduplicates them, strips sensitive data (IP addresses, secrets), then asks
     the local model (Ollama, zone Z6, no network egress) for a French explanation of each finding, the
     matching catalogue control and a proposed fix. Produces a Markdown comment for the pull request.
     The AI has no blocking power: the decision stays with OPA, Checkov, Trivy and the human reviewer.

Usage : python3 pipeline/scripts/ai-triage.py --out tests/resultats/ia/triage.md [--max 8]
Variables : OLLAMA_URL (http://localhost:11434), OLLAMA_MODEL (qwen2.5:3b)
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")

SYSTEM = (
    "Tu es un ingenieur DevSecOps qui aide un binome d'etudiants. Pour chaque constat, reponds en JSON "
    "avec les cles : explication (2 phrases simples en francais, pourquoi c'est un risque), gravite "
    "(faible, moyenne, haute, critique), correction (1 a 2 phrases concretes, nom de l'attribut Terraform "
    "ou du champ a changer si tu le connais). N'invente aucune ressource. Reponds uniquement le JSON."
)


def redact(text):
    text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[ip]", text)
    return re.sub(r"(?i)(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|hvs\.[A-Za-z0-9_-]{20,}|-----BEGIN[^-]+-----)", "[secret]", text)


def load_sarif(path, tool):
    findings = []
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return findings
    for run in data.get("runs", []):
        rules = {r.get("id"): r for r in run.get("tool", {}).get("driver", {}).get("rules", [])}
        for res in run.get("results", []):
            rule = rules.get(res.get("ruleId"), {})
            loc = res.get("locations", [{}])[0].get("physicalLocation", {}).get("artifactLocation", {}).get("uri", "")
            findings.append({
                "outil": tool, "regle": res.get("ruleId"), "niveau": res.get("level", "warning"),
                "message": res.get("message", {}).get("text", "") or rule.get("shortDescription", {}).get("text", ""),
                "fichier": loc,
            })
    return findings


def load_conftest(path):
    findings = []
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return findings
    for item in data:
        for fail in item.get("failures", []):
            msg = fail.get("msg", "")
            control = re.search(r"\[(CTL-[A-Z]+-\d+)\]", msg)
            findings.append({"outil": "conftest", "regle": control.group(1) if control else "politique", "niveau": "error", "message": msg, "fichier": item.get("filename", "")})
    return findings


def controls_index():
    try:
        import yaml  # noqa: PLC0415
        data = yaml.safe_load((ROOT / "governance" / "controls.yaml").read_text(encoding="utf-8"))
        return {c["id"]: c for c in data["controles"]}
    except Exception:  # noqa: BLE001
        return {}


def ask(finding):
    payload = {"model": OLLAMA_MODEL, "stream": False, "format": "json", "options": {"temperature": 0.1, "num_predict": 260},
               "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": redact(json.dumps(finding, ensure_ascii=False))}]}
    req = urllib.request.Request(f"{OLLAMA_URL}/api/chat", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    started = time.time()
    with urllib.request.urlopen(req, timeout=180) as response:
        content = json.loads(response.read())["message"]["content"]
    answer = json.loads(content)
    answer["latence_s"] = round(time.time() - started, 1)
    return answer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="tests/resultats/ia/triage.md")
    parser.add_argument("--max", type=int, default=8, help="constats envoyes au modele / findings sent to the model")
    args = parser.parse_args()

    res = ROOT / "tests" / "resultats"
    findings = (load_sarif(res / "checkov" / "checkov.sarif", "checkov") + load_sarif(res / "trivy" / "trivy-config.sarif", "trivy")
                + load_sarif(res / "trivy" / "trivy-image.sarif", "trivy-image") + load_conftest(res / "opa" / "conftest-lab.json"))
    seen, unique = set(), []
    for f in findings:
        key = (f["outil"], f["regle"], f["fichier"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    unique.sort(key=lambda f: ({"error": 0, "warning": 1, "note": 2}.get(f["niveau"], 3), f["outil"]))

    controls = controls_index()
    lines = ["## Assistance IA locale : lecture des constats du pipeline", "",
             f"{len(findings)} constat(s) bruts, {len(unique)} apres deduplication. Modele local `{OLLAMA_MODEL}` (Ollama, zone Z6, aucune donnee transmise a l'exterieur). "
             "Cette lecture est une aide : les decisions de blocage restent celles d'OPA, Checkov, Trivy et du relecteur.", ""]
    if not unique:
        lines.append("Aucun constat : rien a expliquer.")
    for f in unique[: args.max]:
        ctl = controls.get(f["regle"])
        lines.append(f"### {f['outil']} : {f['regle']} ({f['niveau']})")
        lines.append(f"- Fichier : `{f['fichier'] or 'n/a'}`")
        lines.append(f"- Message : {redact(f['message'])[:300]}")
        if ctl:
            refs = ctl.get("referentiels", {})
            lines.append(f"- Controle : {ctl['id']} {ctl['titre']} (ISO 27001 {', '.join(refs.get('iso27001_2022', []))}; CIS {', '.join(refs.get('cis', []))})")
        try:
            answer = ask(f)
            lines.append(f"- Explication (IA) : {answer.get('explication', '')}")
            lines.append(f"- Gravite estimee (IA) : {answer.get('gravite', '')}")
            lines.append(f"- Correction proposee (IA) : {answer.get('correction', '')}")
            lines.append(f"- Latence du modele : {answer.get('latence_s')} s")
        except Exception as exc:  # noqa: BLE001
            lines.append(f"- Explication (IA) : indisponible ({type(exc).__name__})")
        lines.append("")
    if len(unique) > args.max:
        lines.append(f"{len(unique) - args.max} constat(s) supplementaire(s) non detaille(s) (limite de {args.max}).")

    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"ecrit / written: {out.relative_to(ROOT)} ({len(unique)} constats)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
