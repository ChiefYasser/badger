# Supervision automatisee (CTL-LOG-02, CTL-NET-04, CTL-DRF-01)

```
monitoring/
├── install.sh                          # installation complete dans k3s (Helm), idempotente
├── kube-prometheus-stack-values.yaml   # Prometheus, Alertmanager, Grafana ; cibles des deux sites
├── loki-values.yaml                    # Loki binaire unique, retention 14 jours
├── alloy-values.yaml                   # Alloy dans le cluster : journaux des pods, syslog OPNsense
├── pushgateway.yaml                    # metriques poussees par le pipeline et drift-detector
├── alert-logger.yaml                   # recepteur de secours qui journalise chaque alerte
├── alerts/badger-rules.yaml            # regles d'alerte (tunnel, noeuds, derive, pipeline, Vault, conformite)
└── dashboards/                         # tableaux de bord generes par generate.py
    ├── vpn-status.json                 # etat du tunnel VPN
    ├── firewall.json                   # trafic filtre OPNsense et derive du pare-feu
    ├── nodes.json                      # sante des noeuds des deux sites
    ├── pipeline.json                   # resultats du pipeline, refus Kyverno, audit Vault
    └── compliance.json                 # conformite GRC
```

## Sources de donnees

| Source | Collecte | Transport |
|---|---|---|
| VMs srv-app, srv-db, gw-cloud, k3s-cloud | node_exporter (role Ansible `node_exporter`), Alloy (role `alloy` : journald, auditd, sudo, PostgreSQL) | tunnel WireGuard, ports 9100 et 3100 |
| Pare-feu OPNsense | plugin `os-node_exporter` (port 9100) et syslog distant vers Alloy (UDP 1514) | tunnel |
| Tunnel WireGuard | `prometheus_wireguard_exporter` sur gw-cloud (port 9586) | sous-reseau prive |
| Cluster k3s | node_exporter, kube-state-metrics, journaux des pods (Kyverno, Vault, application) | interne |
| Pipeline | `pipeline/scripts/push-metrics.py` vers le Pushgateway (resultat, violations, conformite) | runner Z6 vers NodePort 30091 |
| Detection de derive | fonction `drift-detector` (semaine 5) : `badger_drift_resources`, `badger_drift_last_run_timestamp` | Pushgateway |

## Alertes

Les regles sont dans `alerts/badger-rules.yaml`, chacune etiquetee par son controle. Les destinataires
(e-mail SMTP et webhook) sont lus dans Vault (`secret/badger/alerting`) par `install.sh` ; en leur
absence, `alert-logger` journalise chaque notification dans Loki, ce qui garantit une trace horodatee.
Indicateur du cahier des charges : `ConfigurationDriftDetected` se declenche des la premiere execution
de drift-detector qui constate un ecart, donc en moins de 15 minutes.

## Configuration OPNsense (manuelle, une fois)

1. Systeme, Firmware, Plugins : installer `os-node_exporter`, puis Services, Node Exporter : activer,
   ecouter sur l'interface LAN (10.10.10.1:9100).
2. Systeme, Parametres, Journalisation, Destinations distantes : ajouter 10.20.2.10:1514 (UDP),
   applications `filter`, `audit`, `system`.
3. Regle de pare-feu `badger: supervision prometheus depuis k3s vers LAN` deja fournie par Ansible.
