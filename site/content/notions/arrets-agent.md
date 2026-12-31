---
title: Les arrêts d'un agent
resume: Rien ne garantit qu'un agent s'arrête : c'est à vous de borner la boucle.
cm: CM2 — Cinq motifs d’arrêt
td: td4
famille: agents
ordre: 2
---
## L'idée
Rien ne garantit qu'un agent s'arrête : c'est à vous de **borner la boucle**. Chaque arrêt est un signal observable, comparé à un seuil.

## Comprendre
{{fig:arrets}}

| Motif d'arrêt | Seuil | Se teste avec un modèle scripté (`ModeleScenario`) qui… |
|---|---|---|
| `REPONSE_FINALE` | plus d'outil demandé | répond sans demander d'outil |
| `PLAFOND_ETAPES` | `numero >= maxEtapes` | demande toujours un outil, avec des arguments différents |
| `BUDGET_TOKENS` | cumul ≥ budget | reçoit un budget minuscule |
| `BOUCLE_DETECTEE` | même appel que l'étape précédente | demande deux fois de suite le même outil, mêmes arguments |
| `ERREUR` | modèle injoignable, ou outil inexistant | invente un nom d'outil |

**Un outil qui échoue n'arrête pas l'agent** : Spring AI renvoie son message d'erreur au modèle, qui peut se corriger. D'où l'intérêt de messages lisibles.

La boucle du framework a aussi ses plafonds : 40 appels par outil et 150 au total, réglables par `spring.ai.tools.limits.*`.

Un agent sans arrêt, c'est une facture sans plafond.

## Nouveau ou pas ?
Délai maximal, compteur d'essais, disjoncteur : les systèmes répartis bornent leurs boucles depuis toujours. **Ce qui change** : chaque tour se paie, et la boucle peut avoir l'air de progresser alors qu'elle n'avance pas.

## À retenir
- Un motif d'arrêt = un seuil + un test.
- L'**ordre** des vérifications compte (voir le schéma).

## Erreurs fréquentes
- Croire la détection complète : comparer au seul appel précédent laisse passer une alternance a, b, a, b. C'est le plafond qui l'arrête.
- Détecter la boucle sur le nom d'outil seul : deux appels du même outil avec des arguments différents sont légitimes. Comparez **outil + arguments**.

## Auto-test
Q: Pourquoi comparer aussi les arguments pour détecter une boucle ?
R: Parce qu'appeler deux fois le même outil avec des arguments différents est normal ; seul le même appel répété est suspect.
