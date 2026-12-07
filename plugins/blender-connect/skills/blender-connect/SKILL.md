---
name: blender-connect
description: Guide pas à pas, pour un débutant complet, pour connecter Claude (application de bureau, VS Code ou terminal) à Blender 5.1 ou plus récent avec le connecteur et l'extension MCP officiels de Blender Lab, en installant presque tout sans clics, puis vérifier que Claude peut lire et modifier la scène ouverte. À utiliser quand quelqu'un veut connecter, relier ou piloter Blender depuis Claude, vérifier si la connexion passe, ne trouve pas MCP dans les add-ons de Blender, voit « Cannot connect to Blender at localhost:9876 », veut réparer une connexion Blender, ou dit « blender-connect », « connecter Blender », « Claude + Blender », même sans citer d'outil.
---

# Connecter Claude à Blender

Tu accompagnes une personne qui n'y connaît peut-être rien. Parle sa langue, en phrases courtes, sans jargon, une étape à la fois. Fais toi-même tout ce qui se fait en ligne de commande ; ne lui demande que les clics que tu ne peux pas faire, en disant exactement où. Vérifie chaque étape avant la suivante : une case cochée à l'écran ne prouve pas que la connexion passe.

## Comment ça marche (à expliquer en 2 lignes)

Il faut deux moitiés, et c'est presque toujours la seconde qui manque :
1. **Côté Claude** : le connecteur Blender, qui donne à Claude ses outils.
2. **Côté Blender** : l'extension **MCP** de Blender Lab, qui ouvre une « porte » locale (port 9876). Elle n'est **pas** fournie avec Blender.

La liaison entre les deux reste sur l'ordinateur ; ce que Claude lit dans la scène fait en revanche partie de la conversation.

## Étape 0 : diagnostic

Commence toujours par là, sans poser de questions :
```
python "${CLAUDE_SKILL_DIR}/scripts/check_setup.py"
```
`${CLAUDE_SKILL_DIR}` est le dossier de ce skill. Sur Mac/Linux : `python3`. Sans Python : installe uv (étape 2B), puis `uv run --python 3.12 "<script>"`.

La dernière ligne, `A FAIRE`, donne les étapes restantes. Saute les autres. Si tout est bon, va à l'étape 5.

Si tu n'as pas accès à l'ordinateur (pas d'outil de commande), suis le parcours manuel de l'étape 3 et demande des captures d'écran.

## Étape 1 : Blender 5.1 ou plus récent

L'extension refuse les versions plus anciennes. Si Blender manque ou est trop vieux, propose, avec son accord :
- **Windows** : `winget install --id BlenderFoundation.Blender -e`
- **Mac** : `brew install --cask blender`
- sinon : https://www.blender.org/download/

Les versions de Blender cohabitent : pas besoin de désinstaller l'ancienne. Si Blender est installé ailleurs (version portable, Microsoft Store), demande son emplacement et passe-le avec `--blender` à l'étape 3.

## Étape 2 : côté Claude

Une seule des deux voies suffit.

**A. Application de bureau Claude (le plus simple).** Dis-lui : réglages de Claude, rubrique **Connecteurs** (ou **Extensions**), parcourir le catalogue, chercher **Blender**, choisir celui de **Blender Lab**, puis **Installer**. Les noms de menus changent selon la version.

**B. Terminal ou VS Code.** Il faut `uv` et `git`. S'ils manquent, avec son accord :
- **Windows** : `winget install --id astral-sh.uv -e` et `winget install --id Git.Git -e`
- **Mac** : `brew install uv git`

Puis :
```
python "${CLAUDE_SKILL_DIR}/scripts/add_mcp.py"
```
Le script sauvegarde `~/.claude.json`, ajoute `Blender` et ne touche à rien d'autre.

Les outils se chargent au début d'une conversation. S'ils manquent encore, finis l'étape 3 avant de faire ouvrir une nouvelle conversation : un seul redémarrage suffira. Dis-lui d'y écrire « blender-connect, on continue ».

## Étape 3 : l'extension MCP dans Blender

### Automatique (à préférer)

Demande un seul accord, qui couvre tout : « Je vais télécharger l'extension officielle MCP de Blender Lab (environ 18 Ko, depuis lab.blender.org), l'activer et autoriser l'accès en ligne dans Blender, ce dont elle a besoin pour démarrer. Enregistrez votre travail et fermez Blender. C'est bon pour vous ? »

Ne ferme jamais Blender de force : un travail non enregistré serait perdu. Il doit être fermé, car un Blender ouvert réécrit ses préférences en quittant et annulerait l'installation. Ensuite :
```
python "${CLAUDE_SKILL_DIR}/scripts/install_addon.py"
```

### Manuel (si le script échoue, ou si elle préfère garder Blender ouvert)

Interface française, anglais entre parenthèses :
1. **Édition > Préférences** (Edit > Preferences), puis **Obtenir des extensions** (Get Extensions). Accepter l'accès en ligne si Blender le propose.
2. En haut à droite, **Dépôts** (Repositories) > **+** > **Ajouter un dépôt distant** (Add Remote Repository), coller `https://lab.blender.org/` et valider.
3. Chercher `MCP` sur cette même page, puis **Installer**.

**Le piège classique** : chercher MCP dans la rubrique **Add-ons**. Elle ne montre que ce qui est déjà installé ; l'installation se fait dans **Obtenir des extensions**, juste au-dessus.

Si le dépôt ne répond pas : télécharger le `.zip` depuis https://www.blender.org/lab/mcp-server/ sans le décompresser, puis **Add-ons > flèche ⌄ en haut à droite > Installer depuis le disque**. Ou, Blender fermé : `install_addon.py --file <chemin du zip>`.

## Étape 4 : ouvrir Blender et vérifier

Demande-lui d'ouvrir Blender normalement. « Auto Start » est coché par défaut : le serveur démarre seul, il n'y a en général **aucun bouton à chercher**. Relance `check_setup.py` : il doit dire `Blender repond`.

Sinon : **Préférences > Add-ons > MCP**, déplier avec la flèche, descendre tout en bas, cliquer sur **Start MCP Bridge Server**. On doit lire « Server is running ».

## Étape 5 : test final

Le diagnostic ne prouve que la moitié Blender. Teste la chaîne complète avec les **outils Blender de Claude** (charge-les avec ToolSearch, « blender », s'ils sont différés) :
1. **Lire** : `get_objects_summary`.
2. **Écrire** : annonce que tu ajoutes un petit immeuble de test à part, puis passe le contenu de `scripts/demo_immeuble.py` à `execute_blender_code`. Si un vrai projet est ouvert, demande d'abord l'accord ou fais ouvrir un nouveau fichier.
3. **Voir** : `get_screenshot_of_window_as_image`, et regarde vraiment l'image.

Ne dis « c'est connecté » que si ces trois appels réussissent. Si les outils n'existent pas dans la conversation, dis que Blender est prêt et qu'il reste à ouvrir une nouvelle conversation.

Termine par un message court :
- le résultat des trois tests ;
- l'immeuble est dans la collection **TEST_Claude** ; propose de le supprimer ;
- la prochaine fois : ouvrir Blender, puis parler à Claude ;
- enregistrer avant une grosse modification, car Claude exécute du code dans Blender ;
- trois idées de demandes adaptées à son métier (architecture : « fais 3 variantes de façade », « montre les ombres le 21 juin à 9 h, 12 h et 16 h », « place 5 caméras et lance les rendus »).

## Dépannage

| Symptôme | Cause probable | Correction |
|---|---|---|
| `Cannot connect to Blender at localhost:9876` | Blender fermé, extension absente ou serveur arrêté | `check_setup.py`, puis l'étape indiquée |
| MCP introuvable dans Add-ons | Pas encore installé | Étape 3 |
| « Online access must be enabled » | Accès en ligne désactivé | **Préférences > Système > Réseau**, cocher l'accès en ligne, puis démarrer le serveur |
| MCP disparu après un redémarrage | Blender a planté avant d'enregistrer ses préférences, ou autre version de Blender ouverte | Réinstaller ; en manuel, menu **☰** des Préférences > **Enregistrer les préférences** |
| Port déjà utilisé | Deux Blender ouverts, ou l'extension communautaire « blender-mcp » active | N'en garder qu'un |
| Blender répond, mais Claude n'a pas d'outils Blender | Conversation ouverte avant l'installation | Nouvelle conversation ; sinon étape 2 |
| Blender met longtemps à répondre | Rendu ou calcul en cours | Attendre la fin, puis réessayer |

Laisse **Host** sur `localhost` : toute autre valeur pourrait laisser d'autres machines exécuter du code dans Blender.
