---
title: Mémoire de conversation
resume: Le modèle n'a pas de mémoire : l'application renvoie l'historique à chaque appel.
cm: CM1 — Un échange est une liste de messages ; La mémoire, c’est à l’application de la gérer
td: td2
famille: modele
ordre: 4
---
## L'idée
Un modèle n'a **aucune mémoire** : c'est l'application qui renvoie l'historique à chaque appel.

## Comprendre
{{fig:memoire}}

- `MessageWindowChatMemory` garde les **N derniers messages** (fenêtre glissante, 10 au TD2, soit 5 échanges : une question et sa réponse font deux messages).
- `MessageChatMemoryAdvisor` ajoute cet historique à chaque requête.
- Le **dépôt** (`ChatMemoryRepository`) décide où c'est stocké : ici toujours en base (JDBC). Mais la base H2 des TD est elle-même en mémoire, donc perdue au redémarrage ; le profil `persistant` la place dans un fichier.
- L'**identifiant de conversation** est obligatoire : sans lui, l'appel est refusé ; avec le même identifiant pour tous, les conversations se mélangent.

## Dans la clinique
« Parle-moi de Flammèche. » puis « Et son propriétaire ? » : sans mémoire, le modèle ne sait pas qui est « son ». Avec, l'historique contient la réponse précédente.

## Nouveau ou pas ?
HTTP aussi est sans état : une session web se reconstruit à chaque requête, avec un identifiant. **Ce qui change** : renvoyer l'état coûte des tokens, et il faut choisir ce que l'on oublie.

**Et dans la version suivante ?** Spring AI 2.1 (novembre 2026) déprécie `ChatMemory` au profit de la [Session API](https://spring.io/blog/2026/11/30/spring-ai-chat-memory-to-session-api/). Au lieu d'une liste dont on jette les plus vieux messages, elle tient un **journal d'événements** auquel on ne fait qu'ajouter, appels d'outils compris, et en tire le contexte à envoyer. Là encore, l'idée est ancienne : c'est l'*event sourcing*. Le cours reste en 2.0, où `ChatMemory` est la bonne classe. Le principe ne change pas : le modèle ne se souvient de rien, l'application décide de ce qu'elle lui renvoie.

## À retenir
- Mémoire = historique renvoyé + fenêtre bornée + identifiant de conversation.
- Chaque message gardé est repayé à chaque appel.

## Erreurs fréquentes
- Oublier de passer l'identifiant de conversation à chaque appel.
- Fenêtre trop large : coût et latence en hausse, sans gain.

## Auto-test
Q: Après redémarrage, la conversation a disparu. Pourquoi ?
R: Elle est bien stockée en base, mais cette base H2 vit en mémoire vive. Avec le profil `persistant`, la base est un fichier et la conversation survit.
