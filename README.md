# BADGER GRC, application web

Plateforme de gouvernance, risque et conformite : audits, evaluation de la conformite aux
referentiels et registre des risques, relies aux preuves signees produites par la chaine de
deploiement du projet.

Cette branche ne contient que l'application web, son architecture et sa conception. La chaine
DevSecOps (Terraform, Ansible, politiques, pipeline, supervision) vit sur la branche `lagrini`.

Projet de Fin d'Annee 5IIR, EMSI 2026/2027. Mohamed Abdellah LAGRINI et Yasser NMAR,
encadrante Pr. Hafssa NACIRI.

## Etat actuel

L'authentification a deux facteurs est realisee et testee. Les modules d'evaluation des
referentiels et le registre des risques restent a construire : ils se brancheront derriere cette
authentification.

## Connexion

![Page de connexion](docs/captures/app-01-connexion.png)

Le panneau de gauche porte le contexte permanent, la colonne de droite porte l'action. Le message
d'erreur est volontairement identique pour un compte inconnu et un mot de passe faux, afin de ne
jamais reveler l'existence d'un compte.

## Enrolement du second facteur

![Enrolement du second facteur](docs/captures/app-03-enrolement.png)

A la premiere connexion, le serveur genere un secret de 160 bits, l'affiche une seule fois sous
forme de QR code et de texte, et exige un premier code valide avant d'activer le second facteur.
Le QR est produit dans l'application : le conteneur n'a aucune sortie Internet.

## Verification et session

![Verification du second facteur](docs/captures/app-04-second-facteur.png)

![Tableau de bord](docs/captures/app-05-tableau-de-bord.png)

Le tableau de bord rend visible ce que la chaine garantit : le compte PostgreSQL du bail Vault en
cours, l'age de ce bail et le journal d'authentification.

## Architecture

![Chaine d'authentification](docs/architecture-authentification.png)

Le schema est genere par `docs/schema-authentification.py` : le contenu technique est declare en
tete du script, la mise en forme vit dans des constantes separees, et le PNG est rendu depuis le
SVG. Modifier une etape ne demande pas de redessiner la figure.

## Mesures de securite

| Mesure | Mise en oeuvre | Reference |
|---|---|---|
| Mots de passe | scrypt, N=2^14, r=8, p=2, sel unique de 16 octets, verification a temps constant | RFC 7914, OWASP |
| Second facteur | TOTP, SHA-1, six chiffres, fenetre de 30 s, tolerance d'un pas | RFC 6238 |
| Anti-rejeu | le pas consomme est enregistre, un code deja utilise est refuse | RFC 6238 section 5.2 |
| Sessions | cote serveur, la base ne stocke que l'empreinte SHA-256 du jeton | |
| Cookie | HttpOnly, SameSite=Strict, Secure derriere TLS, duree d'une heure | |
| Ticket intermediaire | apres le mot de passe, une session `mfa_attente` de cinq minutes ne donne acces qu'a la verification | |
| Anti-CSRF | jeton par session, compare a temps constant, session detruite si absent | |
| Verrouillage | cinq echecs consecutifs, quinze minutes de blocage | CIS Controls 5.2 |
| Enumeration | message unique et calcul factice pour egaliser les temps de reponse | |
| Journal | chaque evenement d'authentification en base et sur la sortie standard | |
| En-tetes | CSP sans `unsafe-inline`, HSTS, X-Frame-Options, Referrer-Policy, Permissions-Policy | |
| Injection SQL | requetes parametrees exclusivement | |
| Secrets | aucun identifiant dans l'image ni dans les manifestes, tout vient de Vault | |

## Dependances

Trois seulement, toutes en Python pur, pour garder une surface d'attaque minimale au scan
d'images du pipeline :

| Paquet | Role | Licence |
|---|---|---|
| `psycopg[binary]` | acces PostgreSQL | LGPL |
| `segno` | QR code d'enrolement | BSD |
| IBM Plex Sans et Mono | polices servies localement | SIL Open Font License |

La cryptographie, le serveur HTTP et le TOTP utilisent la bibliotheque standard. Aucun composant
cryptographique tiers n'est a surveiller.

## Essai local

PostgreSQL en conteneur, puis l'application construite avec son vrai Dockerfile :

```bash
docker network create badger-net
docker run -d --name badger-pg --network badger-net \
  -e POSTGRES_PASSWORD=essai -e POSTGRES_DB=badger -e POSTGRES_USER=badger_admin \
  postgres:16-alpine
docker exec badger-pg psql -U badger_admin -d badger -c "CREATE ROLE badger_app;"

mkdir -p /tmp/badger-vault
echo '{"username": "badger_admin", "password": "essai"}' > /tmp/badger-vault/db.json

docker build -t badger-grc:essai app/
docker run -d --name badger-grc --network badger-net -p 8099:8080 \
  --read-only --tmpfs /tmp:size=16m --user 10001 --cap-drop ALL \
  -v /tmp/badger-vault/db.json:/vault/secrets/db.json:ro \
  -e DB_HOST=badger-pg -e COOKIE_SECURE=0 \
  -e BADGER_ADMIN_EMAIL=vous@exemple.ma \
  -e BADGER_ADMIN_NAME="Votre Nom" \
  -e BADGER_ADMIN_PASSWORD='choisissez-un-mot-de-passe-long' \
  badger-grc:essai
```

Puis ouvrir `http://localhost:8099`. Le mot de passe d'amorcage vient de l'environnement : il n'y a
aucun compte par defaut dans le code.

Le schema d'architecture se regenere avec `python3 docs/schema-authentification.py`.

## Variables d'environnement

| Variable | Defaut | Role |
|---|---|---|
| `DB_HOST`, `DB_PORT`, `DB_NAME` | `127.0.0.1`, `5432`, `badger` | base PostgreSQL |
| `DB_CREDS_FILE` | `/vault/secrets/db.json` | fichier d'identifiants injecte par Vault |
| `DB_SHARED_ROLE` | `badger_app` | role proprietaire du schema, partage entre les baux |
| `COOKIE_SECURE` | `1` | mettre a `0` pour un essai local en HTTP |
| `BADGER_ENV`, `BADGER_VERSION` | `lab`, `2.0` | affiches dans le pied du panneau |
| `BADGER_ADMIN_EMAIL`, `_NAME`, `_PASSWORD` | vide | compte cree au premier demarrage si fourni |

## Structure

```
app/
  app.py          routes, rendu des pages, en-tetes de securite
  auth.py         scrypt, TOTP, jetons, verrouillage
  db.py           schema et acces PostgreSQL, requetes parametrees
  static/         gabarits HTML, feuille de style, script, polices
  k8s/            manifestes de deploiement
docs/
  schema-authentification.py   generateur du schema
  captures/                    captures des pages
```

## Integration dans la chaine

Pour deployer cette application depuis le pipeline de la branche `lagrini`, trois references de
chemin doivent pointer vers `app/` au lieu de `app/demo/` : le contexte de construction dans
`.github/workflows/ci.yml`, la cible `k8s-test` du `Makefile` et `scripts/setup/k3d-up.sh`.
La limite memoire du deploiement doit aussi passer de 128 Mio a 256 Mio, le calcul scrypt
demandant environ 16 Mio par connexion simultanee.

## Suite

Evaluation des exigences par referentiel, registre des risques avec matrice avant et apres
traitement, liaison d'une evaluation au lot de preuves signe qui la justifie, puis assistance par
modele local pour rediger les axes d'amelioration.
