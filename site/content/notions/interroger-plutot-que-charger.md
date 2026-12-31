---
title: Interroger plutôt que charger
resume: Donner au modèle un outil de recherche plutôt que verser tout le corpus dans le contexte.
cm: CM2 — Tout dans le prompt, ou un outil de recherche ? ; Retrouver avant de répondre
td: td3
famille: outils
ordre: 3
---
## L'idée
Pour qu'un modèle réponde à partir d'un gros document, deux voies : tout verser dans le prompt, ou lui donner un **outil de recherche** qui renvoie quelques passages.

## Comprendre
{{fig:strategies_contexte}}

| Stratégie | + | − |
|---|---|---|
| **A** tout dans le prompt | simple | cher à chaque question, lent, passage utile noyé |
| **B** chercher d'abord | peu de tokens, rapide | la qualité dépend de la recherche |
| **C** similarité (vecteurs) | trouve le sens, pas seulement les mots | infrastructure supplémentaire |

Deux façons de faire B : le **code** cherche avec les mots de la question (c'est ce que mesure le TD3), ou le **modèle** appelle un outil de recherche et choisit ses mots-clés. La seconde coûte un appel de plus, mais peut reformuler et relancer.

On ne tranche pas à l'intuition : on **mesure** (`mesures.csv` : tokens, latence, coût, exactitude), puis on dit **à partir de quelle taille** A cesse d'être raisonnable.

## Nouveau ou pas ?
Retrouver le bon passage est un problème de **recherche d'information**, étudié depuis les années 1960. Le mot RAG date de 2020 ([Lewis et al.](https://arxiv.org/abs/2005.11401)). **Ce qui change** : le passage retrouvé est lu par un modèle qui rédige, et une mauvaise recherche donne une réponse fausse mais fluide.

## À retenir
- La taille du corpus décide : petit → A suffit ; grand → B.
- Mesurer, puis conclure avec des chiffres… et leurs limites.

## Erreurs fréquentes
- Chercher avec les mots de l'utilisateur, tels quels : « mon dragon tousse » ne contient peut-être pas le mot du passage. Faites reformuler en mots-clés.
- Renvoyer des passages trop longs : le contexte regonfle et l'économie disparaît.
- Croire que B est toujours meilleur : sur un petit corpus, tout charger est plus simple et plus fiable.

## Auto-test
Q: Le corpus passe de 10 Ko à 1 Mo. Qu'est-ce qui change le plus pour A ?
R: Le coût et la latence par question, proportionnels à la taille, et le risque que le passage utile soit noyé.
