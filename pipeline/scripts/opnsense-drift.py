#!/usr/bin/env python3
"""FR : Detection de derive du pare-feu OPNsense (CTL-DRF-01, scenario S4). Telecharge la configuration
     courante par l'API, la normalise (suppression des champs volatils et secrets), la compare a la
     reference versionnee infra/network/opnsense/config-reference.xml et liste les regles de filtrage
     ajoutees, supprimees ou modifiees. Toute regle sans le prefixe "badger:" est une modification
     manuelle. Sortie JSON pour le lot de preuves, code de retour 2 en cas d'ecart.
EN : OPNsense firewall drift detection (CTL-DRF-01, scenario S4). Downloads the current configuration
     through the API, normalises it (volatile fields and secrets removed), compares it with the
     committed reference infra/network/opnsense/config-reference.xml and lists added, removed or changed
     filter rules. Any rule without the "badger:" prefix is a manual change. JSON output for the
     evidence bundle, exit code 2 when drift is found.

Usage : OPNSENSE_API_KEY=... OPNSENSE_API_SECRET=... python3 pipeline/scripts/opnsense-drift.py [--url https://10.10.10.1]
"""

import argparse
import base64
import json
import os
import re
import ssl
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "infra" / "network" / "opnsense" / "config-reference.xml"
OUT_DIR = ROOT / "tests" / "resultats" / "scenarios"
SECRET_TAGS = {"password", "apikey", "apisecret", "privkey", "private-key", "pubkey", "psk"}
VOLATILE_TAGS = {"revision", "time", "lastchange", "created", "updated", "uptime"}


def fetch_config(url, key, secret):
    auth = base64.b64encode(f"{key}:{secret}".encode()).decode()
    req = urllib.request.Request(f"{url}/api/core/backup/download/this", headers={"Authorization": f"Basic {auth}"})
    context = ssl._create_unverified_context()  # FR : certificat auto-signe du laboratoire / EN : lab self-signed certificate
    with urllib.request.urlopen(req, timeout=20, context=context) as response:
        return response.read().decode("utf-8")


def rules_from(xml_text):
    """FR : Regles de filtrage normalisees, indexees par description. / EN : Normalised filter rules keyed by description."""
    root = ET.fromstring(xml_text)
    rules = {}
    for rule in root.iter("rule"):
        desc = (rule.findtext("descr") or "").strip()
        fields = {}
        for child in rule:
            if child.tag in SECRET_TAGS or child.tag in VOLATILE_TAGS:
                continue
            fields[child.tag] = "".join(child.itertext()).strip() if len(child) else (child.text or "").strip()
        uid = rule.findtext("uuid") or rule.get("uuid") or desc or str(len(rules))
        rules[uid] = {"description": desc, "champs": fields}
    return rules


def compare(reference, current):
    added = [r for uid, r in current.items() if uid not in reference]
    removed = [r for uid, r in reference.items() if uid not in current]
    changed = []
    for uid, r in current.items():
        if uid in reference and reference[uid]["champs"] != r["champs"]:
            diff = {k: {"reference": reference[uid]["champs"].get(k), "courant": v} for k, v in r["champs"].items() if reference[uid]["champs"].get(k) != v}
            changed.append({"description": r["description"], "differences": diff})
    manual = [r["description"] for r in added if not r["description"].startswith("badger:")]
    return {"ajoutees": added, "supprimees": removed, "modifiees": changed, "manuelles": manual}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=os.environ.get("OPNSENSE_URL", "https://10.10.10.1"))
    parser.add_argument("--current", help="fichier XML courant (test hors ligne) / current XML file (offline test)")
    args = parser.parse_args()

    if not REFERENCE.exists():
        print("reference absente, executer firewall.yml d'abord / reference missing, run firewall.yml first", file=sys.stderr)
        return 1
    if args.current:
        current_xml = Path(args.current).read_text(encoding="utf-8")
    else:
        key, secret = os.environ.get("OPNSENSE_API_KEY"), os.environ.get("OPNSENSE_API_SECRET")
        if not key or not secret:
            print("OPNSENSE_API_KEY et OPNSENSE_API_SECRET requis / required", file=sys.stderr)
            return 1
        current_xml = fetch_config(args.url, key, secret)
    current_xml = re.sub(r"<(password|apikey|apisecret|privkey|private-key|pubkey|psk)>[^<]*</\1>", r"<\1>REDACTED</\1>", current_xml)

    result = compare(rules_from(REFERENCE.read_text(encoding="utf-8")), rules_from(current_xml))
    drift = len(result["ajoutees"]) + len(result["supprimees"]) + len(result["modifiees"])
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    report = {"source": "opnsense", "horodatage_utc": stamp, "controle": "CTL-DRF-01", "ecarts": drift,
              "regles_manuelles": result["manuelles"], "detail": result}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"opnsense-drift-{stamp}.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ecarts": drift, "manuelles": result["manuelles"], "rapport": str(out.relative_to(ROOT))}, ensure_ascii=False))
    return 2 if drift else 0


if __name__ == "__main__":
    sys.exit(main())
