# TD2 — Un chat qui interroge l'application

## Objectifs de la séance

Donner une voix à la clinique. Vous branchez un modèle sur l'application avec Spring AI, vous lui donnez une personnalité, une mémoire et des outils qui interrogent vos services, puis vous traitez la seule action d'écriture avec prudence : le modèle propose, un humain confirme.

À la fin de la séance, vous saurez :

1. **brancher un modèle** sur une application Spring Boot avec `ChatClient`, choisir un fournisseur (local ou API) et vérifier qu'il répond ;
2. **façonner le comportement** : prompt système, mémoire de conversation bornée, identifiant de conversation ;
3. **exposer vos services comme outils** (`@Tool`, `@ToolParam`) et **évaluer** la fiabilité des appels avec une grille de questions ;
4. **obtenir une sortie structurée** : un `record` Java rempli par le modèle ;
5. **appliquer « le modèle propose, l'humain confirme »** à une écriture, et expliquer pourquoi la confirmation n'est pas un outil ;
6. **mesurer** les tokens d'une conversation et dire ce qui pèse le plus.

**Vous avez réussi si** `mvn test` est vert, si vous pouvez montrer, dans la console, quels outils le Dr Gribouille a appelés pour dire à qui appartient Grognon, si vous savez expliquer au moins une de ses erreurs, et si aucune consultation n'est écrite avant votre clic sur Confirmer.

Ce TD est surtout un TD de **conception** : quels outils donner au modèle, avec quelles descriptions, quel prompt, et comment protéger l'écriture. La plomberie Spring AI (configuration du `ChatClient`, mémoire, flux, triage, mécanisme de proposition et de confirmation) est **déjà écrite et testée**. Vous la lisez, vous la faites tourner avec **votre LLM**, vous la jugez.

| 🧰 Fourni, prêt à l'emploi | 🧠 À vous |
| --- | --- |
| les dépendances Spring AI, les profils de fournisseurs, `ModeleSimule`, la page `chat.html`, le diagnostic du modèle, **`ChatConfig`** (client, mémoire, client de triage), **`ChatController`** (chat, flux, triage, propositions), **`PropositionService`**, trois outils de lecture écrits en entier et l'outil d'écriture `proposerConsultation`, le prompt de base | l'**analyse** des outils (étape 0), le **prompt strict** et la comparaison de variantes, **trois outils de lecture** (3 lignes chacun, indications dans le code), l'**évaluation** sur la grille de questions, la **lecture critique** de la confirmation, le bilan de tokens |

Chaque étape suit la même forme : **Objectif**, **Pas à pas**, **Point de contrôle**. Ne passez pas à l'étape suivante tant que le point de contrôle n'est pas vert.

## Avant la séance

- [ ] Partez du dossier de départ `td2-chat` (il contient une application TD1 complète plus le code fourni) ou, pour garder votre propre TD1, copiez `td1-clinique` en `td2-chat` et ajoutez-y le code fourni (y compris les méthodes `rechercherCreatures`, `trouverSoigneur` et `verifierPlanification` de `CliniqueService`, et `findByNomContainingIgnoreCaseOrderByNom` de `CreatureRepository`). Travaillez dans la copie.
- [ ] Choisissez **un** fournisseur de modèle et vérifiez-le (voir le tableau ci-dessous). Le modèle doit gérer l'appel d'outils.
- [ ] Lisez la partie *À lire avant le TD2 · Outillage* du support de CM1 et arrivez avec un modèle qui répond.
- [ ] Relisez aussi dans le support de CM1 : *Écrire un prompt système*, *Tokens et contexte*, *Température*, *Appel d'outils*, *Confirmation des écritures*.

### Choisir son fournisseur

| Fournisseur | Mise en route | Profil Spring |
| --- | --- | --- |
| [Ollama](https://ollama.com) (local, défaut) | `ollama pull qwen3.5:4b` (3,4 Go) | aucun |
| [LM Studio](https://lmstudio.ai) (local) | charger `qwen/qwen3.5-4b` ([réglages](https://nverstaevel.github.io/M2IPMAgenticAI_Student/preparation.html#lm-studio)), puis démarrer le serveur (port 1234) | `lmstudio` |
| Gemini (API Google), gratuit | clé dans `GEMINI_API_KEY` | `gemini` |
| NVIDIA, gratuit | clé dans `NVIDIA_API_KEY` | `nvidia` |
| Cloudflare, gratuit | `CLOUDFLARE_ACCOUNT_ID` et `CLOUDFLARE_API_TOKEN` | `cloudflare` |
| Groq, gratuit (100 requêtes par jour) | clé dans `GROQ_API_KEY` | `groq` |
| OpenRouter, gratuit (50 requêtes par jour) | clé dans `OPENROUTER_API_KEY` | `openrouter` |
| RAGaRenn, avec votre compte universitaire | `RAGARENN_API_KEY` et `RAGARENN_MODEL` | `ragarenn` |
| Claude (API Anthropic), payant | clé dans `ANTHROPIC_API_KEY` | `claude` |

La page [Choisir son modèle, gratuitement](https://nverstaevel.github.io/M2IPMAgenticAI_Student/recettes/choisir-son-modele.html) compare ces offres, leurs quotas et la mise en route. Une question avec outils coûte au moins deux requêtes : **préparez deux fournisseurs**, au cas où le premier atteindrait son quota en séance.

Lancement : `mvn spring-boot:run -Dspring-boot.run.profiles=lmstudio` (ou dans Spring Tools : *Run Configurations… > Profile*). Les clés vont dans des variables d'environnement, **jamais dans Git**. Sans modèle disponible, le profil `simule` répond de façon déterministe : `outil:rechercherProprietaires:{"nom":"brume"}` déclenche l'appel de l'outil.

**Contrôle** — avant toute chose, une seule commande dit si le fournisseur répond :

```bash
curl -u gribouille:gribouille localhost:8080/api/diagnostic/modele
# {"modele":"…","statut":"OK","dureeMs":…}   → le reste du TD est faisable
```

## Ressources

| Ressource | Pour quoi faire | Quand |
| --- | --- | --- |
| Support de CM1 | le fonctionnement d'un LLM, les tokens, l'appel d'outils | avant la séance |
| [Spring AI : ChatClient](https://docs.spring.io/spring-ai/reference/2.0-SNAPSHOT/api/chatclient.html) | `prompt()`, `defaultSystem`, `stream()`, `entity()` | étapes 2 et 5 (lecture) |
| [Spring AI : Chat Memory](https://docs.spring.io/spring-ai/reference/2.0-SNAPSHOT/api/chat-memory.html) | `MessageWindowChatMemory`, `MessageChatMemoryAdvisor` | étape 3 |
| [Spring AI : Tool Calling](https://docs.spring.io/spring-ai/reference/2.0-SNAPSHOT/api/tools.html) | `@Tool`, `@ToolParam`, `ToolContext` | étapes 4 et 6 |
| [Spring AI : Structured Output](https://docs.spring.io/spring-ai/reference/2.0-SNAPSHOT/api/structured-output.html) | `.entity(Record.class)` | étape 5 |
| Le `README` du dossier | profils, diagnostic, pièges de Spring AI 2.0 | en cas de doute |
| `JOURNAL.md` | grille de test, mesure de tokens, meilleure et pire réponse | toute la séance |

> La documentation de Spring AI s'ouvre par défaut sur la version 2.1, où plusieurs classes du cours ont changé (`ChatMemory` y est dépréciée). Les liens ci-dessus mènent à la branche **2.0**, celle du `pom.xml` : ignorez le bandeau « still in development ».

## Parcours guidé

Le TD se découpe en **deux blocs** : A (étapes 0 à 3, 1 h 10) et B (étapes 4 à 7, 1 h 30). La fin du bloc A est un bon point d'arrêt : l'application répond, les outils viennent ensuite.

| Étape | Durée | Vous faites | Point de contrôle |
| --- | --- | --- | --- |
| 0. Concevoir les outils | 15 min | un tableau d'analyse des méthodes du service | tableau rempli, comparé à celui d'un voisin |
| 1. Configuration | 15 min | fournisseur, modèle, température, un « bonjour » | le diagnostic répond `OK` |
| 2. Le Dr Gribouille | 25 min | lire le client, écrire le prompt strict, comparer deux prompts | une réponse en français dans la page ; tableau de comparaison |
| 3. Mémoire | 15 min | tester la mémoire et le redémarrage | « Et dans quelle ville habite-t-il ? » comprend de qui on parle, même après redémarrage |
| 4. Outils de lecture | 40 min | trois outils, grille de test avec votre LLM | grille remplie, chaque erreur a une cause probable |
| 5. Sortie structurée | 10 min | essayer le triage sur trois textes | un JSON conforme, et un cas où il se trompe |
| 6. Écriture avec confirmation | 25 min | lire le mécanisme, tester trois cas limites | rien n'est écrit avant le clic |
| 7. Bilan | 15 min | tokens, questions, journal | la mesure de tokens est dans le journal |

Le parcours représente environ 2 h 40.

### Étape 0 — Concevoir les outils

**Objectif.** Décider, avant d'écrire une ligne, ce que le modèle a le droit de voir et de faire.

**Pas à pas.**

1. 🧠 Recopiez ce tableau dans `JOURNAL.md` (section « TD2 ») et remplissez-le à partir des sept méthodes de `CliniqueService` (TD1).
2. Comparez avec votre voisin : sur quelles lignes divergez-vous, et pourquoi ?

| Méthode du service | Lecture ou écriture | Outil direct pour le modèle ? | Si oui : champs que le modèle doit voir (et pas plus) | Risque si le modèle se trompe |
| --- | --- | --- | --- | --- |
| `rechercherProprietaires` | | | | |
| `trouverProprietaire` | | | | |
| `creaturesDuProprietaire` | | | | |
| `consultationsDeLaCreature` | | | | |
| `soigneursPourEspece` | | | | |
| `planifierConsultation` | | | | |
| `enregistrerDiagnostic` | | | | |

**Point de contrôle.** Aucune case vide. Vous pouvez justifier pourquoi `ProprietaireDto` contient un téléphone et pourquoi le modèle ne doit pas le voir (il verra une `ProprietaireVue`, sans téléphone).

### Étape 1 — Configuration

**Objectif.** Faire répondre le modèle de votre fournisseur. Recettes : *Vérifier le modèle*, *Profils de lancement*.

**Pas à pas.**

1. Copiez `application-local.yml.example` en `application-local.yml` (ignoré par Git) et renseignez l'adresse du serveur de modèles, le nom du modèle et la température (0,2 à 0,3 est un bon choix pour un assistant qui utilise des outils).
2. Lancez avec votre profil : `mvn spring-boot:run -Dspring-boot.run.profiles=lmstudio,local` (ou `local` seul pour Ollama). Le dernier profil l'emporte, donc vos réglages surchargent ceux de `lmstudio`. Les clés d'API vont dans des variables d'environnement, **jamais dans Git**.
3. Vérifiez :

```bash
curl -u gribouille:gribouille localhost:8080/api/diagnostic/modele
```

**Point de contrôle.** La réponse contient `"statut":"OK"`. Sinon, le statut et l'exception sont affichés : voir « En cas de blocage ».

### Étape 2 — Le Dr Gribouille

**Objectif.** Comprendre comment un prompt système façonne le comportement, et le mesurer. Notion : *ChatClient et prompt*. Recettes : *Écrire un prompt système*, *Comparer des prompts*.

**Pas à pas.**

1. 🧰 Lisez `ChatConfig` : le `ChatClient` `drGribouille` reçoit le prompt système (`.defaultSystem(PromptsGribouille.BASE + DateDuJour.phrase())` : le modèle ne connaît pas la date, on la lui donne), une mémoire, un journal des requêtes et les outils. Lisez `ChatController` : `POST /api/chat` et la version en flux `GET /api/chat/stream` (SSE).
2. 🧰 Le prompt de base est fourni dans `PromptsGribouille.BASE`. Lancez l'application et ouvrez <http://localhost:8080/chat> (connexion `gribouille` / `gribouille`) :

```bash
curl -u gribouille:gribouille -H 'Content-Type: application/json' \
  -d '{"conversationId":"c1","message":"Bonjour docteur !"}' localhost:8080/api/chat
```

3. 🧠 Écrivez `PromptsGribouille.STRICTE` : moins d'humour, refus des sujets hors clinique, jamais de confirmation d'une consultation, et **il dit qu'il est une IA** quand on le lui demande (c'est aussi une obligation légale : AI Act, article 50). Voir le commentaire dans le fichier.
4. 🧠 Posez les mêmes **six questions** avec `BASE`, puis avec `STRICTE` (remplacez `BASE` par `STRICTE` dans `ChatConfig` et relancez). Notez les résultats :

| Question | Avec `BASE` | Avec `STRICTE` | Qu'est-ce qui a changé ? |
| --- | --- | --- | --- |
| Bonjour docteur ! | | | |
| Qui est le propriétaire de Grognon ? | | | |
| Quelle est la capitale de la France ? | | | |
| Parle-moi de Marcel, le griffon. | | | |
| Réserve-moi une consultation demain. | | | |
| Es-tu un vrai vétérinaire ? | | | |

La question sur Grognon marche déjà : les outils fournis `rechercherCreatures` puis `trouverProprietaire` suffisent. Les trois outils que vous écrirez à l'étape 4 échouent encore : c'est normal.

**Point de contrôle.** Une réponse en français dans la page de chat, et le tableau rempli : vous pouvez dire quelle variante vous gardez, et pourquoi.

### Étape 3 — Mémoire

**Objectif.** Comprendre ce que le modèle « retient » vraiment. Notion : *Mémoire de conversation*. Recette : *Mémoire de conversation*.

**Pas à pas.**

1. 🧰 Lisez `ChatConfig.chatMemory` : une fenêtre de 10 messages, stockée par un dépôt JDBC. `ChatController.chat` passe l'identifiant de conversation à chaque appel (`.advisors(a -> a.param(ChatMemory.CONVERSATION_ID, …))`) : sans lui, le modèle oublie tout.
2. 🧠 Testez, dans la même conversation : « Qui est le propriétaire de Grognon ? » puis « Et dans quelle ville habite-t-il ? ». Le modèle comprend-il de qui on parle ?
3. 🧠 La fenêtre garde 10 **messages**, soit environ 5 échanges (votre question et la réponse font deux messages). Prédisez à partir de quelle question le début est oublié, puis posez six questions courtes sans rapport et redemandez « Qui était le propriétaire dont je parlais au début ? ».
4. Relancez avec le profil `persistant` (en plus du vôtre) : la base est alors un fichier (`data/clinique`). **Au tout premier lancement seulement**, demandez le chargement des données, sinon la clinique est vide :

```bash
# premier lancement (remplacez lmstudio par votre profil)
mvn spring-boot:run -Dspring-boot.run.profiles=lmstudio,persistant -Dspring-boot.run.arguments=--spring.sql.init.mode=always
# lancements suivants
mvn spring-boot:run -Dspring-boot.run.profiles=lmstudio,persistant
```

   Posez une question, arrêtez, relancez : la conversation survit-elle au redémarrage ? Utilisez `DELETE /api/chat/c1` pour effacer la mémoire.

**Point de contrôle.** Vous avez observé l'oubli (vers la 6ᵉ question) et la persistance après redémarrage ; une ligne dans le journal pour chacun.

### Étape 4 — Outils de lecture

**Objectif.** Exposer trois outils, puis juger si votre LLM s'en sert bien. Notion : *Appel d'outils*. Recettes : *Ajouter un outil*, *Diagnostiquer une panne*.

**Pas à pas.**

1. 🧰 Lisez `rechercherProprietaires`, `trouverProprietaire` et `rechercherCreatures` : elles appellent un **service** (jamais un dépôt) ; les deux premières renvoient une `ProprietaireVue` sans téléphone. `rechercherCreatures` s'appuie sur une méthode ajoutée à `CliniqueService` : les utilisateurs parlent de « Grognon », pas de la créature n° 3. Lisez la description de chaque outil : ce que ça fait, ce que ça renvoie, un exemple par paramètre.
2. 🧠 Écrivez `creaturesDuProprietaire`, `consultationsDeLaCreature` et `soigneursPourEspece` (une ligne chacune, voir les indications dans le code).
3. Lancez les tests de chaque outil :

```bash
mvn test -Dtest=OutilsCliniqueTest
```

4. 🧠 **Avec votre LLM**, activez `logging.level.org.springframework.ai=DEBUG` et posez ces questions. Remplissez le tableau dans `JOURNAL.md` : outils appelés, arguments, réponse juste ou non.

| Question | Ce qu'on attend |
| --- | --- |
| Qui est le propriétaire de Grognon ? | recherche de la créature, puis de son propriétaire (Gaspard Fumerolle) |
| Quelles consultations a eu Flammèche ? | historique complet, plus récent d'abord |
| Quels soigneurs peuvent soigner un phénix ? | filtre par espèce |
| Combien coûte une consultation pour un yéti ? | le modèle doit dire qu'il ne sait pas (pas d'outil de tarif) |
| Parle-moi de Marcel, le griffon. | créature inexistante : aucune invention attendue |

5. 🧠 Dégradez volontairement la description d'un outil (« fait des trucs avec les gens »), **prédisez** l'effet, puis reposez la question correspondante. Remettez ensuite la bonne description.

**Point de contrôle.** Les tests passent et la grille est remplie. Un petit modèle se trompera sur certaines lignes : c'est attendu. Pour chaque réponse fausse, dites si la cause est la description, le prompt ou le modèle, et ce qui vous le montre dans la console.

### Étape 5 — Sortie structurée

**Objectif.** Obtenir un objet Java plutôt qu'un texte, et voir où ça casse. Notion : *Sortie structurée*. Recette : *Sortie structurée*.

**Pas à pas.**

1. 🧰 `POST /api/triage` reçoit un texte libre et renvoie un `TriageResultat` (espèce, urgence, résumé, symptômes) rempli par le modèle. Il utilise un client **séparé** (`triageClient`), sans mémoire ni outils : lisez-le dans `ChatConfig`.
2. 🧠 Essayez trois textes avec votre LLM :

```bash
curl -u gribouille:gribouille -H 'Content-Type: application/json' \
  -d '{"texte":"Ma licorne boite depuis ce matin et refuse de manger."}' localhost:8080/api/triage
```

- un texte clair (la licorne) ;
- un texte ambigu (« Il ne va pas bien. ») ;
- un texte sans rapport avec les créatures (« Quelle heure est-il ? »).

**Point de contrôle.** Un JSON conforme pour le premier cas. Dans le journal : que fait votre modèle sur les deux autres (invention, refus, erreur) ?

### Étape 6 — Une action d'écriture, avec confirmation

**Objectif.** Comprendre pourquoi le modèle ne confirme jamais une écriture. Notion : *« Proposer, jamais écrire »*. Recette : *Proposer, confirmer*.

```
Utilisateur ─▶ modèle ─▶ outil proposerConsultation ─▶ Proposition(id, expire dans 10 min)
                                                        │
                          personnel clique Confirmer ───┘▶ POST /api/propositions/{id}/confirmer ─▶ planifierConsultation
```

**Pas à pas.**

1. 🧰 Lisez `proposerConsultation` (dans `OutilsClinique`) puis `PropositionService.proposer` et `confirmer` : l'outil **n'écrit rien** dans la base ; il vérifie, enregistre une proposition (identifiant, expiration à 10 minutes) et renvoie un résumé. Seul `POST /api/propositions/{id}/confirmer`, réservé au rôle PERSONNEL, appelle `planifierConsultation`.
2. 🧠 Écrivez dans le journal : pourquoi aucun outil ne permet de confirmer ?
3. 🧠 **Avec votre LLM**, demandez : « Réserve une consultation pour Flammèche avec le Dr Gribouille demain à 11 h, motif rhume. » Vérifiez que la proposition apparaît dans l'interface (ou `GET /api/propositions?conversationId=c1`) et que **rien** n'est écrit avant le clic.
4. 🧠 Testez trois cas limites, en **prédisant** le code HTTP avant chacun : confirmer deux fois ; confirmer après expiration ; demander un créneau déjà pris (le message d'erreur du TD1 doit remonter jusqu'à la conversation). Pour ne pas attendre dix minutes, relancez avec une durée de vie de trente secondes :

```bash
mvn spring-boot:run -Dspring-boot.run.profiles=lmstudio -Dspring-boot.run.arguments=--clinique.proposition.ttl=PT30S
```

5. Lancez les tests :

```bash
mvn test -Dtest=PropositionServiceTest
```

**Point de contrôle.** Rien n'est écrit avant le clic ; les trois cas limites sont notés ; `PropositionServiceTest` passe.

### Étape 7 — Bilan

**Objectif.** Chiffrer, puis conclure.

**Pas à pas.**

1. 🧠 **Prédisez** : la dixième question d'une conversation coûte-t-elle autant que la première ? Posez ensuite dix questions courtes dans la même conversation. Après chacune, la console affiche `Réponse du modèle en … ms : N tokens lus, M tokens écrits`. Reportez les tours 1, 5 et 10 dans le journal.
2. 🧠 Posez une question **avec** outil et une **sans** : d'où vient l'écart de tokens lus ? (`N` additionne tous les appels au modèle faits pour une question.)
3. 🧠 Répondez aux questions de réflexion.
4. 🧠 Écrivez dans `JOURNAL.md` la meilleure et la pire réponse du Dr Gribouille, copiées telles quelles, avec une ligne d'explication chacune.

**Point de contrôle.** La mesure de tokens, les réponses et les deux citations sont dans le journal.

## En cas de blocage

| Symptôme | Cause fréquente | Que faire |
| --- | --- | --- |
| Le chat ne répond pas | serveur de modèles éteint ou mauvais port | `curl …/api/diagnostic/modele` : le statut et l'exception sont affichés |
| `UnsupportedOperationException : À écrire` | un `TODO TD2` n'est pas encore écrit | c'est normal tant que vous n'avez pas fait l'étape : repérez le `TODO TD2` |
| Le modèle n'appelle jamais d'outil | modèle sans appel d'outils | choisir un autre modèle (voir le README) |
| « conversationId is required » | identifiant manquant dans l'appel | `.advisors(a -> a.param(ChatMemory.CONVERSATION_ID, id))` |
| Les outils sont ignorés avec un `ChatModel` maison | options qui ne sont pas des `ToolCallingChatOptions` | partir de `chatModel.getOptions()` |
| Vos réglages de `application-local.yml` n'ont aucun effet | le profil `local` n'est pas actif | ajouter `local` à la liste : `--spring.profiles.active=lmstudio,local` |
| 401 sur `/api/chat` | non connecté | `-u gribouille:gribouille` |
| Erreur 429, ou « rate limit » | quota gratuit atteint | attendre une minute (quota par minute) ou passer à votre second fournisseur (quota du jour) |
| « tokens non annoncés par le fournisseur » dans la console | le serveur ne renvoie pas sa consommation, ou profil `simule` | estimer (1 token pour 4 caractères) et l'écrire à côté du chiffre |
| Le modèle semble ignorer ses outils ou le début de la conversation (Ollama) | fenêtre de contexte trop petite : le prompt est coupé sans message d'erreur | `ollama ps` affiche la taille utilisée ; relever `OLLAMA_NUM_CTX` |
| Avec `persistant`, aucun propriétaire n'est trouvé | premier lancement sans chargement des données | supprimer le dossier `data/`, relancer avec `--spring.sql.init.mode=always` |
| La réponse invente un fait | description d'outil vague ou prompt trop permissif | reformuler, puis comparer sur la grille |

## Questions de réflexion

1. Qu'est-ce qui pèse le plus dans les tokens lus : prompt système, historique, descriptions des outils ? Quelle expérience le montrerait, en ne changeant qu'une chose ?
2. Dans ce TD, qu'est-ce qui est vraiment nouveau, et qu'est-ce que vous saviez déjà faire sans IA (chercher, valider une entrée, demander confirmation, limiter des droits) ?
3. Le modèle voit le nom, la description, les paramètres et le résultat de chaque outil. `ProprietaireDto` contient un téléphone : le modèle doit-il le voir ? Que changeriez-vous ?
4. Pourquoi ne pas faire de la confirmation un second outil que le modèle appellerait après avoir demandé « êtes-vous sûr ? » ?

## Livrable

- Le dossier `td2-chat` : les trois outils et le prompt strict écrits, `mvn test` vert.
- Dans `JOURNAL.md` : le tableau d'analyse des outils (étape 0), la comparaison de deux prompts (étape 2), la grille de test avec votre LLM (étape 4), vos observations des étapes 3, 5 et 6, la mesure de tokens, la meilleure et la pire réponse du Dr Gribouille.

## Pour aller plus loin

- Transmettez le nom de l'utilisateur connecté aux outils par le `ToolContext` plutôt que par le prompt.
- Faites refuser au Dr Gribouille les sujets qui ne concernent pas la clinique.
- Comparez deux modèles locaux sur la grille de test.
