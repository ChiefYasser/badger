#!/usr/bin/env python3
"""FR : Genere les tableaux de bord Grafana BADGER (JSON) a partir d'une description compacte :
       vpn-status (etat du tunnel), firewall (trafic filtre OPNsense), nodes (sante des noeuds),
       pipeline (resultats du pipeline) et compliance (conformite). Les JSON sont versionnes dans
       monitoring/dashboards/ et charges par le sidecar Grafana (monitoring/install.sh).
EN : Generates the BADGER Grafana dashboards (JSON) from a compact description: vpn-status, firewall,
     nodes, pipeline and compliance. The JSON files are committed in monitoring/dashboards/ and loaded
     by the Grafana sidecar (monitoring/install.sh).

Usage : python3 monitoring/dashboards/generate.py
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROM = {"type": "prometheus", "uid": "prometheus"}
LOKI = {"type": "loki", "uid": "loki"}


def panel(title, kind, targets, x, y, w, h, unit=None, datasource=PROM, thresholds=None, description=""):
    p = {
        "title": title, "type": kind, "datasource": datasource, "description": description,
        "gridPos": {"x": x, "y": y, "w": w, "h": h},
        "targets": [{"refId": chr(65 + i), "expr": t[0], "legendFormat": t[1], "datasource": datasource} for i, t in enumerate(targets)],
        "fieldConfig": {"defaults": {}, "overrides": []},
        "options": {},
    }
    if unit:
        p["fieldConfig"]["defaults"]["unit"] = unit
    if thresholds:
        p["fieldConfig"]["defaults"]["thresholds"] = {"mode": "absolute", "steps": [{"color": c, "value": v} for v, c in thresholds]}
        p["fieldConfig"]["defaults"]["color"] = {"mode": "thresholds"}
    if kind == "stat":
        p["options"] = {"reduceOptions": {"calcs": ["lastNotNull"]}, "colorMode": "background", "graphMode": "none"}
    if kind == "logs":
        p["options"] = {"showTime": True, "wrapLogMessage": True, "sortOrder": "Descending"}
    return p


def dashboard(uid, title, panels, tags):
    return {
        "uid": uid, "title": title, "tags": ["badger"] + tags, "timezone": "browser", "schemaVersion": 39,
        "editable": True, "refresh": "30s", "time": {"from": "now-6h", "to": "now"}, "panels": panels,
        "templating": {"list": []}, "annotations": {"list": []},
    }


GREEN_RED = [(None, "red"), (1, "green")]
RED_GREEN = [(None, "green"), (1, "red")]

dashboards = {
    "vpn-status": dashboard("badger-vpn", "BADGER : etat du tunnel VPN (CTL-NET-04)", [
        panel("Tunnel actif (poignee de main < 3 min)", "stat", [("(time() - wireguard_latest_handshake_seconds) < 180", "{{instance_name}}")], 0, 0, 6, 4, thresholds=GREEN_RED),
        panel("Age de la derniere poignee de main", "stat", [("time() - wireguard_latest_handshake_seconds", "{{public_key}}")], 6, 0, 6, 4, unit="s", thresholds=[(None, "green"), (120, "orange"), (180, "red")]),
        panel("Exporter WireGuard joignable", "stat", [("up{job=\"wireguard\"}", "gw-cloud")], 12, 0, 6, 4, thresholds=GREEN_RED),
        panel("Pairs configures", "stat", [("count(wireguard_latest_handshake_seconds)", "pairs")], 18, 0, 6, 4),
        panel("Debit du tunnel (octets/s)", "timeseries", [("rate(wireguard_received_bytes_total[5m])", "recu {{public_key}}"), ("rate(wireguard_sent_bytes_total[5m])", "envoye {{public_key}}")], 0, 4, 12, 8, unit="Bps"),
        panel("Journal wg-quick et wireguard (gw-cloud)", "logs", [("{host=\"gw-cloud\"} |~ \"(?i)wireguard|wg-quick\"", "")], 12, 4, 12, 8, datasource=LOKI),
    ], ["vpn"]),

    "firewall": dashboard("badger-firewall", "BADGER : pare-feu OPNsense, trafic filtre", [
        panel("OPNsense joignable (exporter)", "stat", [("up{job=\"opnsense\"}", "fw-onprem")], 0, 0, 6, 4, thresholds=GREEN_RED),
        panel("Paquets bloques (5 min)", "stat", [("sum(count_over_time({job=\"opnsense\"} |= \"block\" [5m]))", "bloques")], 6, 0, 6, 4, datasource=LOKI, thresholds=[(None, "green"), (50, "orange"), (200, "red")]),
        panel("Paquets autorises journalises (5 min)", "stat", [("sum(count_over_time({job=\"opnsense\"} |= \"pass\" [5m]))", "autorises")], 12, 0, 6, 4, datasource=LOKI),
        panel("Charge CPU du pare-feu", "stat", [("100 - avg(rate(node_cpu_seconds_total{job=\"opnsense\",mode=\"idle\"}[5m])) * 100", "cpu")], 18, 0, 6, 4, unit="percent", thresholds=[(None, "green"), (70, "orange"), (90, "red")]),
        panel("Blocages par minute", "timeseries", [("sum(count_over_time({job=\"opnsense\"} |= \"block\" [1m]))", "bloques/min")], 0, 4, 12, 8, datasource=LOKI),
        panel("Journal du filtre (regles badger: et modifications manuelles)", "logs", [("{job=\"opnsense\"} |~ \"filterlog|config\"", "")], 12, 4, 12, 8, datasource=LOKI),
        panel("Derive de la configuration du pare-feu", "stat", [("max(badger_drift_resources{source=\"opnsense\"})", "ressources en ecart")], 0, 12, 6, 4, thresholds=RED_GREEN),
        panel("Derniere verification de derive", "stat", [("time() - max(badger_drift_last_run_timestamp)", "il y a")], 6, 12, 6, 4, unit="s", thresholds=[(None, "green"), (600, "orange"), (900, "red")]),
    ], ["firewall", "drift"]),

    "nodes": dashboard("badger-nodes", "BADGER : sante des noeuds des deux sites", [
        panel("Noeuds joignables", "stat", [("up{job=~\"node-onprem|node-cloud|opnsense\"}", "{{instance_name}}")], 0, 0, 24, 4, thresholds=GREEN_RED),
        panel("CPU (%)", "timeseries", [("100 - avg by (instance_name) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100", "{{instance_name}}")], 0, 4, 8, 8, unit="percent"),
        panel("Memoire utilisee (%)", "timeseries", [("(1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100", "{{instance_name}}")], 8, 4, 8, 8, unit="percent"),
        panel("Disque racine disponible (%)", "timeseries", [("node_filesystem_avail_bytes{mountpoint=\"/\"} / node_filesystem_size_bytes{mountpoint=\"/\"} * 100", "{{instance_name}}")], 16, 4, 8, 8, unit="percent"),
        panel("Connexions SSH et sudo (journal)", "logs", [("{job=~\"journal|sudo\"} |~ \"sshd|sudo\"", "")], 0, 12, 12, 8, datasource=LOKI),
        panel("Evenements auditd", "logs", [("{job=\"auditd\"}", "")], 12, 12, 12, 8, datasource=LOKI),
    ], ["nodes"]),

    "pipeline": dashboard("badger-pipeline", "BADGER : resultats du pipeline DevSecOps", [
        panel("Derniere execution ci", "stat", [("max(badger_pipeline_result{workflow=\"ci\"})", "ci")], 0, 0, 6, 4, thresholds=GREEN_RED),
        panel("Derniere execution deploy (lab)", "stat", [("max(badger_pipeline_result{workflow=\"deploy\",environment=\"lab\"})", "lab")], 6, 0, 6, 4, thresholds=GREEN_RED),
        panel("Derniere execution deploy (prod)", "stat", [("max(badger_pipeline_result{workflow=\"deploy\",environment=\"production\"})", "prod")], 12, 0, 6, 4, thresholds=GREEN_RED),
        panel("Violations de politiques bloquees (24 h)", "stat", [("sum(increase(badger_policy_violations_total[24h]))", "violations")], 18, 0, 6, 4, thresholds=[(None, "green"), (1, "orange")]),
        panel("Duree des executions", "timeseries", [("badger_pipeline_duration_seconds", "{{workflow}} {{environment}}")], 0, 4, 12, 8, unit="s"),
        panel("Violations bloquees par heure", "timeseries", [("increase(badger_policy_violations_total[1h])", "{{workflow}}")], 12, 4, 12, 8),
        panel("Refus d'admission Kyverno (journal)", "logs", [("{namespace=\"kyverno\"} |~ \"(?i)denied|blocked|CTL-K8S\"", "")], 0, 12, 12, 8, datasource=LOKI),
        panel("Journal d'audit Vault (acces aux secrets)", "logs", [("{namespace=\"vault\"} |= \"request\"", "")], 12, 12, 12, 8, datasource=LOKI),
    ], ["pipeline"]),

    "compliance": dashboard("badger-compliance", "BADGER : conformite (GRC as code)", [
        panel("Controles implementes / total", "stat", [("badger_controls_implemented / badger_controls_total * 100", "conformite")], 0, 0, 6, 4, unit="percent", thresholds=[(None, "red"), (60, "orange"), (80, "green")]),
        panel("Controles du catalogue", "stat", [("badger_controls_total", "total")], 6, 0, 4, 4),
        panel("Politiques testees", "stat", [("badger_policies_total", "politiques")], 10, 0, 4, 4, thresholds=[(None, "red"), (10, "green")]),
        panel("Criticite des risques : initiale et residuelle", "bargauge", [("badger_risk_criticality", "{{phase}}")], 14, 0, 10, 4),
        panel("Evolution de la conformite", "timeseries", [("badger_controls_implemented / badger_controls_total * 100", "conformite %")], 0, 4, 12, 8, unit="percent"),
        panel("Derive et scenarios (indicateurs du cahier des charges)", "timeseries", [("max(badger_drift_resources)", "ressources en ecart"), ("sum(increase(badger_policy_violations_total[1h]))", "violations bloquees/h")], 12, 4, 12, 8),
        panel("Vault descelle", "stat", [("vault_core_unsealed", "vault")], 0, 12, 6, 4, thresholds=GREEN_RED),
        panel("Tunnel actif", "stat", [("(time() - wireguard_latest_handshake_seconds) < 180", "wg")], 6, 12, 6, 4, thresholds=GREEN_RED),
        panel("Detection de derive active (< 15 min)", "stat", [("(time() - max(badger_drift_last_run_timestamp)) < 900", "drift-detector")], 12, 12, 6, 4, thresholds=GREEN_RED),
        panel("Pipeline en succes", "stat", [("min(badger_pipeline_result)", "pipeline")], 18, 12, 6, 4, thresholds=GREEN_RED),
    ], ["grc"]),
}

for name, content in dashboards.items():
    (HERE / f"{name}.json").write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"ecrit / written: monitoring/dashboards/{name}.json ({len(content['panels'])} panneaux)")
