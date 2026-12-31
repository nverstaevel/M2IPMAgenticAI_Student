---
title: Sécurité : rôles, authentification, CSRF
resume: Deux rôles (PERSONNEL pour écrire, LECTURE pour consulter) et une règle simple pour l'API.
cm: CM1 — Tester l’API sans navigateur ; Proposer, puis confirmer
td: td1, td2
famille: spring
ordre: 5
---
## L'idée
Spring Security protège les URL par **rôle**. Deux rôles suffisent ici : `PERSONNEL`, qui consulte et écrit, et `LECTURE`, qui consulte seulement.

## Comprendre

{{fig:securite_roles}}

- **Authentification** : qui êtes-vous ? (`curl -u gribouille:gribouille …`).
- **Autorisation** : avez-vous le droit ? (rôle).
- **CSRF** : protection contre les formulaires piégés, utile pour les pages web, **gênante pour une API** appelée par `curl` ou JavaScript : un `POST` sans jeton répond 403. On l'ignore donc pour `/api/**`.

| Symptôme | Cause probable |
|---|---|
| 401, ou 302 vers la page de connexion | pas d'identifiants, ou identifiants faux |
| 403 sur un `POST` avec `visiteur` | mauvais rôle : c'est la règle, pas une panne |
| 403 sur un `POST` avec `gribouille` | CSRF non ignoré pour `/api/**` |

## Dans la clinique
Le bouton **Confirmer** du TD2 appelle un endpoint réservé à `PERSONNEL`. **Le modèle n'a aucun outil pour l'appeler** : c'est ce qui rend la confirmation fiable.

## À retenir
- Les droits se vérifient côté serveur, pas dans l'interface.
- Ce que le modèle n'a pas le droit de faire doit être **impossible**, pas seulement « interdit par le prompt ».

## Erreurs fréquentes
- Confondre 401 (qui êtes-vous ?) et 403 (vous n'avez pas le droit).
- Désactiver CSRF partout : seulement pour `/api/**`, jamais pour les pages avec formulaire.
- Mettre un mot de passe en clair ailleurs que dans le TD.

## Auto-test
Q: Un `POST` sur `/api/…` répond 403 alors que vous êtes connecté. Quelles deux causes vérifier ?
R: D'abord le rôle : `LECTURE` n'a pas le droit d'écrire. Ensuite CSRF, qui doit être ignoré pour `/api/**`.
