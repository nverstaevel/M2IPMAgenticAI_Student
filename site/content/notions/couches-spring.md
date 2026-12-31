---
title: Les quatre couches d'une application Spring Boot
resume: Contrôleur, service, dépôt, domaine : chacun son rôle, un seul sens de dépendance.
cm: CM1 — Rappel Spring Boot : Quatre couches, un seul sens de dépendance
td: td1
famille: spring
ordre: 1
---
## L'idée
Une application Spring Boot se range en quatre couches. Chacune a **une** responsabilité et ne connaît que la couche située juste en dessous.

## Comprendre
{{fig:couches}}

| Couche | Elle sait faire | Elle ne doit jamais |
|---|---|---|
| `controller` | lire une requête HTTP, appeler un service, choisir le code de réponse | contenir une règle métier |
| `service` | appliquer les règles, enchaîner les dépôts, gérer la transaction | connaître HTTP (`HttpServletRequest`, codes d'état) |
| `repository` | lire et écrire en base | décider d'une règle |
| `domain` | décrire les données (entités) | appeler un service |

**Pourquoi tant de rigueur ?** Parce qu'au TD2 un *deuxième client* arrive : le modèle de langage. Ses outils appellent les **services**. Si la règle « pas de chevauchement de consultations » est dans le service, elle protège l'API REST *et* l'agent. Si elle était dans le contrôleur, l'agent la contournerait.

## Dans la clinique
`planifierConsultation(...)` vit dans `CliniqueService`. Elle vérifie que le créneau est libre, puis enregistre. Le contrôleur ne connaît pas cette règle : `ApiExceptionHandler` traduit seulement l'exception `ConflitDeCreneauException` en code 409.

**Un piège discret : la règle cachée dans une page.** Un formulaire qui ne propose que les bons choix *donne l'impression* que la règle existe. Elle n'existe que pour ceux qui passent par le formulaire. Au TD1, étape 4, vous en trouverez une.

## À retenir
- Une règle métier = **un seul endroit** : le service.
- Les outils du modèle appellent le service, jamais un dépôt ni un contrôleur.
- Si vous écrivez `if` sur une règle métier dans un contrôleur, remontez-la dans le service.

## Erreurs fréquentes
- Injecter un `Repository` directement dans un contrôleur (ou dans un outil du modèle).
- Mettre `@Transactional` sur le contrôleur plutôt que sur le service.

## Auto-test
<details class="qa" markdown="1"><summary>Une liste déroulante ne propose que les livres disponibles. La règle « on n'emprunte pas un livre déjà sorti » est-elle respectée ?</summary>

Seulement pour qui utilise la page. L'API et l'outil d'un modèle envoient ce qu'ils veulent : la règle doit être dans le **service**. La liste filtrée reste utile, mais c'est du confort, pas une protection.

</details>

<details class="qa" markdown="1"><summary>Un outil du modèle peut-il appeler `CreatureRepository` ?</summary>

Non : il passe par le service, sinon il contourne les règles métier et les transactions.

</details>
