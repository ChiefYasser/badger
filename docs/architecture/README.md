# Dossier d'architecture

| Document | Contenu |
|---|---|
| `badger-architecture.drawio` et `.png` | Schema global : les deux sites, les zones de confiance, le tunnel, la zone CI/CD, la supervision |
| `plan-adressage.md` | Reseaux, machines, flux autorises, nommage |
| `zones-de-confiance.md` | Zones Z0 a Z7, niveau de confiance, exigences minimales |
| `menaces-stride.md` | Modele de menaces STRIDE de la chaine CI/CD (semaine 2) |
| `pipeline.drawio` et `.png` | Les 7 etapes du pipeline et leurs runners (semaine 2) |
| `captures/` | Captures d'ecran des tableaux de bord, du pipeline et des scenarios |

## Resume des choix

| Besoin du cahier des charges | Choix BADGER | Alternative ecartee et raison |
|---|---|---|
| Environnement cloud | Floci (emulation AWS) + VM k3s | AWS ou Azure reels : credits etudiants limites dans le temps, risque de cout ; LocalStack : edition gratuite fermee en mars 2026 |
| Site on-premise virtualise | VMware Workstation Pro, OPNsense, deux VMs Ubuntu 24.04 | VirtualBox : plus lent sous Hyper-V actif ; Hyper-V : editeur de reseaux moins pratique |
| Tunnel site a site | WireGuard (OPNsense vers gw-cloud) | IPsec strongSwan : configuration plus lourde, meme niveau de securite |
| Cluster Kubernetes | k3s sur la VM k3s-cloud, k3d pour les tests locaux | kubeadm : trop lourd pour un portable 16 Go |
| CI/CD | GitHub Actions, runner auto-heberge en zone Z6 | GitLab CI : depot deja sur GitHub |
| Policy-as-Code | OPA/Rego + Conftest, Kyverno a l'admission | Regles Checkov personnalisees : moins expressives ; Gatekeeper : plus lourd que Kyverno |
| Secrets | HashiCorp Vault (OIDC GitHub, moteur database, Agent Injector) | Secrets GitHub seuls : statiques, pas de rotation |
| Supervision | Prometheus, Loki, Grafana, Alertmanager | ELK : trop gourmand en memoire |
| Derive | terraform plan planifie (Lambda) + comparaison config OPNsense | driftctl : archive en decembre 2025 |
| Assistance IA | Ollama local (Qwen 2.5 3B) | API externes : donnees hors perimetre, quotas |
