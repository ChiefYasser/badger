# Conception de l'application

Ce document explique les decisions, pas le code. Il doit permettre de defendre chaque choix devant
un jury, y compris les choix qui ont ete ecartes.

## 1. Perimetre

L'application est une plateforme GRC : referentiels, evaluation de la conformite, registre des
risques, et liaison aux preuves produites par la chaine de deploiement. La premiere brique livree
est l'authentification, parce que tout le reste se trouve derriere elle.

Le scenario est celui du projet : une societe de services financiers a Casablanca, soumise a la
loi 05-20 et aux directives de la DGSSI, qui doit demontrer la maitrise de ses configurations.

## 2. Pourquoi la bibliotheque standard

Le pipeline du projet bloque toute image portant une vulnerabilite critique corrigeable. Chaque
dependance ajoutee devient donc une source potentielle de blocage de nos propres deploiements,
pendant la periode ou nous devons soutenir le projet.

Un cadre web classique apporte une dizaine de paquets transitifs. La bibliotheque standard fournit
deja le serveur HTTP, scrypt, HMAC, les comparaisons a temps constant et le tirage aleatoire
cryptographique. Il reste trois dependances : PostgreSQL, le QR code, les polices.

Ce n'est pas un refus des cadres, c'est une consequence de notre propre politique de securite. Un
jury peut le verifier dans `requirements.txt` et dans le resultat du scan d'images.

## 3. Mots de passe

scrypt plutot que bcrypt ou PBKDF2, parce que scrypt demande de la memoire autant que du calcul,
ce qui rend une attaque par materiel specialise nettement plus couteuse.

Parametres : N = 2^14, r = 8, p = 2. La memoire vaut 128 x N x r, soit environ 16 Mio par calcul.
C'est le minimum recommande par l'OWASP et le plafond raisonnable pour un conteneur limite a
256 Mio qui doit traiter plusieurs connexions en parallele. Le cout processeur est double par
p = 2 plutot qu'en augmentant N, ce qui renforce le calcul sans toucher a l'empreinte memoire.

Une contrainte decouverte a l'execution : OpenSSL refuse scrypt au-dela de 32 Mio sauf si
`maxmem` est fourni explicitement. Le premier jeu de parametres, N = 2^15, echouait a l'amorcage.
Le parametre est maintenant transmis et documente dans `auth.py`.

Exigence de longueur de douze caracteres, sans regle de composition, conformement au NIST
SP 800-63B qui montre que les regles de composition produisent des mots de passe previsibles.

## 4. Second facteur

TOTP plutot que SMS ou courriel. Le SMS est vulnerable au detournement de carte SIM et depend d'un
operateur ; le courriel ramene le facteur au meme canal que la reinitialisation du mot de passe,
ce qui le rend caduc. TOTP est hors bande, gratuit, et compatible avec toutes les applications
courantes.

SHA-1 et non SHA-256, malgre les apparences. La RFC 6238 autorise les deux, mais les applications
grand public ne lisent fiablement que SHA-1 dans l'URI d'enrolement. La faiblesse de SHA-1 concerne
la resistance aux collisions, propriete qui n'intervient pas dans HMAC pour un secret de 160 bits
et un code de six chiffres valable trente secondes. Choisir SHA-256 aurait casse l'enrolement pour
une amelioration nulle en pratique.

Anti-rejeu : le pas de temps consomme est enregistre par utilisateur et un code deja utilise est
refuse, meme dans sa fenetre de validite. Sans cela, un code intercepte reste utilisable pendant
une minute.

Tolerance d'un pas de part et d'autre, soit quatre-vingt-dix secondes de fenetre totale, pour
absorber la derive d'horloge des telephones sans elargir inutilement la surface d'attaque.

## 5. Sessions

Sessions cote serveur plutot que jeton signe. Un jeton signe ne se revoque pas avant son
expiration ; une session en base se supprime. Pour une plateforme d'audit, pouvoir fermer
immediatement une session compte davantage que l'economie d'une requete.

La base ne stocke que l'empreinte SHA-256 du jeton. Une lecture de la table `sessions` ne permet
donc pas d'usurper une session, ce qui repond a la menace de divulgation de la base.

Deux etats : `mfa_attente` apres le mot de passe, valable cinq minutes et ne donnant acces qu'a la
page de verification, puis `authentifie` apres le second facteur, valable une heure. Un mot de
passe correct seul ne donne acces a rien.

## 6. Identifiants de base de donnees

Vault emet un compte PostgreSQL different chaque heure. Deux consequences de conception.

Les identifiants sont relus a chaque connexion et jamais mis en cache, car l'agent Vault reecrit
le fichier avant l'expiration du bail.

Une connexion par requete plutot qu'un pool. Un pool survivrait au bail et echouerait a la
rotation, panne qui surviendrait une heure apres la mise en service, c'est-a-dire au pire moment.

Le schema appartient a un role partage, `badger_app`, accorde a chaque identifiant dynamique.
Sans ce role commun, les tables creees sous un bail deviendraient inaccessibles au bail suivant.
C'est l'erreur la plus facile a commettre avec des identifiants tournants, et elle ne se manifeste
qu'au bout d'une heure.

## 7. Interface

Direction visuelle sombre et technique, avec un seul accent ambre. Ce n'est pas un gout : une
console de securite consultee longuement fatigue moins en sombre, et un accent unique laisse la
couleur signifier quelque chose plutot que decorer.

Composition en deux colonnes : contexte permanent a gauche, action a droite. Une carte centree
aurait fonctionne, mais elle n'aurait rien dit du produit. Le panneau de gauche rappelle en
permanence ce que la plateforme protege et par quels moyens.

Polices IBM Plex Sans et Mono, servies par l'application elle-meme. Un service de polices distant
serait injoignable, le conteneur n'ayant aucune sortie Internet, et constituerait une requete vers
un tiers sur une page d'authentification. Les fichiers pesent 180 Kio et sont sous licence SIL
Open Font License.

Aucun style ni script en ligne, pour que la politique de securite du contenu puisse se passer de
`unsafe-inline`. C'est contraignant a ecrire et cela retire une classe entiere d'attaques par
injection de script.

Les commentaires de conception presents dans les gabarits sont retires au chargement : ils
expliquent nos choix au relecteur du code, pas au navigateur d'un visiteur.

## 8. Ce qui a ete ecarte

**Un cadre web.** Rejete pour la surface de dependances, voir section 2.

**Une authentification par fournisseur externe.** Deleguer a un fournisseur d'identite aurait
supprime la gestion des mots de passe, mais aurait ajoute une dependance reseau sortante que la
politique reseau du projet interdit, et aurait retire du projet la demonstration des controles
d'authentification eux-memes.

**Les codes de secours.** Utiles en production, volontairement absents ici : ils demandent un
stockage hache, une procedure de regeneration et une interface d'administration. Ils figurent dans
la suite plutot que livres a moitie.

**WebAuthn.** Techniquement superieur au TOTP, mais exige un materiel que le jury n'aura pas le
jour de la soutenance, et une origine HTTPS stable. TOTP se demontre avec un telephone.

## 9. Verification

Le parcours complet est teste : en-tetes de securite, refus avant authentification, message
identique pour un compte inconnu et un mot de passe faux, pose du cookie, enrolement, code errone,
jeton anti-CSRF forge, rejeu d'un code consomme, deconnexion et invalidation de la session.
Vingt-cinq controles, tous passes, contre l'image reelle construite avec le Dockerfile du depot.

Deux defauts ont ete trouves par ce test et par la relecture des captures, puis corriges : le QR
code etait absent parce que le redacteur SVG ecrit des octets et qu'une exception avalee en
silence masquait l'echec, et le panneau de gauche laissait trois cent quatre-vingt-dix pixels de
vide par un effet de `space-between`.
