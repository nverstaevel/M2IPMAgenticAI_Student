| Symptôme | Cause fréquente | Que faire |
| --- | --- | --- |
| `Connection refused` sur le port 1234 ou 11434 | le serveur du modèle est arrêté | LM Studio : onglet *Developer*, démarrer le serveur. Ollama : lancer l'application Ollama |
| `Connection refused` sur le port 8080 | votre application n'est pas démarrée, ou elle s'est arrêtée | lire la première erreur du terminal où tourne `mvn spring-boot:run` |
| `Port 8080 was already in use` | l'application d'un autre TD tourne encore | l'arrêter avec `Ctrl+C` dans son terminal, ou le bouton d'arrêt de l'IDE |
| Le modèle est introuvable (`model not found`, 404) | le nom demandé n'est pas celui du modèle chargé | [vérifier le modèle](recettes/verifier-modele.html) et recopier le nom exact |
| 401 ou 403 renvoyé par le fournisseur en ligne | clé absente, mal copiée, ou définie dans un autre terminal | redéfinir la variable dans le terminal qui lance l'application, puis relancer |
| 429, `rate limit`, quota dépassé | l'offre gratuite est épuisée pour la minute ou la journée | attendre, ou [passer à un autre fournisseur](recettes/choisir-son-modele.html). Le profil `simule` permet de continuer |
| Le modèle répond très lentement, ou la réponse est vide | réflexion activée, ou contexte trop petit | LM Studio : désactiver **Enable Thinking**, régler **Context Length** sur 8192 ([réglages](preparation.html#lm-studio)) |
| Maven affiche `release version 21 not supported` | Maven utilise un autre Java | `mvn -version` doit afficher Java 21 ; sinon, corriger `JAVA_HOME` ([installation](preparation.html)) |
