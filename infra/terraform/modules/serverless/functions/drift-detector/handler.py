"""FR : Fonction serverless drift-detector (CTL-DRF-01, scenario S4). Executee toutes les 10 minutes par
     EventBridge. Compare l'etat Terraform (bucket badger-tfstate) aux ressources reelles du compte
     (groupes de securite, buckets, instances) sur les attributs de securite, et signale tout ecart :
     metriques vers le Pushgateway, message SNS (qui declenche alert-enricher), rapport JSON dans le
     bucket de preuves. La comparaison du pare-feu OPNsense est faite par le workflow drift.yml (acces
     au laboratoire) ; cette fonction ne s'occupe que du cloud.
EN : drift-detector serverless function (CTL-DRF-01, scenario S4). Run every 10 minutes by EventBridge.
     Compares the Terraform state (badger-tfstate bucket) with the real account resources (security
     groups, buckets, instances) on their security attributes and reports every gap: metrics to the
     Pushgateway, SNS message (which triggers alert-enricher), JSON report in the evidence bucket. The
     OPNsense firewall comparison is done by the drift.yml workflow (lab access); this function only
     covers the cloud.
"""

import json
import os
import time
import urllib.request

import boto3

STATE_BUCKET = os.environ["STATE_BUCKET"]
STATE_KEY = os.environ["STATE_KEY"]
EVIDENCE_BUCKET = os.environ["EVIDENCE_BUCKET"]
TOPIC_ARN = os.environ["TOPIC_ARN"]
ENVIRONMENT = os.environ.get("ENVIRONMENT", "lab")
PUSHGATEWAY_URL = os.environ.get("PUSHGATEWAY_URL", "")
ENDPOINT = os.environ.get("AWS_ENDPOINT_URL") or None

ADMIN_PORTS = {22, 3389, 5432}
INTERNET = {"0.0.0.0/0", "::/0"}


def client(service):
    return boto3.client(service, endpoint_url=ENDPOINT)


def load_state():
    body = client("s3").get_object(Bucket=STATE_BUCKET, Key=STATE_KEY)["Body"].read()
    return json.loads(body)


def expected_from_state(state):
    """FR : Extrait des ressources Terraform les attributs de securite attendus. / EN : Extracts the expected security attributes."""
    expected = {"security_groups": {}, "buckets": {}, "instances": {}}
    for res in state.get("resources", []):
        for inst in res.get("instances", []):
            attrs = inst.get("attributes", {})
            if res["type"] == "aws_security_group":
                expected["security_groups"][attrs["id"]] = {"name": attrs.get("name"), "admin_open": False}
            elif res["type"] == "aws_s3_bucket":
                expected["buckets"][attrs["bucket"]] = {"public_blocked": True, "encrypted": True}
            elif res["type"] == "aws_instance":
                expected["instances"][attrs["id"]] = {"imdsv2": True, "public_ip": False}
    return expected


def observe(expected):
    """FR : Lit l'etat reel des memes ressources. / EN : Reads the live state of the same resources."""
    drifts = []
    ec2, s3 = client("ec2"), client("s3")

    sg_ids = list(expected["security_groups"])
    if sg_ids:
        for sg in ec2.describe_security_groups(GroupIds=sg_ids)["SecurityGroups"]:
            for perm in sg.get("IpPermissions", []):
                cidrs = {r.get("CidrIp") for r in perm.get("IpRanges", [])} | {r.get("CidrIpv6") for r in perm.get("Ipv6Ranges", [])}
                if not cidrs & INTERNET:
                    continue
                low, high = perm.get("FromPort", 0), perm.get("ToPort", 65535)
                if perm.get("IpProtocol") == "-1" or any(low <= p <= high for p in ADMIN_PORTS):
                    drifts.append({"type": "aws_security_group", "id": sg["GroupId"], "nom": sg.get("GroupName"),
                                   "ecart": f"port d'administration ouvert a Internet ({low}-{high})", "controle": "CTL-NET-01", "gravite": "critique"})

    for name in expected["buckets"]:
        try:
            pab = s3.get_public_access_block(Bucket=name)["PublicAccessBlockConfiguration"]
            if not all(pab.values()):
                drifts.append({"type": "aws_s3_bucket", "id": name, "ecart": "blocage d'acces public incomplet", "controle": "CTL-NET-02", "gravite": "critique"})
        except s3.exceptions.ClientError:
            drifts.append({"type": "aws_s3_bucket", "id": name, "ecart": "blocage d'acces public absent", "controle": "CTL-NET-02", "gravite": "critique"})
        try:
            s3.get_bucket_encryption(Bucket=name)
        except s3.exceptions.ClientError:
            drifts.append({"type": "aws_s3_bucket", "id": name, "ecart": "chiffrement par defaut absent", "controle": "CTL-CRY-01", "gravite": "haute"})

    ids = list(expected["instances"])
    if ids:
        for reservation in ec2.describe_instances(InstanceIds=ids)["Reservations"]:
            for inst in reservation["Instances"]:
                if inst.get("MetadataOptions", {}).get("HttpTokens") != "required":
                    drifts.append({"type": "aws_instance", "id": inst["InstanceId"], "ecart": "IMDSv2 non impose", "controle": "CTL-HRD-02", "gravite": "haute"})
                if inst.get("PublicIpAddress"):
                    drifts.append({"type": "aws_instance", "id": inst["InstanceId"], "ecart": "adresse IP publique", "controle": "CTL-NET-02", "gravite": "haute"})
    return drifts


def push_metrics(count):
    if not PUSHGATEWAY_URL:
        return
    body = (
        "# TYPE badger_drift_resources gauge\n"
        f'badger_drift_resources{{environment="{ENVIRONMENT}",source="cloud"}} {count}\n'
        "# TYPE badger_drift_last_run_timestamp gauge\n"
        f'badger_drift_last_run_timestamp{{environment="{ENVIRONMENT}",source="cloud"}} {int(time.time())}\n'
    ).encode()
    req = urllib.request.Request(f"{PUSHGATEWAY_URL.rstrip('/')}/metrics/job/drift_detector/instance/{ENVIRONMENT}-cloud", data=body, method="PUT")
    try:
        urllib.request.urlopen(req, timeout=5)
    except OSError as exc:  # FR : la supervision ne bloque jamais la detection / EN : monitoring never blocks detection
        print(f"pushgateway indisponible / unavailable: {exc}")


def handler(event, context):
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    expected = expected_from_state(load_state())
    drifts = observe(expected)
    report = {
        "fonction": "drift-detector", "environnement": ENVIRONMENT, "horodatage_utc": started,
        "ressources_verifiees": sum(len(v) for v in expected.values()), "ecarts": drifts, "nombre_ecarts": len(drifts),
        "controle": "CTL-DRF-01",
    }
    key = f"drift/{ENVIRONMENT}/{started}.json"
    client("s3").put_object(Bucket=EVIDENCE_BUCKET, Key=key, Body=json.dumps(report, ensure_ascii=False).encode(), ContentType="application/json")
    push_metrics(len(drifts))
    if drifts:
        client("sns").publish(TopicArn=TOPIC_ARN, Subject=f"[BADGER] derive detectee ({len(drifts)}) {ENVIRONMENT}",
                              Message=json.dumps(report, ensure_ascii=False))
    print(json.dumps({"ecarts": len(drifts), "rapport": key}))
    return report
