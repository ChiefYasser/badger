# Zones de confiance

Les zones sont definies selon le principe de defense en profondeur et de moindre privilege. Chaque zone a un
niveau de confiance, un proprietaire de controle et des exigences minimales. Les references entre
crochets renvoient a `governance/controls.yaml`.

| Zone | Niveau | Composants | Exigences minimales |
|---|---|---|---|
| Z0 Internet simule | Non fiable | VMnet8, trafic entrant | Aucune confiance. Seul 443/tcp vers l'ingress cloud et 51820/udp entre passerelles VPN sont acceptes. |
| Z1 DMZ cloud | Faible | Sous-reseau public 10.20.1.0/24, ingress, groupes de securite web | Pas de port d'administration ouvert [CTL-NET-01], journalisation des flux VPC [CTL-LOG-01], TLS uniquement. |
| Z2 Cloud prive | Moyen | Sous-reseau prive 10.20.2.0/24, k3s-cloud, pods applicatifs | Pas d'IP publique [CTL-NET-02], chiffrement au repos [CTL-CRY-01], politiques Kyverno [CTL-K8S-*], secrets injectes par Vault [CTL-SEC-*]. |
| Z3 Tunnel inter-sites | Chiffre | WireGuard entre fw-onprem et gw-cloud | Cles generees hors Git, rotation documentee, supervision de l'etat du tunnel [CTL-NET-04]. |
| Z4 LAN on-premise | Eleve | srv-app | Durcissement CIS Level 1 [CTL-HRD-01], acces SSH par cle depuis Z6 uniquement, journaux envoyes a Loki. |
| Z5 Donnees on-premise | Restreint | srv-db (PostgreSQL) | Acces 5432/tcp uniquement depuis srv-app et pods autorises, identifiants dynamiques Vault [CTL-SEC-02], chiffrement des sauvegardes. |
| Z6 CI/CD | Privilegie et isole | Runner auto-heberge, Floci, Ollama, poste du binome | Runner dedie [CTL-CI-03], jetons a privileges minimaux [CTL-CI-02], authentification OIDC vers Vault sans secret statique [CTL-SEC-01], aucune donnee reelle. |
| Z7 Gouvernance | Lecture seule | Bucket de preuves S3 avec verrouillage d'objets, Grafana | Preuves immuables et signees [CTL-GOV-02], acces en lecture pour l'audit. |

## Principes appliques

1. Un flux entre deux zones n'existe que s'il figure dans le plan d'adressage, section 4.
2. Toute modification de regle de pare-feu passe par le code (Ansible, collection OPNsense) ; une regle
   ajoutee a la main est une derive detectee par le scenario 4.
3. Les secrets ne traversent jamais Z0 en clair et ne sont jamais ecrits dans Git ni dans les manifestes.
4. La zone CI/CD peut tout modifier, elle est donc la plus surveillee : chaque execution produit un
   lot de preuves horodate et signe.
5. Les donnees du laboratoire sont fictives ; aucune donnee personnelle ou bancaire reelle n'est utilisee.
