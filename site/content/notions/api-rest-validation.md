---
title: API REST, validation et erreurs
resume: Le contrôleur valide l'entrée et traduit les exceptions métier en codes HTTP.
cm: CM1 — Un contrôleur REST traduit HTTP en appels de service ; Valider les entrées, traduire les erreurs
td: td1
famille: spring
ordre: 4
---
## L'idée
Le contrôleur **valide** ce qui entre et **traduit** les erreurs métier en codes HTTP lisibles. Il ne décide de rien d'autre.

## Comprendre

{{fig:http_erreurs}}

| Situation | Code | Comment |
|---|---|---|
| champ manquant ou vide | 400 | `@Valid` + contraintes sur le `record` d'entrée |
| JSON illisible, ou `"demain"` à la place d'une date | 400 | la conversion échoue avant la validation : `HttpMessageNotReadableException` |
| demande contraire à une règle (diagnostic déjà saisi…) | 400 | `OperationInvalideException` |
| entité absente | 404 | exception dédiée |
| conflit de créneau | 409 | `@RestControllerAdvice` qui traduit `ConflitDeCreneauException` |
| non connecté / mauvais rôle | 401 / 403 | Spring Security |

```
POST /api/consultations ─▶ contrôleur ─▶ service ──✗ ConflitDeCreneauException
                          ◀── 409  { "status": 409, "detail": "Le soigneur 1 (Dr Gribouille) est déjà pris le 12/03 de 14h00 à 14h30…" }
```

Le corps suit un format standard, `ProblemDetail` : le champ `detail` porte la phrase à lire. Elle est écrite **pour que son lecteur se corrige** : au TD2, l'outil la renverra telle quelle au modèle, qui pourra proposer 14 h 30 au lieu de réessayer au hasard.

## À retenir
- Entrée : `record` + `@Valid`. Sortie : DTO.
- Un seul endroit (`@RestControllerAdvice`) traduit les exceptions en réponses.

## Erreurs fréquentes
- Renvoyer l'entité JPA directement (relations paresseuses, boucles de sérialisation).
- Renvoyer 500 pour une erreur de l'utilisateur : c'est un 4xx.

## Auto-test
Q: Quel code pour une consultation qui chevauche une autre ?
R: 409 (conflit), avec un message qui dit quel soigneur est pris, et de quand à quand.
