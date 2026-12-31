# TD1 — La clinique des créatures fantastiques

## Objectifs de la séance

Vous terminez l'application de base, **sans IA** : une clinique vétérinaire avec son API, ses pages et ses tests. Au TD2, un modèle de langage viendra appeler ses services. Ce que vous écrivez aujourd'hui sera donc utilisé par un client qui ne lit pas la documentation, se trompe avec aplomb et réessaie : la clinique doit tenir **quoi qu'on lui demande**.

C'est un TD de conception, pas de frappe : une trentaine de lignes à écrire, beaucoup à prévoir et à vérifier.

À la fin de la séance, vous saurez :

1. **modéliser** des relations JPA et dire qui porte la clé étrangère ;
2. **placer** une règle de gestion là où aucun client ne peut la contourner, et le justifier ;
3. **prouver** qu'une protection sert à quelque chose, en l'enlevant pour voir le test échouer ;
4. **prédire** la réponse d'une API sécurisée (200, 201, 400, 401 ou 302, 403, 404, 409) avant de l'appeler ;
5. **écrire un message d'erreur** qui permet à son lecteur, humain ou modèle, de se corriger ;
6. **évaluer** le code proposé par un assistant IA au lieu de le croire.

**Vous avez réussi si** `mvn verify` est vert avec votre test en plus, et si aucune demande absurde ne passe, même envoyée directement à l'API, sans passer par vos pages.

| 🧰 Fourni, prêt à l'emploi | 🧠 À vous |
| --- | --- |
| `pom.xml`, configuration, `data.sql`, DTO, exceptions, **dépôts Spring Data**, contrôleurs REST et web, **gabarits Thymeleaf**, **configuration de sécurité**, **tests** (dont `ConcurrenceTest`), `Espece` et `Creature` (modèle de relation) | quatre **relations JPA** et deux **méthodes** de `CliniqueService` (6 `TODO TD1` en tout), une **règle manquante** que vous découvrirez, son **test**, vos **prédictions**, le journal |

Le TD tient en **deux blocs d'environ 1 h 30**. Chacun se termine sur un état stable : vous pouvez vous arrêter entre les deux.

Chaque étape suit la même forme : **Objectif**, **Pas à pas**, **Point de contrôle**. Ne passez pas à l'étape suivante tant que le point de contrôle n'est pas bon.

## Avant la séance

- [ ] Votre ordinateur est prêt : suivez [Préparer son ordinateur](https://nverstaevel.github.io/M2IPMAgenticAI_Student/preparation.html), pour Windows ou Mac (une heure, plus les téléchargements).
- [ ] Java 21, Maven et un IDE installés (Git est recommandé, pas obligatoire). `java -version` et `mvn -version` répondent.
- [ ] Le squelette compile : `mvn -q compile` passe avant que vous écriviez quoi que ce soit. L'application ne démarre pas encore, et les tests échouent : c'est normal, il manque les relations (étape 2).
- [ ] À relire si besoin : la partie « Rappel Spring Boot » du CM1, vue en séance.

## Ressources

| Ressource | Pour quoi faire | Quand |
| --- | --- | --- |
| Support de CM1, section « Rappel Spring Boot » | les couches, l'injection, une entité, un service, un test | avant la séance |
| [Spring Boot : documentation de référence](https://docs.spring.io/spring-boot/index.html) | configuration, tests, `data.sql` | toute la séance |
| [Spring Data JPA](https://docs.spring.io/spring-data/jpa/reference/) | `@Query`, `@Lock` | étapes 3 et 5 |
| [Spring Petclinic](https://github.com/spring-projects/spring-petclinic) | un exemple d'organisation en couches | à consulter, pas à copier |
| [Thymeleaf](https://www.thymeleaf.org/documentation.html) | gabarits, `th:each`, formulaires | étape 4 |
| [Spring Security](https://docs.spring.io/spring-security/reference/) | chaîne de filtres, utilisateurs en mémoire | étape 6 |
| [Hibernate Validator](https://hibernate.org/validator/) | contraintes `@NotBlank`, `@NotNull` | étape 6 |

## Le modèle de données

| Entité | Champs | Relations |
| --- | --- | --- |
| Proprietaire | id, nom, prenom, ville, telephone | possède plusieurs créatures |
| Espece | id, nom, habitat | une espèce par créature |
| Creature | id, nom, dateNaissance, espece, proprietaire | a plusieurs consultations |
| Soigneur | id, nom, especesSoignees | soigne plusieurs espèces |
| Consultation | id, dateHeure, creature, soigneur, motif, diagnostic, traitement, tarif | diagnostic et traitement vides tant que la consultation n'a pas eu lieu |

Le jeu de données du squelette est loufoque à dessein : un dragon enrhumé, une licorne au sabot fêlé, un yéti allergique à l'été, un loup-garou insomniaque, un vampire anémique, un phénix qui récidive. Un extrait figure en annexe.

## Parcours guidé

| Étape | Durée | Vous faites | Point de contrôle |
| --- | --- | --- | --- |
| **Bloc A — Modéliser et décider** | **1 h 15** | | |
| 1. Lire le modèle | 20 min | lire `data.sql`, remplir le tableau de conception | tableau rempli, erreur de démarrage expliquée |
| 2. Écrire les relations | 25 min | 4 `TODO TD1` dans `domain` | l'application démarre |
| 3. La règle du créneau | 30 min | 2 `TODO TD1` dans `CliniqueService` | `CliniqueServiceTest` est vert |
| **Bloc B — Protéger et prouver** | **1 h 20** | | |
| 4. La règle qui manque | 25 min | trouver la faille, déplacer la règle, écrire son test | votre test est vert, la demande absurde est refusée |
| 5. Casser le verrou | 15 min | enlever une protection, observer, la remettre | vous avez vu `ConcurrenceTest` échouer, puis repasser au vert |
| 6. Prédire l'API et la sécurité | 25 min | deux tableaux de prédictions, puis vérification | au moins 8 prédictions justes sur 10 |
| 7. Faire relire par une IA | 15 min | comparer son code au vôtre | trois écarts relevés ; `mvn verify` est vert |

Il reste une marge dans chaque bloc pour les imprévus.

### Étape 1 — Lire le modèle

**Objectif.** Comprendre ce que `data.sql` attend, avant d'écrire la moindre relation.

**Pas à pas.**

1. 🧰 Lisez `src/main/resources/data.sql` et `application.properties`. Les tables ne sont pas écrites à la main : Hibernate les crée à partir des entités (`ddl-auto=create-drop`), puis exécute `data.sql`.
2. Lancez l'application (`CliniqueApplication`, ou `mvn spring-boot:run`). Elle échoue. Notez dans votre journal la **première** erreur : c'est elle qui compte, les suivantes en découlent.
3. 🧠 Remplissez ce tableau dans `JOURNAL.md`. La dernière colonne est la plus importante.

| Relation | Cardinalité (1-N, N-N…) | Obligatoire ? | Colonne ou table de jointure dans `data.sql` | Quelle entité porte la clé ? |
| --- | --- | --- | --- | --- |
| Créature → Espèce | | | `espece_id` | |
| Créature → Propriétaire | | | | |
| Consultation → Créature | | | | |
| Consultation → Soigneur | | | | |
| Soigneur ↔ Espèce | | | `soigneur_espece` | |

**Point de contrôle.** Aucune case vide, et vous pouvez dire à votre voisin pourquoi il n'y a pas de colonne `creature_id` dans la table `proprietaire`.

### Étape 2 — Écrire les relations

**Objectif.** Traduire le tableau en annotations JPA. Notion : *Entités JPA*. Recette : *Entités et données*.

**Pas à pas.**

1. 🧰 `Creature` est écrite en entier : c'est votre modèle. `@ManyToOne(fetch = FetchType.LAZY, optional = false)` se lit « plusieurs créatures pour une espèce, l'espèce est obligatoire, on ne la charge que si on la lit ».
2. 🧠 Dans `Consultation`, complétez les deux relations, vers `Creature` et vers `Soigneur`.
3. 🧠 Dans `Proprietaire`, la liste `creatures` est le **côté miroir** : pas de clé étrangère ici. Quel attribut le dit, et quel nom de champ faut-il citer ?
4. 🧠 Dans `Soigneur`, la relation passe par une table de jointure. Votre tableau contient déjà son nom et ses colonnes ; la notion *Entités JPA* montre la forme de l'annotation sur un autre exemple.
5. Relancez l'application.

**Point de contrôle.** L'application démarre, et le test `unProprietaireRetrouveSesCreatures` est vert :

```bash
mvn test -Dtest=CliniqueServiceTest#unProprietaireRetrouveSesCreatures
```

### Étape 3 — La règle du créneau

**Objectif.** Écrire la règle « un soigneur ne peut pas être à deux endroits à la fois ».

Les signatures des sept méthodes sont **imposées** : les outils du TD2 les appelleront telles quelles.

| Méthode | Rôle | Lecture ou écriture | Écrite ? |
| --- | --- | --- | --- |
| `rechercherProprietaires(nom)` | recherche partielle, insensible à la casse | lecture | 🧰 fournie |
| `trouverProprietaire(id)` | une fiche | lecture | 🧰 fournie |
| `creaturesDuProprietaire(proprietaireId)` | créatures d'un propriétaire | lecture | 🧰 fournie |
| `consultationsDeLaCreature(creatureId)` | historique, plus récent d'abord | lecture | 🧰 fournie |
| `soigneursPourEspece(espece)` | soigneurs compétents | lecture | 🧰 fournie |
| `planifierConsultation(creatureId, soigneurId, dateHeure, motif)` | crée une consultation | écriture | 🧠 à vous |
| `enregistrerDiagnostic(consultationId, diagnostic, traitement)` | clôt une consultation | écriture | 🧠 à vous |

Règles : une consultation dure 30 minutes ; deux consultations d'un même soigneur ne se chevauchent pas ; un diagnostic ne s'écrit qu'une fois.

**Pas à pas.**

1. 🧰 Lisez `creaturesDuProprietaire` : vérifier que la ressource existe, appeler le dépôt, convertir en DTO. Toutes les méthodes suivent ce motif.
2. 🧠 **Sur papier d'abord.** Le soigneur est pris à 14 h 00. Pour chaque demande, acceptée ou refusée : 14 h 10, 13 h 40, 13 h 30, 14 h 30 ? Déduisez-en les deux bornes entre lesquelles aucune autre consultation ne doit commencer. Sont-elles incluses ou exclues ?
3. 🧰 Lisez `ConsultationRepository.quiCommencentEntre` : ses bornes correspondent-elles à votre réponse ?
4. 🧠 Écrivez `planifierConsultation` en suivant le commentaire. Pour le soigneur, utilisez bien `findByIdPourPlanification` : l'étape 5 montrera pourquoi.
5. 🧠 Écrivez `enregistrerDiagnostic`.

```bash
mvn test -Dtest=CliniqueServiceTest
```

**Point de contrôle.** `CliniqueServiceTest` est vert. Lisez le message de `messageConflit` : il donne le créneau **occupé**, pas seulement un refus. À écrire dans le journal : que pourrait faire un modèle de langage de cette phrase, qu'il ne pourrait pas faire avec « Erreur 409 » ?

> **Fin du bloc A.** Votre application fonctionne et ses tests de service sont verts. Gardez-en une copie.

### Étape 4 — La règle qui manque

**Objectif.** Découvrir qu'une règle placée au mauvais endroit ne protège rien, et la remettre à sa place. Notion : *Couches Spring*. Recette : *Règle métier et test*.

**Pas à pas.**

1. 🧰 Lancez l'application, ouvrez <http://localhost:8080> (`gribouille` / `gribouille`), cherchez « fumerolle » et planifiez une consultation pour **Flammèche**, le dragon. Quels soigneurs le formulaire vous propose-t-il ?
2. 🧠 **Prédisez**, puis lancez : le soigneur 3 est M. Vespéral, qui soigne les vampires et les loups-garous.

```bash
curl -i -u gribouille:gribouille -H 'Content-Type: application/json' \
  -d '{"creatureId":1,"soigneurId":3,"dateHeure":"2027-03-12T14:00:00","motif":"toux"}' \
  localhost:8080/api/consultations
```

3. 🧠 Que s'est-il passé ? Trouvez la ligne de code qui, dans l'application, connaît la règle « un soigneur ne prend que les espèces qu'il soigne ». Dans quelle couche est-elle ? Qui protège-t-elle, et qui ne protège-t-elle pas ?
4. 🧠 **Le test d'abord.** Écrivez dans `CliniqueServiceTest` un test qui demande cette consultation et attend un refus : le bon type d'exception (`OperationInvalideException`) **et** un message utile. Lancez-le : il échoue, c'est voulu.
5. 🧠 Ajoutez la règle dans `planifierConsultation`. Votre message doit permettre de se corriger : que faut-il dire à celui qui s'est trompé de soigneur ?

**Point de contrôle.** Votre test est vert, la commande `curl` répond maintenant 400 avec votre phrase, et le formulaire fonctionne toujours. À écrire dans le journal : au TD2, le modèle n'utilisera pas le formulaire. Qu'aurait-il pu faire sans votre correction ?

### Étape 5 — Casser le verrou

**Objectif.** Vérifier qu'une protection invisible sert vraiment à quelque chose.

**Pas à pas.**

1. 🧰 Lisez `ConcurrenceTest` : deux demandes identiques partent au même instant, une seule doit réussir. Lancez-le (`mvn test -Dtest=ConcurrenceTest`) : il est vert.
2. 🧠 **Prédisez** : dans `planifierConsultation`, si vous remplacez `findByIdPourPlanification` par `findById`, quels tests de `CliniqueServiceTest` et de `ConcurrenceTest` échoueront ?
3. Faites le remplacement, lancez **tous** les tests, puis **remettez le verrou**.
4. 🧠 Dessinez dans le journal l'ordre des opérations qui laisse passer les deux demandes : qui lit quoi, qui écrit quand ?

**Point de contrôle.** Vous avez vu `ConcurrenceTest` échouer, puis repasser au vert, et votre dessin explique pourquoi les autres tests n'ont rien vu.

### Étape 6 — Prédire l'API et la sécurité

**Objectif.** Savoir dire, avant de lancer une requête, ce que l'API répondra. Notions : *API REST et validation*, *Sécurité basique*.

**Pas à pas.**

1. 🧰 Lisez `ApiController`, `ApiExceptionHandler` et `SecurityConfig`. Deux utilisateurs en mémoire : `gribouille` (rôle PERSONNEL) et `visiteur` (rôle LECTURE). Le mot de passe est l'identifiant : **jamais ailleurs que dans un TD**.
2. 🧠 Recopiez les deux tableaux dans votre journal et remplissez la prédiction **avant** d'essayer.

| Requête (`-u gribouille:gribouille`) | Prédiction | Observé |
| --- | --- | --- |
| `GET /api/proprietaires?nom=brume` | | |
| `GET /api/creatures/9999/consultations` | | |
| `POST /api/consultations` avec `{}` | | |
| `POST /api/consultations` sur un créneau libre | | |
| le même `POST`, une deuxième fois | | |
| `POST /api/consultations` avec `"dateHeure":"demain"` | | |

| Requête | anonyme | `visiteur` |
| --- | --- | --- |
| `GET /api/proprietaires` | | |
| `POST /api/consultations` | | |

3. Vérifiez avec `curl -i` (qui affiche le code), en changeant l'option `-u` ou en l'enlevant pour l'anonyme.
4. Lancez `mvn test -Dtest=ApiTest`, qui vérifie une partie de ces cas.

**Point de contrôle.** Au moins 8 prédictions justes sur 10. Pour chaque erreur, une ligne dans le journal : qu'aviez-vous mal compris ? Deux questions à discuter : pourquoi `{}` et `"demain"` donnent-ils le même code alors que deux méthodes différentes les traitent ? Pourquoi la protection CSRF est-elle désactivée pour l'API mais pas pour les pages ?

### Étape 7 — Faire relire par une IA

**Objectif.** Se servir d'un assistant IA comme d'un collègue dont on vérifie le travail.

**Pas à pas.**

1. 🧠 Donnez à l'assistant de votre choix **uniquement** ceci : « Écris en Spring Boot une méthode `planifierConsultation(creatureId, soigneurId, dateHeure, motif)`. Une consultation dure 30 minutes et un soigneur ne peut pas avoir deux consultations qui se chevauchent. »
2. 🧠 Comparez sa réponse à votre code, sans l'exécuter :

| Question | Son code | Le vôtre |
| --- | --- | --- |
| 13 h 30 et 14 h 30 sont-ils acceptés quand 14 h 00 est pris ? | | |
| Deux demandes simultanées ? | | |
| La compétence du soigneur ? En parle-t-il ? | | |
| Que dit le message d'erreur à celui qui le lit ? | | |

3. 🧠 Que faudrait-il ajouter à la demande pour obtenir le code dont la clinique a besoin ? Reformulez-la en trois phrases.

```bash
mvn verify
```

**Point de contrôle.** Trois écarts relevés dans le journal (ou une phrase expliquant pourquoi il n'y en a pas), et `mvn verify` est vert. Sans assistant sous la main, échangez votre code avec un autre groupe et remplissez le même tableau.

## En cas de blocage

| Symptôme | Cause fréquente | Que faire |
| --- | --- | --- |
| Erreur au démarrage sur une association (`Consultation.creature`, `Soigneur.especesSoignees`…) | relation pas encore déclarée | c'est l'étape 2 : relire le tableau de l'étape 1 |
| `Table "SOIGNEUR_ESPECE" not found` ou une colonne introuvable | nom qui ne correspond pas à `data.sql` | comparer `@JoinTable` au tableau de l'étape 1 |
| `UnsupportedOperationException : À écrire` | un `TODO TD1` n'est pas encore écrit | normal tant que vous n'avez pas fait l'étape |
| `LazyInitializationException` | entité lue hors de la transaction | renvoyer un DTO, construit dans le service |
| Le créneau de 14 h 30 est refusé alors qu'il est libre | bornes incluses au lieu d'exclues | reprendre l'exemple de l'étape 3 sur papier |
| Étape 4 : tous les soigneurs sont refusés | deux objets `Espece` comparés avec `==` | comparer leurs identifiants |
| Le `curl` de l'étape 4 répond 409 | le créneau est déjà pris par un essai précédent | changer l'heure, ou redémarrer (la base est en mémoire) |
| 403 sur un `POST` avec `visiteur` | c'est la règle : LECTURE ne peut pas écrire | utiliser `gribouille` |
| Pas de console H2 | module séparé dans Spring Boot 4 | inspecter les données par l'API |

## Questions de réflexion

1. Pourquoi exposer des DTO plutôt que des entités JPA ? Qu'est-ce qui fuite si vous exposez `Proprietaire` telle quelle ?
2. Pour chaque règle du TD (créneau, compétence, diagnostic unique), qui pourrait la contourner si elle était dans le contrôleur ? dans la page web ? dans une contrainte de base de données ?
3. Rien n'empêche de planifier une consultation dans le passé. Est-ce un oubli ou un choix ? Où l'écririez-vous ?
4. Quelles méthodes sont des lectures, lesquelles des écritures ? Lesquelles laisseriez-vous un modèle appeler seul ?

## Livrable

- Le dossier `td1-clinique` : l'application démarre et `mvn verify` est vert, avec votre test en plus.
- Dans `JOURNAL.md` : le tableau de conception (étape 1), le dessin de l'étape 5, les prédictions (étape 6), la comparaison (étape 7) et une réponse aux questions des étapes 3 et 4.

## Pour aller plus loin

- Refuser une consultation dans le passé, avec un test qui ne cassera pas l'an prochain (indice : `Clock`).
- Proposer dans le message de conflit le prochain créneau libre du soigneur.
- Une méthode `statistiquesParEspece()` : nombre de consultations et tarif moyen par espèce.

## Annexe : extrait du jeu de données

Cet extrait montre les données avec des identifiants écrits en dur, pour que vous voyiez les liens. Le vrai `data.sql` fourni n'écrit aucun identifiant : il retrouve les clés étrangères par le nom, par exemple `(SELECT id FROM espece WHERE nom = 'Dragon')`. C'est plus robuste avec des identifiants générés.

```sql
INSERT INTO espece (id, nom, habitat) VALUES
  (1, 'Dragon', 'montagne'), (2, 'Licorne', 'forêt'), (3, 'Yéti', 'glacier'),
  (4, 'Loup-garou', 'forêt'), (5, 'Vampire', 'château'), (6, 'Phénix', 'volcan');

INSERT INTO proprietaire (id, nom, prenom, ville, telephone) VALUES
  (1, 'Brumevent', 'Morgane', 'Brécilien', '0600000001'),
  (2, 'Fumerolle', 'Gaspard', 'Pic-du-Dragon', '0600000002'),
  (3, 'Clairdelune', 'Ondine', 'Val-des-Ombres', '0600000003');

INSERT INTO creature (id, nom, date_naissance, espece_id, proprietaire_id) VALUES
  (1, 'Flammèche', '1824-03-02', 1, 2),
  (2, 'Paillette', '1990-06-21', 2, 1),
  (3, 'Grognon', '1957-12-01', 3, 2),
  (4, 'Lunatique', '1988-10-31', 4, 3),
  (5, 'Monsieur Crépuscule', '1731-02-14', 5, 3),
  (6, 'Rebelote', '1203-04-01', 6, 1);
```
