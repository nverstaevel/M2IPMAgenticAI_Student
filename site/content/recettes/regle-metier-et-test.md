---
title: Ajouter une règle métier au service et la tester
resume: Écrire la règle dans le service, la signaler par une exception claire, la vérifier par un test.
td: td1
famille: spring
ordre: 2
notions: couches-spring, spring-data-services, api-rest-validation
---
## Objectif
Faire respecter une règle **au bon endroit**, avec un message utile et un test qui le prouve. Exemple hors clinique : « un livre déjà sorti ne peut pas être emprunté ».

## Les étapes
1. **Écrivez le test d'abord** (ci-dessous) et lancez-le : il doit échouer. Un test que l'on n'a jamais vu échouer ne prouve rien.
2. **Dans le service**, avant d'enregistrer, vérifiez la règle.
3. Si elle est violée, levez une **exception métier** dont le message dit ce qui bloque **et** ce qui est possible.
4. Vérifiez que le `@RestControllerAdvice` traduit cette exception en code HTTP (409 pour un conflit, 400 pour une demande invalide).
5. Relancez le test, puis tous les autres.

## Squelette du test
```java
@Test
void refuseUnLivreDejaSorti() {
    // préparer
    service.emprunter(alice, dune);
    // agir et vérifier : le type de l'erreur, puis ce qu'elle dit
    assertThatThrownBy(() -> service.emprunter(bob, dune))
        .isInstanceOf(LivreIndisponibleException.class)
        .hasMessageContaining("Dune")
        .hasMessageContaining("retour prévu le 12/03");
}
```

## Vérifier
- le **message** est lisible (il remontera dans le chat au TD2) ;
- le cas limite est testé aussi : ce qui est **juste** autorisé doit passer ;
- aucune écriture partielle après l'échec (transaction).

## Pièges
- Placer la règle dans le contrôleur ou dans la page : l'API ou l'agent la contournera.
- Attraper l'exception dans le service : la transaction se valide malgré l'échec.
