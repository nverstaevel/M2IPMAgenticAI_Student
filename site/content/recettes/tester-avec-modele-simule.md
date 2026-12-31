---
title: Tester sans vrai modèle (profil simule)
resume: Piloter le modèle simulé pour tester outils, boucle et arrêts.
td: td2, td3, td4, td5
famille: methode
ordre: 2
notions: tester-sans-modele, arrets-agent, appel-outils
---
## Quand l'utiliser
Dans **tous** vos tests : aucun test n'appelle un vrai modèle.

## Principe
Le modèle simulé du dossier fourni répond de façon déterministe. Un **message** de la forme

```
outil:consulterTarif:{"acte":"Consultation","espece":"Dragon"}
```

lui fait **demander** l'outil `consulterTarif` avec ces arguments ; il répond ensuite avec le résultat. Tout autre message reçoit « Simulé : … ».

## Exemples de tests
```java
// un outil se teste directement, sans modèle
assertThat(outils.consulterTarif("Consultation", "Dragon")).contains("80,00");

// un arrêt se teste avec un modèle scripté, qui rejoue une suite d'appels
var m = new ModeleScenario()
        .appel("1", "echo", "{\"texte\":\"a\"}")
        .appel("2", "echo", "{\"texte\":\"a\"}");
assertThat(agent(m, 100000).executer("run", "demande", 10).motif()).isEqualTo(MotifArret.BOUCLE_DETECTEE);
```

## Pièges
- Ne comparez jamais la phrase exacte d'un vrai modèle dans un test.
- Un test qui a besoin du réseau ou d'une clé n'est pas un test unitaire : utilisez le port simulé (`AgendaSimule`, client Wikipédia de test).
