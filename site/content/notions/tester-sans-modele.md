---
title: Tester sans vrai modèle
resume: Le profil `simule` rend les tests déterministes, rapides et gratuits.
cm: CM1 — Outillage : Mettre au point sans se perdre ; Symptôme, cause probable, premier geste
td: td2, td3, td4, td5
famille: methode
ordre: 1
---
## L'idée
Aucun test n'appelle un vrai modèle. Le profil `simule` le remplace par une réponse **déterministe**.

## Comprendre
Un **message** envoyé au chat, de la forme

```
outil:rechercherProprietaires:{"nom":"brume"}
```

fait **demander** cet outil au modèle simulé, avec ces arguments ; tout autre message reçoit une réponse finale.

Pour tester une **boucle d'agent**, il faut enchaîner plusieurs demandes : les tests du TD4 utilisent `ModeleScenario`, un modèle scripté qui rejoue une suite écrite à l'avance (`appel(…).appel(…).finale(…)`).

On teste donc **ce qui vous appartient** : les outils, la boucle, les arrêts, les garde-fous, la confirmation. On ne teste pas la **qualité** d'un vrai modèle : elle se mesure par une grille de questions et se note dans `JOURNAL.md`.

| À tester sans modèle | À évaluer avec un vrai modèle |
|---|---|
| un outil renvoie « Aucun tarif » pour un acte inconnu | le modèle choisit-il le bon outil ? |
| la boucle s'arrête au plafond | la réponse est-elle pertinente ? |
| une proposition expirée est refusée | le ton est-il celui du Dr Gribouille ? |

## Nouveau ou pas ?
Remplacer une dépendance par un double de test est une pratique ancienne. **Ce qui change** : ce que le double ne teste pas (la qualité des réponses) est l'essentiel du comportement, et demande une évaluation à part.

## À retenir
- Un test d'agent est **déterministe**, rapide, gratuit.
- Le réseau et les clés n'ont rien à faire dans un test unitaire.

## Erreurs fréquentes
- Tester la **qualité** d'un modèle avec le simulé : il vérifie votre code (outils, arrêts, câblage), pas l'intelligence du modèle.
- Un test qui dépend d'un vrai modèle : lent, coûteux et différent à chaque exécution.
- Un modèle simulé trop gentil qui ne provoque jamais d'erreur : ajoutez un cas d'échec.

## Auto-test
Q: Comment tester que la boucle s'arrête sur `BOUCLE_DETECTEE` ?
R: Avec un modèle scripté qui demande deux fois de suite le même outil avec les mêmes arguments ; vérifier le motif d'arrêt, et que l'outil n'a été exécuté qu'une fois.
