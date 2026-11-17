"""FR : Fonction serverless alert-enricher. Abonnee au sujet SNS des alertes : pour chaque alerte de
     derive, demande au modele de langage local (Ollama, zone Z6) une classification (securite ou
     cosmetique, gravite) et une explication courte en francais, puis ecrit la fiche d'incident
     enrichie dans le bucket de preuves. L'IA n'a aucun pouvoir de decision : la detection et l'alerte
     ont deja eu lieu ; si Ollama est indisponible, la fiche est ecrite sans enrichissement.
     Aucune donnee sensible : les rapports ne contiennent que des identifiants de ressources.
EN : alert-enricher serverless function. Subscribed to the alerts SNS topic: for every drift alert,
     asks the local language model (Ollama, zone Z6) for a classification (security or cosmetic,
     severity) and a short explanation in French, then writes the enriched incident record in the
     evidence bucket. The AI has no decision power: detection and alerting already happened; when
     Ollama is unavailable the record is written without enrichment. No sensitive data: the reports only
     contain resource identifiers.
"""

import json
import os
import re
import time
import urllib.request

import boto3

EVIDENCE_BUCKET = os.environ["EVIDENCE_BUCKET"]
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")
ENDPOINT = os.environ.get("AWS_ENDPOINT_URL") or None

SYSTEM_PROMPT = (
    "Tu es un analyste securite. On te donne un rapport JSON de derive de configuration d'une "
    "infrastructure cloud. Reponds uniquement en JSON avec les cles : classification (securite ou "
    "cosmetique), gravite (faible, moyenne, haute, critique), explication (2 phrases en francais, "
    "simples), action (1 phrase : quoi faire). Ne jamais inventer de ressource absente du rapport."
)


def redact(text):
    """FR : Supprime ce qui ressemble a un secret ou une adresse IP. / EN : Strips anything resembling a secret or an IP."""
    text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[ip]", text)
    text = re.sub(r"(?i)(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|hvs\.[A-Za-z0-9_-]{20,})", "[secret]", text)
    return text


def ask_ollama(report):
    payload = {
        "model": OLLAMA_MODEL, "stream": False, "format": "json",
        "options": {"temperature": 0.1, "num_predict": 300},
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": redact(json.dumps(report, ensure_ascii=False))}],
    }
    req = urllib.request.Request(f"{OLLAMA_URL}/api/chat", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    started = time.time()
    with urllib.request.urlopen(req, timeout=120) as response:
        answer = json.loads(response.read())["message"]["content"]
    parsed = json.loads(answer)
    parsed["latence_secondes"] = round(time.time() - started, 1)
    parsed["modele"] = OLLAMA_MODEL
    return parsed


def handler(event, context):
    written = []
    for rec in event.get("Records", []):
        message = rec.get("Sns", {}).get("Message", "{}")
        try:
            report = json.loads(message)
        except ValueError:
            report = {"message": message}
        record = {"alerte": rec.get("Sns", {}).get("Subject"), "recu_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "rapport": report, "enrichissement": None, "decision_automatique": False}
        try:
            record["enrichissement"] = ask_ollama(report)
        except Exception as exc:  # noqa: BLE001 - FR : l'enrichissement est facultatif / EN : enrichment is optional
            record["enrichissement_erreur"] = f"{type(exc).__name__}: {exc}"
        key = f"incidents/{record['recu_le']}-{context.aws_request_id if context else 'local'}.json"
        boto3.client("s3", endpoint_url=ENDPOINT).put_object(
            Bucket=EVIDENCE_BUCKET, Key=key, Body=json.dumps(record, ensure_ascii=False, indent=2).encode(), ContentType="application/json")
        written.append(key)
    print(json.dumps(written))
    return written
