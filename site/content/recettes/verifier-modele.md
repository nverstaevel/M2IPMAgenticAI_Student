---
title: Brancher et vérifier un fournisseur de modèle
resume: Choisir Ollama, LM Studio ou une API, puis prouver en une commande que ça répond.
td: td2
famille: modele
ordre: 1
notions: profils-secrets, tester-sans-modele, chatclient-prompt
---
## Quand l'utiliser
Avant tout TD à partir du TD2, et dès qu'un comportement vous paraît bizarre.

## Les étapes
1. Choisissez **un** fournisseur (qui gère l'appel d'outils) :

| Fournisseur | Mise en route | Profil |
|---|---|---|
| Ollama (défaut) | `ollama pull qwen3.5:4b` | aucun |
| LM Studio | démarrer le serveur local (port 1234) | `lmstudio` |
| Une API gratuite | une clé dans une variable d'environnement : voir *Choisir son modèle* | `gemini`, `nvidia`, `cloudflare`, `groq`, `openrouter`, `ragarenn` |
| Claude (payant) | variable `ANTHROPIC_API_KEY` | `claude` |
| Aucun modèle | réponses déterministes | `simule` |

2. Pour LM Studio, mettez le **nom exact du modèle** (onglet *Developer*) dans `application-local.yml` (copié depuis `application-local.yml.example`, ignoré par Git).
3. Lancez : `mvn spring-boot:run -Dspring-boot.run.profiles=lmstudio`
4. Contrôlez :

```bash
curl -u gribouille:gribouille localhost:8080/api/diagnostic/modele
# {"modele":"…","statut":"OK","dureeMs":…}
```

## Pièges
- **Clé d'API dans un fichier suivi par Git** : jamais. Variable d'environnement ou `application-local.yml`.
- **Modèle local sans appel d'outils** : le modèle ne rappelle jamais d'outil. Changez de modèle.
- **Port ou URL** : pour LM Studio, l'URL contient `/v1` (`http://localhost:1234/v1`).
- Ne passez pas la séance à chercher : si `statut` n'est pas `OK`, lisez le message d'erreur renvoyé, il dit presque toujours quoi corriger.
