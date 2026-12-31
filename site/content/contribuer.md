Ce cours porte sur un sujet qui change vite, et il a été écrit avec l'aide d'une IA. **Il contient donc sûrement des erreurs, et vous êtes bien placés pour les trouver.** Signalez-les, contestez ce qui vous paraît faux, proposez ce qui manque.

Cela se passe sur GitHub, dans des messages appelés *issues*. C'est ainsi que les équipes de développement discutent de leur code.

## Choisir un formulaire

{{formulaires}}

Le plus simple est de partir du site : les liens en bas de chaque page, et à la fin de chaque étape de TD, remplissent l'adresse pour vous.

## Écrire une issue utile

Quelqu'un qui n'était pas à côté de vous doit pouvoir comprendre, puis vérifier. Comparez ces exemples, inventés :

| Difficile à traiter | Facile à traiter |
| --- | --- |
| « Le TD2 marche pas. » | « TD2, étape 1, Windows 11, profil `lmstudio`. La commande `curl …/diagnostic/modele` affiche `Connection refused` sur le port 1234. J'attendais `"statut":"OK"`. LM Studio était ouvert, mais le serveur n'était pas démarré. Il faudrait le rappeler à cet endroit. » |
| « Les agents à rôles, c'est nul. » | « La diapositive dit que deux agents se trompent moins qu'un seul. Dans mes trois parties du TD6, même graine, l'agent seul fait mieux et coûte moitié moins de tokens. Voici les scores. Il faudrait préciser dans quels cas c'est vrai. » |

- **Une issue, un sujet.** Deux problèmes, deux issues.
- **Critiquez le contenu, jamais les personnes.**
- **Donnez une preuve** : un message d'erreur, une mesure, une trace, un lien.
- **Une IA vous a aidé ?** C'est permis. Dites-le, et vérifiez avant d'envoyer : une erreur inventée fait perdre du temps à tout le monde.

## Ce qu'il ne faut pas publier

Le dépôt est **public** : tout le monde peut lire votre message, avec votre nom de compte GitHub.

- **Aucune clé d'API, aucun mot de passe.** Relisez vos traces et vos captures d'écran. Une clé publiée par erreur doit être révoquée tout de suite chez le fournisseur : supprimer le message ne suffit pas.
- **Aucune donnée personnelle**, ni la vôtre ni celle des autres.
- **Pas de solution complète d'un TD** : décrivez le problème, sans donner la réponse à ceux qui cherchent encore.

Vous n'avez pas de compte GitHub, ou vous préférez ne rien publier sous votre nom ? Parlez-en à l'enseignant, en séance ou sur Moodle.

## Répondre aux autres

Vous rencontrez le même problème ? Ajoutez 👍 à l'issue plutôt que d'en ouvrir une autre. Vous avez la solution, ou un contre-exemple ? Répondez.

## Ce que devient votre issue

L'enseignant la lit et décide : corriger, en discuter en cours, ou ne rien changer en expliquant pourquoi. L'issue est fermée quand la décision est prise.

Vous pouvez aussi proposer la correction vous-même avec une *pull request*, en citant le numéro de l'issue. Les textes du site sont dans `site/content`.
