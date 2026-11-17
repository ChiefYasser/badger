"""FR : Fonction serverless evidence-collector (CTL-GOV-02). Declenchee par chaque nouvel objet
     manifest.json depose dans le bucket de preuves : verifie que chaque fichier du lot est present et
     que son empreinte SHA-256 correspond au manifeste, puis met a jour l'index des preuves
     (index/evidence-index.json) avec le verdict. Un lot altere est signale par SNS.
EN : evidence-collector serverless function (CTL-GOV-02). Triggered by every new manifest.json dropped
     in the evidence bucket: checks that every file of the bundle is present and that its SHA-256 matches
     the manifest, then updates the evidence index (index/evidence-index.json) with the verdict. A
     tampered bundle is reported through SNS.
"""

import hashlib
import json
import os
import time

import boto3

EVIDENCE_BUCKET = os.environ["EVIDENCE_BUCKET"]
TOPIC_ARN = os.environ["TOPIC_ARN"]
ENDPOINT = os.environ.get("AWS_ENDPOINT_URL") or None
INDEX_KEY = "index/evidence-index.json"


def s3():
    return boto3.client("s3", endpoint_url=ENDPOINT)


def verify_bundle(prefix, manifest):
    results = []
    for entry in manifest.get("fichiers", []):
        key = f"{prefix}{entry['fichier']}"
        try:
            body = s3().get_object(Bucket=EVIDENCE_BUCKET, Key=key)["Body"].read()
            digest = hashlib.sha256(body).hexdigest()
            results.append({"fichier": entry["fichier"], "present": True, "integre": digest == entry["sha256"]})
        except s3().exceptions.NoSuchKey:
            results.append({"fichier": entry["fichier"], "present": False, "integre": False})
    return results


def update_index(record):
    try:
        index = json.loads(s3().get_object(Bucket=EVIDENCE_BUCKET, Key=INDEX_KEY)["Body"].read())
    except s3().exceptions.NoSuchKey:
        index = {"lots": []}
    index["lots"] = [l for l in index["lots"] if l["lot"] != record["lot"]] + [record]
    index["mis_a_jour"] = record["verifie_le"]
    s3().put_object(Bucket=EVIDENCE_BUCKET, Key=INDEX_KEY, Body=json.dumps(index, ensure_ascii=False, indent=2).encode(), ContentType="application/json")
    return len(index["lots"])


def handler(event, context):
    processed = []
    for rec in event.get("Records", []):
        key = rec["s3"]["object"]["key"]
        if not key.endswith("manifest.json"):
            continue
        prefix = key[: -len("manifest.json")]
        manifest = json.loads(s3().get_object(Bucket=EVIDENCE_BUCKET, Key=key)["Body"].read())
        checks = verify_bundle(prefix, manifest)
        ok = all(c["integre"] for c in checks)
        record = {
            "lot": prefix.rstrip("/"), "environnement": manifest.get("environnement"), "execution": manifest.get("execution"),
            "commit": manifest.get("commit"), "fichiers": len(checks), "integre": ok,
            "verifie_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "controle": "CTL-GOV-02",
        }
        total = update_index(record)
        if not ok:
            boto3.client("sns", endpoint_url=ENDPOINT).publish(
                TopicArn=TOPIC_ARN, Subject="[BADGER] lot de preuves altere",
                Message=json.dumps({"lot": record["lot"], "verifications": checks}, ensure_ascii=False))
        processed.append({"lot": record["lot"], "integre": ok, "lots_indexes": total})
    print(json.dumps(processed))
    return processed
