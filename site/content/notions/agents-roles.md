---
title: Agents à rôles : acteur, critique, superviseur
resume: Séparer ceux qui proposent, ceux qui vérifient et ceux qui coordonnent.
cm: CM2 — Un modèle en critique un autre ; Acteur et critique : un tour de boucle ; Un superviseur qui délègue
td: td5, td6
famille: agents
ordre: 5
---
## L'idée
Au lieu d'un seul agent qui fait tout, on **sépare les rôles** : ceux qui proposent, ceux qui vérifient, ceux qui coordonnent.

## Comprendre
**Acteur / critique.** L'acteur (vétérinaire) propose ; le critique (gardien du bestiaire) vérifie avec **d'autres sources** et rend un verdict `APPROUVE`, `REJETE` ou `DOUTE`. Un rejet renvoie à l'acteur, avec les objections, dans la limite de `max` tours.

{{fig:acteur_critique}}

**Superviseur / travailleurs.** Un planificateur découpe la tâche, des travailleurs l'exécutent chacun avec leurs outils, une synthèse assemble.

{{fig:superviseur}}

À **mesurer**, pas à supposer : rejets corrects, faux rejets, faux accords, tours moyens, tokens, comparés à un **workflow classique** (le même enchaînement écrit en Java).

## Nouveau ou pas ?
Répartir des tâches entre agents spécialisés est étudié depuis le Contract Net (Smith, 1980), et l'organisation en rôles depuis les années 1990. **Ce qui change** : un rôle s'écrit en trois lignes, et se respecte moins. Deux résultats à connaître : sans source extérieure, un modèle peine à corriger son propre raisonnement ([Huang et al., 2024](https://arxiv.org/abs/2310.01798)) ; les systèmes à plusieurs agents échouent souvent par leur conception, pas seulement par leur modèle ([Cemri et al., 2025](https://arxiv.org/abs/2503.13657)).

## À retenir
- Chaque rôle a un travail étroit, donc un prompt court et des outils peu nombreux.
- Plus de rôles = plus d'appels = plus de tokens : le bénéfice doit se **mesurer**.

## Erreurs fréquentes
- Un critique qui n'a pas d'autre source que l'acteur : il valide ce qu'il a déjà lu.
- Une boucle acteur–critique sans `max` de tours.

## Auto-test
Q: Pourquoi le critique ne doit-il pas avoir d'outil d'écriture ?
R: Son rôle est de vérifier ; un outil d'écriture le rendrait détournable et mélangerait contrôle et exécution.
