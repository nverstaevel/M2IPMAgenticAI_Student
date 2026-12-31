---
title: Mesurer tokens, latence, coût et exactitude
resume: Lire `Usage`, chronométrer, appliquer un barème, remplir `mesures.csv`.
td: td2, td3, td4, td5
famille: outils
ordre: 8
notions: tokens-contexte, evaluer-agent, interroger-plutot-que-charger
---
## Au TD2, sans écrire de code
La console affiche, après chaque question : `Réponse du modèle en 2140 ms : 1312 tokens lus, 58 tokens écrits`. Le nombre de tokens lus additionne **tous** les appels au modèle faits pour cette question, donc aussi les tours d'outils.

## Squelette
```java
long debut = System.nanoTime();
ChatResponse reponse = client.prompt().user(question).call().chatResponse();
long latenceMs = (System.nanoTime() - debut) / 1_000_000;

Usage usage = reponse.getMetadata().getUsage();
int entree = usage.getPromptTokens();
int sortie = usage.getCompletionTokens();
double cout = entree * BAREME_ENTREE + sortie * BAREME_SORTIE;      // barème fictif fourni
String texte = reponse.getResult().getOutput().getText();
int exact = texte.toLowerCase().contains(attendu.toLowerCase()) ? 1 : 0;
```

## Ligne du CSV (TD3)
```csv
question;strategie;position;bruit;jetons_entree;jetons_sortie;latence_ms;cout_estime;exactitude;reponse
Q1;A;debut;-;1262;35;6120;0.002734;1;Un œuf de phénix éclot à 412 degrés…
```

## Pièges
- Croire la colonne `exactitude` : elle cherche un texte. « 3 semaines » compte 0 si l'on attend « trois semaines ». Relisez les réponses notées 0.
- Compter une erreur de quota (429) comme une mauvaise réponse : ce n'est pas le modèle qui s'est trompé.
- Usage à `null` ou à 0 : le fournisseur ne l'annonce pas ; estimez (≈ 4 caractères par token) et dites-le.
- Une seule mesure ne prouve rien (voir *Évaluer*) : relancez, notez la dispersion.
- Comparez des choses comparables : même modèle, même température.
