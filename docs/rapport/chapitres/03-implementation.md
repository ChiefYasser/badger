# Chapitre 3 : Implementation et tests

Brouillon de travail (semaines 5 et 6). Les valeurs mesurees proviennent des fichiers de
`tests/resultats/` ; elles sont a completer avec les executions en laboratoire complet (membre B)
avant le rendu final.

Ce chapitre rend compte de la realisation : le laboratoire et son outillage, la mise en oeuvre de chaque
composant avec les difficultes rencontrees, le protocole de test, les resultats des cinq scenarios, les
indicateurs mesures et une analyse critique. Tout ce qui est chiffre ici a ete execute sur le poste de
laboratoire ; les resultats sont versionnes dans `tests/resultats/` et repris dans les lots de preuves.

## 3.1 Mise en oeuvre des composants

### 3.1.1 Laboratoire et outillage

Le poste de laboratoire est un portable Windows 11 (16 Go, 4 coeurs) avec WSL2 Ubuntu 24.04, Docker
Desktop et VMware Workstation Pro. L'outillage est installe sans droits administrateur par
`scripts/setup/install-tools.sh`, avec des versions epinglees afin que le binome, le runner et le
pipeline utilisent exactement les memes binaires :

| Outil | Version | Role | Etape |
|---|---|---|---|
| Terraform | 1.17.2 | infrastructure as code, plan JSON | 1, 5, 7 |
| tflint | 0.66.0 | regles de style et d'erreurs Terraform | 1 |
| Gitleaks | 8.30.1 | detection de secrets | 2 |
| Checkov, Trivy | derniere, 0.76.2 | analyse statique IaC, scan d'images | 3, 4 |
| Syft, cosign | 1.57.1, 3.1.4 | SBOM, signature sans cle | 4 |
| OPA, Conftest | 1.22.4, 0.71.1 | politiques Rego, evaluation du plan | 5 |
| Kyverno CLI | 1.20.0 | tests des politiques d'admission | 5 |
| Helm, k3d, kubectl | 4.3.2, derniere | cluster de test et installation des charts | 5, 7 |
| Ansible, ansible-lint | core 2.19 | configuration et durcissement | 7 |
| Floci | 2.4.0 | emulateur AWS | tout |
| Ollama, Qwen 2.5 | 0.40, 3B | assistance IA | CI, alertes |

Difficulte : le debit reseau (environ 350 Ko/s) a impose un cache de fournisseurs Terraform partage
(`TF_PLUGIN_CACHE_DIR`) et une planification des telechargements d'images (chart Vault, Kyverno,
kube-prometheus-stack, image Qwen). Une seconde difficulte est la memoire : Floci, k3d, Vault, la
supervision et Ollama cohabitent dans 16 Go ; les profils de ressources des charts ont ete reduits et le
modele de langage est charge a la demande.

La commande `make bootstrap` (`scripts/setup/bootstrap.sh`) enchaine sur un poste vierge sept
etapes : outillage, emulateur et backend, tests des politiques, environnement `lab` (plan, politiques,
application, verification), cluster k3d avec Kyverno et l'application, invocation de la fonction de
derive, lot de preuves. Elle journalise chaque etape dans `tests/resultats/bootstrap-<horodatage>.log`
et repond a l'exigence de reproductibilite du cahier des charges.

### 3.1.2 Infrastructure as Code

L'environnement `lab` a ete applique sur Floci en trois increments : 13 ressources (reseau, semaine 1),
puis 31 (chiffrement, securite, calcul, semaine 2), puis 23 (serverless, semaine 5), soit 67
ressources. L'etat est dans `s3://badger-tfstate/lab/terraform.tfstate`, verrouille par `.tflock`.
Un second `terraform plan` immediatement apres l'application ne propose aucun changement
(idempotence).

| Module | Ressources creees | Exemples |
|---|---|---|
| `network` | 13 | VPC, deux sous-reseaux, table de routage, groupe par defaut vide, journal de flux, groupe de journaux |
| `encryption` | 2 | cle KMS, alias |
| `security` | 21 | deux buckets avec versionnage, chiffrement, blocage public, verrouillage d'objets, cycle de vie ; trois groupes de securite et leurs regles |
| `compute` | 8 | instance, role et profil IAM, politique |
| `serverless` | 23 | trois fonctions, trois roles, trois groupes de journaux, regle EventBridge, sujet SNS, abonnements, notification S3, permissions |

Difficultes et solutions :

- La cle KMS a ete deplacee du module `security` vers un module `encryption` dedie pour casser une
  dependance circulaire (le reseau chiffre ses journaux avec la cle) ; des blocs `moved` ont evite la
  recreation de la cle.
- Checkov signale des ecarts non pertinents pour un laboratoire (replication inter-regions des
  buckets, notifications d'evenements, lien inter-modules non suivi) : chaque exception est ecrite dans
  le bloc de ressource concerne (`checkov:skip` avec justification), car un commentaire place ailleurs
  n'est pas pris en compte.
- Les fonctions s'executent dans des conteneurs : depuis une fonction, `localhost:4566` ne designe pas
  l'emulateur. Une variable `functions_aws_endpoint` (`host.docker.internal:4566`) distincte du point
  d'acces du poste a ete ajoutee ; en production reelle elle reste vide et le SDK utilise l'API AWS
  native.
- L'emulateur perd son etat au redemarrage de Docker Desktop ; le mode de stockage hybride avec un
  volume persistant a ete active dans `infra/local/docker-compose.yml`.

Les tests post-deploiement (`pipeline/scripts/post-deploy-tests.sh`) interrogent l'API apres chaque
application et verifient que l'etat reel respecte les controles. Resultat sur `lab` (onze tests,
zero echec) :

| Test | Controle | Resultat |
|---|---|---|
| VPC present | CTL-NET-02 | OK |
| journaux de flux actifs (ALL) | CTL-LOG-01 | OK |
| aucune regle d'administration ouverte a Internet | CTL-NET-01 | OK |
| buckets journaux et preuves prives | CTL-NET-02 | OK |
| buckets chiffres par KMS | CTL-CRY-01 | OK |
| verrouillage d'objets actif sur les preuves | CTL-GOV-02 | OK |
| instance en IMDSv2 | CTL-HRD-02 | OK |
| aucune IP publique | CTL-NET-02 | OK |
| application de demonstration prete | CTL-K8S-02 | OK |

### 3.1.3 Pipeline

Les workflows `ci.yml`, `deploy.yml` et `drift.yml` sont decrits au chapitre 2. Sur le poste, le
runner `badger-lab` (version 2.338) est enregistre par un jeton ephemere et tourne dans WSL2 sous un
compte sans `sudo`. Extrait du job de l'etape 5 :

```yaml
policy-check:
  name: "5. Politiques OPA sur le plan Terraform (runner badger-lab)"
  runs-on: [self-hosted, badger-lab]
  needs: [iac-static-analysis]
  steps:
    - uses: actions/checkout@v4
    - name: tests unitaires des politiques (opa test)
      run: |
        opa check --strict policies/
        opa test policies/ -v | tail -3
    - name: metadonnees et couverture des politiques (CTL-GOV-01)
      run: python3 scripts/grc/check-policy-metadata.py
    - name: politiques Kubernetes (kyverno test, conftest sur les manifestes)
      run: |
        kyverno test policies/kubernetes/kyverno/tests
        conftest test --all-namespaces -p policies/kubernetes app/demo/k8s/*.yaml
    - name: terraform plan (lab) en JSON
      run: make plan ENV=lab
    - name: conftest (10+ politiques, echec bloquant)
      run: conftest test --all-namespaces -p policies/terraform infra/terraform/envs/lab/tfplan.json
```

L'etape 4 construit l'image de demonstration, la scanne (echec sur toute CVE critique corrigeable),
genere la SBOM SPDX, pousse l'image par digest sur GHCR, la signe avec cosign sans cle (identite OIDC
du workflow) et attache la SBOM en attestation. L'etape 6 cree une issue d'approbation et attend un
commentaire `approved` d'un membre autre que l'auteur du push (`exclude-workflow-initiator-as-approver`),
avec un delai maximal de 24 heures ; l'horodatage de l'approbation est joint au lot de preuves.
L'etape 7 applique le plan binaire approuve, execute les tests post-deploiement et construit le lot.

Difficulte : les relecteurs obligatoires d'environnement et la protection de branche exigent GitHub Pro
sur un depot prive ; les configurations correspondantes sont versionnees dans `scripts/github/` pour
etre appliquees des l'activation du GitHub Student Pack, et l'approbation par issue assure la trace en
attendant.

### 3.1.4 Politiques

| Mesure | Valeur |
|---|---|
| Politiques Rego (plan Terraform) | 10 |
| Politique Rego (manifestes Kubernetes) | 1 |
| Politiques Kyverno (admission, CEL) | 3 |
| Tests unitaires OPA | 51, tous passes |
| Tests Kyverno CLI | 6, tous passes |
| Evaluation du plan `lab` par Conftest | 31 verifications, 0 echec |
| Politiques sans metadonnees ou sans test | 0 (verifie en CI) |

Extrait de la politique `sg_no_admin_from_internet` (CTL-NET-01), qui traite a la fois les regles
d'entree declarees comme ressources separees et les regles en bloc de l'ancienne syntaxe :

```rego
package terraform.sg_no_admin_from_internet

import data.lib.tfplan
import rego.v1

admin_ports := {22, 3389, 5432}

deny contains msg if {
	some rc in tfplan.resources("aws_vpc_security_group_ingress_rule")
	rule := tfplan.after(rc)
	cidr := object.get(rule, "cidr_ipv4", object.get(rule, "cidr_ipv6", ""))
	cidr in tfplan.internet_cidrs
	some port in admin_ports
	tfplan.covers_port(rule.from_port, rule.to_port, rule.ip_protocol, port)
	msg := sprintf("[CTL-NET-01] %s ouvre le port %d a %s", [rc.address, port, cidr])
}
```

Son test negatif reproduit le scenario S2 avec un plan minimal et attend exactement une violation :

```rego
test_ssh_open_to_internet_is_denied if {
	plan := {"resource_changes": [{
		"address": "module.security.aws_vpc_security_group_ingress_rule.bad",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {
			"cidr_ipv4": "0.0.0.0/0", "from_port": 22, "to_port": 22,
			"ip_protocol": "tcp",
		}},
	}]}
	count(policy.deny) == 1 with input as plan
}
```

Difficultes et solutions :

- Les attributs calcules (identifiant d'un bucket cree dans le meme plan) sont inconnus au moment du
  plan. Les politiques qui rattachent une configuration a son bucket (`encryption_at_rest`,
  `s3_no_public_access`, `evidence_immutable`) ont ete reecrites pour lire les references dans la
  section `configuration` du plan, avec un test dedie.
- Rego v1 interdit de masquer `input` par une variable locale et `opa check --strict` refuse les
  arguments inutilises : les tests ont ete renommes et les fonctions de la bibliotheque nettoyees.
- Kyverno 1.20 n'accepte plus les anciennes `ClusterPolicy` dans son outil de test : les trois
  politiques ont ete migrees vers les types CEL (`ValidatingPolicy`, `ImageValidatingPolicy`), dont
  le schema v1 a impose des renommages (identifiants d'attestation sans tiret, champs retires).
- La politique de durcissement des pods bloquait l'installation de Vault et de la supervision, dont
  les charts ne respectent pas toutes les contraintes : son perimetre est limite aux espaces de noms
  etiquetes `badger.io/pod-hardening=enforce`, ce qui est documente comme une decision de gouvernance.

### 3.1.5 Secrets

Vault 1.20 (chart 0.31) est installe dans k3s par `infra/vault/setup.sh`, qui enchaine :

| Etape | Action | Controle |
|---|---|---|
| 1 | installation du chart (serveur autonome, injecteur, interface) | |
| 2 | `operator init` en cinq parts de cle, seuil trois, parts hors Git (`~/.badger/`, chiffrables avec `age`) | CTL-SEC-01 |
| 3 | descellement avec trois parts, journal d'audit vers un fichier collecte par Alloy | CTL-LOG-02 |
| 4 | politiques `pipeline`, `badger-app`, `admin-ops` | CTL-IAM-01 |
| 5 | methode `jwt` (OIDC GitHub) : role lie au depot et aux environnements `lab` et `production`, jeton de 15 minutes | CTL-SEC-01 |
| 6 | methode `kubernetes` : role `badger-app` lie au compte de service du pod | CTL-SEC-02 |
| 7 | moteur `kv` pour les secrets d'exploitation | |
| 8 | moteur `database` PostgreSQL : role dynamique, TTL 1 h, maximum 4 h, rotation du compte racine | CTL-SEC-02 |
| 9 | jeton d'exploitation de 8 h, revocation du jeton racine | CTL-IAM-01 |

Sur le poste, les etapes 1 a 7 et 9 ont ete executees et verifiees ; l'etape 8 attend la VM srv-db du
laboratoire complet (la connexion PostgreSQL est configuree des que la variable
`VAULT_DB_ADMIN_PASSWORD` est fournie, puis le mot de passe est immediatement tourne par Vault). Le
script `rotation-demo.sh` produit alors `tests/resultats/vault/rotation-<horodatage>.json`, qui
atteste la creation, le renouvellement et la revocation anticipee d'un identifiant, ainsi que la
rotation du compte racine.

L'application de demonstration porte les annotations de l'injecteur ; l'identifiant dynamique est
ecrit dans `/vault/secrets/db.json` et aucun secret n'apparait dans les manifestes, verifies par
Conftest. Difficultes : le pod Vault n'est pas encore en cours d'execution quand le script enchaine
(attente ajoutee), et la mise a jour du chart entrait en conflit avec les champs geres par
l'installation initiale (`--force-conflicts`).

### 3.1.6 Supervision

kube-prometheus-stack, Loki (binaire unique), Alloy et un Pushgateway sont installes par
`monitoring/install.sh` avec des valeurs versionnees. Douze regles d'alerte et cinq tableaux de bord
sont versionnes ; les tableaux sont generes par script afin de rester coherents avec les noms de
metriques. Les cibles hors cluster (VMs, pare-feu, tunnel) sont atteintes par le tunnel. Un
journaliseur d'alertes minimal (`alert-logger`) recoit les notifications d'Alertmanager et les ecrit
dans Loki, ce qui donne une trace de chaque alerte sans service de messagerie externe.

Les metriques du pipeline (`push-metrics.py`) sont poussees a la fin de chaque execution : duree,
resultat, nombre de violations par etape. Elles alimentent le tableau de bord du pipeline et la regle
`PolicyViolationsBlocked`.

Extrait de la regle de derive :

```yaml
- alert: ConfigurationDriftDetected
  expr: max by (environment, source) (badger_drift_resources) > 0
  labels: { severity: critical, controle: CTL-DRF-01 }
  annotations:
    summary: "Derive de configuration : {{ $value }} ressource(s) en ecart"
- alert: DriftDetectorSilent
  expr: (time() - max(badger_drift_last_run_timestamp)) > 900
  labels: { severity: warning, controle: CTL-DRF-01 }
```

La seconde regle repond a la menace M17 : un attaquant qui desactive la detection declenche une alerte
par l'absence meme de signal. L'installation complete sur la VM k3s-cloud, avec les exporters des
cinq machines et le syslog OPNsense, est a la charge du membre B dans le laboratoire complet.

### 3.1.7 Serverless et assistance IA

Trois fonctions Lambda (Python 3.12, 256 Mo) sont deployees par Terraform sur Floci, ou elles
s'executent dans de vrais conteneurs.

| Fonction | Declencheur | Traitement | Sortie |
|---|---|---|---|
| `drift-detector` | EventBridge toutes les 10 minutes | lit l'etat Terraform, extrait les attributs de securite attendus, observe les ressources par l'API | rapport S3, metriques, alerte SNS si ecart |
| `evidence-collector` | notification S3 sur chaque `manifest.json` | verifie l'empreinte SHA-256 de chaque fichier du lot | index des lots dans S3 |
| `alert-enricher` | message SNS | classification et explication par Ollama | fiche d'incident S3 |

Coeur de la fonction de derive : les attentes sont deduites de l'etat lui-meme, ce qui evite de
dupliquer la liste des ressources.

```python
def expected_from_state(state):
    expected = {"security_groups": {}, "buckets": {}, "instances": {}}
    for res in state.get("resources", []):
        for inst in res.get("instances", []):
            attrs = inst.get("attributes", {})
            if res["type"] == "aws_security_group":
                expected["security_groups"][attrs["id"]] = {
                    "name": attrs.get("name"), "admin_open": False}
            elif res["type"] == "aws_s3_bucket":
                expected["buckets"][attrs["bucket"]] = {
                    "public_blocked": True, "encrypted": True}
            elif res["type"] == "aws_instance":
                expected["instances"][attrs["id"]] = {
                    "imdsv2": True, "public_ip": False}
    return expected
```

La chaine complete a ete observee sur le scenario S4 : ecart signale par la fonction deux secondes
apres l'injection, alerte SNS, puis fiche d'incident ecrite par `alert-enricher` avec la
classification, la gravite et l'explication du modele local (`tests/resultats/incidents/`).
`evidence-collector` a verifie les neuf fichiers du lot de preuves depose par `evidence-bundle.sh` et
a mis a jour l'index des lots. Le modele Qwen 2.5 3B repond en 20 a 60 secondes par constat sur le
processeur du poste (61 s pour la fiche S4) ; cette latence est acceptable pour un commentaire de pull
request ou une fiche d'incident, pas pour une interaction en temps reel.

Extrait de la fiche d'incident S4 (enrichissement) :

```json
{"classification": "securite", "gravite": "critique",
 "explication": "Le port 22 est ouvert a Internet, ce qui peut permettre a des attaquants
  d'acceder a des systemes vulnerables. Il est crucial de fermer ce port.",
 "action": "Fermez le port 22 dans le groupe de securite AWS.",
 "latence_secondes": 60.7, "modele": "qwen2.5:3b", "decision_automatique": false}
```

Le commentaire de pull request (`ai-triage.py`) lit les rapports SARIF de Checkov et Trivy et les
resultats Conftest, retire les adresses IP et les secrets, limite le nombre de constats detailles,
associe chaque constat au controle du catalogue et demande au modele une explication et une
correction en francais. Le commentaire precise qu'il est produit par un modele local et qu'il n'a
aucune valeur de decision.

### 3.1.8 Gouvernance as code et preuves

Le catalogue compte 21 controles dans dix domaines, tous au statut « implemente », et le registre onze
risques. La matrice generee donne pour chaque controle ses correspondances (ISO/IEC 27001:2022, CIS,
NIST SP 800-53, DNSSI, loi 05-20), sa mise en oeuvre, sa preuve et ses scenarios ; la vue par
referentiel liste, pour chaque mesure normative, les controles qui la couvrent. Le script de
verification des politiques refuse en CI toute politique sans controle, sans references ou sans tests,
et tout controle sans mise en oeuvre.

Le lot de preuves construit sur le poste (`preuves-lab-20261116T020346Z-runlocal`) contient neuf
fichiers : le resultat des tests post-deploiement, les huit derniers resultats de scenarios et le
manifeste. Hors GitHub Actions la signature cosign est ignoree (pas d'identite OIDC) et seules les
empreintes sont produites ; dans le pipeline, le manifeste est signe sans cle. Le lot est archive dans
le bucket de preuves (versionne, verrouille 365 jours) et indexe par `evidence-collector` :

```json
{"lot": "preuves-lab-20261116T020346Z-runlocal", "environnement": "lab",
 "execution": "local", "commit": "18207c61...", "fichiers": 9, "integre": true,
 "verifie_le": "2026-11-16T02:03:54Z", "controle": "CTL-GOV-02"}
```

## 3.2 Protocole de test

Chaque scenario est un script de `tests/scenarios/` qui journalise trois horodatages (injection,
detection, correction) et le mecanisme de detection, puis ecrit un fichier JSON. Le rapport
`tests/resultats/scenarios/rapport.md` est genere a partir de ces fichiers et conserve la derniere
execution de chaque scenario. Les scenarios travaillent dans des clones ou fichiers temporaires afin
que l'historique du depot ne contienne jamais l'element non conforme.

| Scenario | Injection | Mecanisme attendu | Critere de reussite |
|---|---|---|---|
| S1 | cle d'acces factice commitee dans un clone temporaire | Gitleaks sur l'historique (etape 2) | code de retour non nul, cle identifiee |
| S2 | fichier Terraform ajoutant une regle 22/tcp depuis 0.0.0.0/0 a `lab` | Checkov (etape 3), politique `sg_no_admin_from_internet` (etape 5) | `deny` sur le plan, aucune ressource appliquee |
| S3 | image reconstruite avec PyYAML 5.1 (CVE-2020-1747, CVSS 9.8) | Trivy image (etape 4) | code de retour non nul sur CRITICAL corrigeable, image non poussee |
| S4 | port 22 ouvert a Internet par l'API, hors Terraform ; regle OPNsense sans prefixe | `drift-detector`, `opnsense-drift.py` | ecart signale, alerte publiee, delai < 15 min |
| S5 | pod `privileged` avec `hostPID` applique sur le cluster | Conftest (CI), Kyverno (admission) | admission refusee, pod inexistant |

Chaque scenario se termine par une correction automatique (suppression de l'element injecte) et par la
verification que l'etat est revenu a la normale. Le critere global du cahier des charges est « cinq
scenarios detectes et bloques ».

## 3.3 Resultats des scenarios

Synthese des executions sur le poste (`tests/resultats/scenarios/rapport.md`, annexe C) :

| Scenario | Mecanisme de detection | Delai injection, detection | Resultat sur le poste | Laboratoire complet |
|---|---|---|---|---|
| S1 cle factice commitee | Gitleaks (pre-commit, etape 2) | 3 s | detecte et bloque | identique |
| S2 port 22 ouvert a Internet | Checkov (etape 3), politique Rego (etape 5) | 453 s (plan Terraform compris) | detecte et bloque | identique |
| S3 image avec CVE critique (PyYAML 5.1, CVE-2020-1747) | Trivy (etape 4), 3 CVE critiques corrigeables | 30 s | detecte et bloque | identique |
| S4 regle de pare-feu manuelle | drift-detector (cloud), fiche d'incident en 61 s ; workflow drift (OPNsense, hors ligne) | 2 s | detecte et bloque | delai reel a mesurer (planification 10 min) |
| S5 pod privilegie | Kyverno (admission), Conftest (CI) | moins de 1 s | detecte et bloque sur k3d | a rejouer sur k3s-cloud |

Observations par scenario :

- **S1.** Gitleaks identifie la cle factice (prefixe `AKIA`) dans l'historique du clone temporaire ;
  la regle d'or du cahier des charges est appliquee : la cle est consideree comme compromise et doit
  etre revoquee chez le fournisseur meme si elle est retiree du depot.
- **S2.** Le message de la politique designe la ressource exacte
  (`aws_vpc_security_group_ingress_rule.s2_ssh_internet ouvre le port 22 a 0.0.0.0/0`) et le controle
  (CTL-NET-01). Le delai de 453 s est domine par le `terraform plan` sur l'emulateur ; l'evaluation
  Conftest elle-meme dure moins d'une seconde.
- **S3.** La premiere version du scenario reposait sur une image de base en fin de vie ; Trivy ne
  signalait rien car le pipeline ignore les CVE sans correctif. Le scenario a ete reecrit avec une
  dependance ancienne dont la CVE est corrigee, ce qui correspond au cas reel d'un developpeur qui
  epingle une vieille version. L'echec de la premiere version est conserve dans les resultats.
- **S4.** La fonction a signale l'ecart au premier appel apres l'injection, publie l'alerte SNS, et
  la fiche d'incident enrichie a ete ecrite 61 s plus tard. Le volet pare-feu a ete teste hors ligne
  (export OPNsense modifie) : `opnsense-drift.py` identifie la regle sans prefixe `badger:`. La mesure
  reelle en laboratoire complet (regle creee dans l'interface OPNsense, attente de l'alerte) reste a
  faire par le membre B.
- **S5.** Le pod n'a jamais existe : Kyverno refuse l'admission avec le message de la politique
  (`[CTL-K8S-01] Les conteneurs privilegies sont interdits`), et Conftest avait signale `privileged`
  et `hostPID` sur le manifeste avant meme le `kubectl apply`.

## 3.4 Indicateurs mesures

| Indicateur | Cible | Mesure |
|---|---|---|
| Scenarios detectes et bloques | 5 sur 5 | 5 sur 5 sur le poste (S4 volet pare-feu hors ligne) |
| Secrets en clair dans l'historique Git | 0 | 0 (Gitleaks sur l'historique complet a chaque execution) |
| Delai de detection d'une derive | < 15 min | planification toutes les 10 min, detection en 2 s a l'execution |
| Politiques testees et documentees | 10 | 14 (11 Rego, 3 Kyverno), 57 tests |
| Controles catalogues et implementes | | 21 sur 21, 11 risques, criticite cumulee de 100 a 29 |
| Ressources Terraform gerees | | 67 sur `lab`, etat distant verrouille |
| Tests post-deploiement | | 11 sur 11 |
| Amelioration du score CIS | +30 points | a mesurer en laboratoire (Lynis avant et apres) |
| Reproductibilite | une commande | `make bootstrap` (semaine 6) |
| Cout | 0 | 0, aucun compte cloud, aucune carte bancaire |

## 3.5 Analyse critique et limites

- **Emulation du cloud.** Floci reproduit les API mais pas la facturation, les quotas ni les
  comportements de plateforme (IMDS reel, AMI). L'identifiant d'AMI est parametre et ignore dans les
  changements ; le durcissement reel est fait par Ansible sur les VMs.
- **Tunnel sur un seul hote.** La cryptographie et la supervision sont reelles, la latence Internet et
  la traversee de NAT ne le sont pas.
- **Faux positifs.** Checkov a signale dix ecarts non pertinents pour le laboratoire (replication
  inter-regions, notifications S3, lien inter-modules non suivi) ; chacun est justifie par un
  commentaire `checkov:skip` dans le code, ce qui est en soi une decision de gouvernance tracee.
- **Approbation de production.** Le mecanisme par issue depend d'une action tierce ; les relecteurs
  natifs seront actives avec GitHub Pro (Student Pack).
- **Assistance IA.** Un modele de 3 milliards de parametres sur processeur produit des explications
  utiles mais parfois generiques, comme le montre la fiche S4 ; la latence (20 a 60 s par constat)
  impose une limite de constats par commentaire. Une comparaison avec un service heberge n'a pas ete
  retenue pour des raisons de confidentialite, elle est proposee en perspective.
- **Detection de derive.** Le detecteur cloud ne couvre que les attributs de securite choisis ; le
  `terraform plan` planifie couvre toutes les ressources gerees mais pas les ressources creees hors
  Terraform (couvertes partiellement par la comparaison OPNsense).
- **Scenario S3.** Il depend de la base de donnees de vulnerabilites du jour : une dependance choisie
  aujourd'hui peut ne plus porter de CVE critique corrigeable demain ; le scenario journalise la
  version de la base utilisee.
- **Laboratoire complet.** Les mesures qui exigent les VMs (score CIS, delai S4 reel, S5 sur
  k3s-cloud, journaux OPNsense) sont planifiees mais non encore realisees au moment de cette version ;
  elles sont listees dans `docs/suivi/actions-utilisateur.md`.

## 3.6 Bilan de la realisation par rapport au cahier des charges

| Exigence du guide | Etat | Preuve |
|---|---|---|
| Modules Terraform et etat distant verrouille | fait | `infra/terraform/`, bucket `badger-tfstate`, `.tflock` |
| Durcissement CIS Level 1 mesure par Lynis | roles faits, mesure en laboratoire | `infra/ansible/roles/cis_level1`, `lynis.yml` |
| Sept etapes dans l'ordre impose | fait | `ci.yml`, `deploy.yml`, figure 2.3 |
| Au moins dix politiques avec tests positifs et negatifs, reliees a CIS et ISO 27001 | fait, 14 | `policies/`, inventaire genere |
| Controleur d'admission Kubernetes | fait, Kyverno CEL | `policies/kubernetes/kyverno/` |
| Vault : OIDC, identifiants dynamiques, injection, rotation | fait, moteur base a connecter en laboratoire | `infra/vault/` |
| Prometheus, Loki, Grafana, Alertmanager | fait, installation sur k3s-cloud a faire | `monitoring/` |
| Derive detectee en moins de 15 minutes | fait, 10 minutes | `drift.yml`, `drift-detector` |
| Cinq scenarios injectes et mesures | fait sur le poste | `tests/resultats/scenarios/` |
| STRIDE, au moins douze menaces | fait, 17 | `docs/architecture/menaces-stride.md` |
| Matrice de controles | fait, generee | `governance/matrice-controles.md` |
| Comptes rendus hebdomadaires | fait | `docs/suivi/semaine-0N.md` |
| Aucun secret dans le depot, aucun force push | fait | Gitleaks, protection documentee |
