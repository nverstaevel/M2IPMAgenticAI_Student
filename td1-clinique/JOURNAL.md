# Journal de bord

Notez ici, à chaque TD : ce que vous avez fait, ce qui a cassé, ce que vous avez compris, ce que l'IA vous a suggéré et ce que vous en avez gardé ou rejeté.

## TD1
### Étape 1 — Tableau de conception
| Relation | Cardinalité | Obligatoire ? | data.sql | Qui porte la clé ? |
| --- | --- | --- | --- | --- |
| Créature → Espèce | | | `espece_id` | |
| Créature → Propriétaire | | | | |
| Consultation → Créature | | | | |
| Consultation → Soigneur | | | | |
| Soigneur ↔ Espèce | | | `soigneur_espece` | |

### Étape 3 — La règle du créneau
Le soigneur est pris à 14 h 00 :
| Demande | 14 h 10 | 13 h 40 | 13 h 30 | 14 h 30 |
| --- | --- | --- | --- | --- |
| Acceptée ou refusée ? | | | | |

- Mes deux bornes, incluses ou exclues :
- Que peut faire un modèle de la phrase de `messageConflit`, qu'il ne pourrait pas faire avec « Erreur 409 » ?

### Étape 4 — La règle qui manque
- Ma prédiction pour le dragon confié au soigneur 3 :
- Où était la règle, et qui contournait-on ?
- Qu'aurait pu faire un modèle sans ma correction ?

### Étape 5 — Casser le verrou
- Tests qui échouent sans verrou (prédiction, puis observé) :
- L'ordre des opérations qui laisse passer les deux demandes :

### Étape 6 — Prédictions
| Requête (gribouille) | Prédiction | Observé |
| --- | --- | --- |
| GET /api/proprietaires?nom=brume | | |
| GET /api/creatures/9999/consultations | | |
| POST /api/consultations avec {} | | |
| POST sur un créneau libre | | |
| le même POST, une deuxième fois | | |
| POST avec "dateHeure":"demain" | | |

| Requête | anonyme | visiteur |
| --- | --- | --- |
| GET /api/proprietaires | | |
| POST /api/consultations | | |

- Mes erreurs de prédiction, et ce que j'avais mal compris :

### Étape 7 — Faire relire par une IA
Assistant utilisé :
| Question | Son code | Le mien |
| --- | --- | --- |
| 13 h 30 et 14 h 30 acceptés ? | | |
| Deux demandes simultanées ? | | |
| La compétence du soigneur ? | | |
| Le message d'erreur ? | | |

- Ma demande reformulée en trois phrases :

### Notes
-
