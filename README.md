# blender-connect

Un skill Claude Code qui vous guide **pas à pas** pour connecter Claude à **Blender**, même si vous n'y connaissez rien. Une fois la connexion faite, vous parlez à Claude et il travaille dans votre scène ouverte : « crée un volume R+3 de 12 × 18 m », « fais 3 variantes de façade », « montre les ombres le 21 juin à 9 h, 12 h et 16 h »…

Il s'appuie sur les outils gratuits et officiels de **Blender Lab** : le [serveur MCP et son extension](https://www.blender.org/lab/mcp-server/) ([code source](https://projects.blender.org/lab/blender_mcp)).

La liaison entre Claude et Blender reste sur votre ordinateur. Ce que Claude lit dans votre scène fait en revanche partie de votre conversation avec lui.

## Ce qu'il vous faut

- **Claude Code**, installé et connecté (application de bureau, extension VS Code ou terminal) ;
- **Blender 5.1 ou plus récent**. S'il manque, Claude vous propose de l'installer.

## Ce qui a été testé

- **Testé** : Windows 11, Blender 5.3, application de bureau Claude. L'installation automatique a été testée dans un profil Blender vierge, avec une copie locale de l'extension.
- **Prévu, mais pas encore testé** : Mac, Linux, et la connexion complète depuis VS Code ou un terminal.

Vos retours sont les bienvenus dans l'onglet *Issues*.

## Installation

### Option A : en plugin (recommandé)

Dans Claude Code, tapez :

```
/plugin marketplace add radjinisrin-spec/blender-connect
/plugin install blender-connect@blender-connect
```

### Option B : à la main

Copiez le dossier `plugins/blender-connect/skills/blender-connect` dans :

- **Windows** : `C:\Users\<votre nom>\.claude\skills\`
- **Mac / Linux** : `~/.claude/skills/`

Le fichier `SKILL.md` doit se trouver directement dans `.claude/skills/blender-connect/`.

Dans les deux cas, redémarrez ensuite Claude Code.

## Utilisation

Dites simplement à Claude **« connecte mon Claude à Blender »**, ou tapez `/blender-connect`. Claude vous guide alors :

1. il vérifie ce qui est déjà installé et saute les étapes déjà faites ;
2. il vous aide à ajouter le connecteur Blender côté Claude, s'il manque ;
3. avec votre accord, et Blender fermé, il installe et active l'extension MCP ;
4. vous rouvrez Blender : la connexion démarre normalement toute seule ;
5. il teste la connexion avec vous : lire la scène, créer un petit immeuble de test, regarder le résultat.

Si Claude vous demande d'ouvrir une nouvelle conversation, dites-y « blender-connect, on continue » : il reprend là où il s'était arrêté.

## Sécurité

- Claude exécute du code Python dans Blender : **enregistrez votre fichier** avant une grosse modification.
- L'extension a besoin de l'accès en ligne de Blender : le skill l'active, après vous avoir demandé votre accord.
- Laissez le réglage **Host** sur `localhost`, pour que seul votre ordinateur puisse piloter Blender.
- En mode VS Code ou terminal, votre configuration est sauvegardée avant d'être modifiée (`~/.claude.json.bak-blender`).

## Si ça ne marche pas

- **MCP introuvable dans « Add-ons »** : cette page ne montre que ce qui est déjà installé. L'installation se fait dans **Obtenir des extensions**.
- **« Cannot connect to Blender at localhost:9876 »** : Blender est fermé, ou son serveur MCP est arrêté.
- Relancez le skill : il fait un diagnostic et propose un tableau de dépannage.

## Licence

MIT. Le serveur et l'extension MCP de Blender Lab gardent leur propre licence (GPL-3.0-or-later) : ils sont téléchargés depuis leurs sources officielles et ne sont pas inclus ici. Blender est une marque de la Blender Foundation. Ce projet n'est ni affilié à la Blender Foundation ni approuvé par elle.
