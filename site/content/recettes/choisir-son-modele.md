---
title: Choisir son modèle, gratuitement
resume: Local ou hébergé, avec ou sans carte bancaire : comparer, choisir, brancher par un profil.
td: td2, td3, td4, td5, td6
famille: modele
ordre: 0
notions: profils-secrets, tokens-contexte
---
## En bref
- **Votre machine a 8 Go de mémoire ou plus ?** Commencez en local, avec Ollama : aucun quota, aucune clé, rien ne sort de chez vous.
- **Trop lent ?** Prenez une API gratuite. Préparez-en **deux** : les quotas s'épuisent, souvent en pleine séance.
- **Rien ne marche ?** Le profil `simule` permet de continuer sans modèle.

> Offres vérifiées le **31 décembre 2026**. Elles changent sans prévenir : en deux mois, Mistral a retiré l'API de son offre gratuite et Groq a divisé ses requêtes quotidiennes par dix. Le quota qui compte est celui affiché sur votre compte.

## Ce que consomme un TD
Une question au chat n'est **pas** une requête. Le modèle demande un outil, l'application l'exécute, puis rappelle le modèle : au moins **deux requêtes**, souvent quatre ou cinq pour un agent. Les descriptions d'outils et l'historique sont renvoyés à chaque fois.

## Comparer

| Fournisseur | Profil | Quota gratuit | Inscription | Pour quels TD |
|---|---|---|---|---|
| **Ollama**, sur votre machine | aucun | illimité | aucune | tous, à la vitesse de votre machine |
| **LM Studio**, sur votre machine | `lmstudio` | illimité | aucune | tous, avec une interface graphique |
| **Google Gemini** (Flash-Lite) | `gemini` | environ 500 requêtes par jour, 10 à 15 par minute | compte Google, sans carte | TD2 à TD5 |
| **NVIDIA** | `nvidia` | environ 40 requêtes par minute, pas de plafond quotidien annoncé | compte, SMS parfois demandé, sans carte | tous, y compris le jeu du TD6 |
| **Cloudflare** Workers AI | `cloudflare` | 10 000 « neurones » par jour, soit quelques centaines d'appels courts | compte, sans carte | TD2 à TD4 |
| **Groq** | `groq` | 100 requêtes par jour, 10 par minute, 8 000 tokens par minute | compte, sans carte | TD2, ou en secours |
| **OpenRouter** (modèles `:free`) | `openrouter` | 50 requêtes par jour, 20 par minute | compte, sans carte | en secours |
| **RAGaRenn**, université de Rennes | `ragarenn` | pas de quota chiffré, usage raisonnable | compte universitaire, **si votre accès est ouvert** | à tester : voir plus bas |

Les chiffres de Gemini et de NVIDIA viennent d'utilisateurs : ces fournisseurs ne les publient pas. Ceux de Groq, d'OpenRouter et de Cloudflare viennent de leur documentation.

**À éviter pour ce cours.** Mistral : l'API demande désormais un paiement. Cerebras : carte bancaire exigée. GitHub Models : service fermé en juillet 2026.

## Local : Ollama
```bash
ollama pull qwen3.5:4b                       # 3,4 Go
cd td2-chat && mvn spring-boot:run           # aucun profil à indiquer
```

| Votre machine | Modèle | Pour l'utiliser |
|---|---|---|
| 8 Go de mémoire, ou pas de carte graphique | `qwen3.5:4b` (3,4 Go) | c'est le réglage par défaut |
| 16 Go, ou carte graphique de 8 Go | `qwen3.5:9b` (6,6 Go) | variable `OLLAMA_MODEL=qwen3.5:9b` |
| Vous avez déjà `qwen2.5:7b` (4,7 Go) | il convient aussi | variable `OLLAMA_MODEL=qwen2.5:7b` |

Sur un portable sans carte graphique, comptez une quinzaine de tokens par seconde avec le modèle de 4 milliards de paramètres : lisible en direct, mais un agent à cinq étapes demande de la patience. Ce modèle sait « réfléchir » avant de répondre ; c'est coupé dans les TD, car chaque réponse coûterait bien plus de tokens.

## Local : LM Studio
Même modèle, avec une interface graphique : `qwen/qwen3.5-4b`, **Context Length** à 8192, **Enable Thinking** désactivé, puis le serveur dans l'onglet *Developer*. Les étapes sont dans [Préparer son ordinateur](../preparation.html#lm-studio).

## Hébergé : créer une clé et lancer

| Profil | Où créer la clé | Variables à définir |
|---|---|---|
| `gemini` | aistudio.google.com | `GEMINI_API_KEY` |
| `nvidia` | build.nvidia.com | `NVIDIA_API_KEY` |
| `cloudflare` | dash.cloudflare.com, section Workers AI | `CLOUDFLARE_ACCOUNT_ID` et `CLOUDFLARE_API_TOKEN` |
| `groq` | console.groq.com | `GROQ_API_KEY` |
| `openrouter` | openrouter.ai | `OPENROUTER_API_KEY` |
| `ragarenn` | votre instance RAGaRenn, *Réglages > Compte > Clés d'API* | `RAGARENN_API_KEY` et `RAGARENN_MODEL` |

```bash
export NVIDIA_API_KEY=…                      # Git Bash, Mac ou Linux
mvn spring-boot:run -Dspring-boot.run.profiles=nvidia
curl -u gribouille:gribouille localhost:8080/api/diagnostic/modele      # "statut":"OK" ?
```

Le modèle de chaque profil se change par une variable (`NVIDIA_MODEL`, `GEMINI_MODEL`, `OPENROUTER_MODEL`, `CLOUDFLARE_MODEL`), sans toucher au code.

## RAGaRenn : l'IA de l'enseignement supérieur
RAGaRenn héberge des modèles ouverts dans un centre de données breton, pour les établissements d'enseignement supérieur. C'est l'option la plus intéressante pour des données qui doivent rester en France. Trois points à vérifier **avant** la séance :

1. **Votre accès.** Connectez-vous avec votre compte universitaire (choix « ESR »). L'accès des étudiants dépend de l'établissement.
2. **La clé.** Si la section *Clés d'API* n'apparaît pas dans vos réglages, elle n'est pas ouverte pour votre compte.
3. **Le modèle.** La liste évolue, demandez-la :

```bash
curl -H "Authorization: Bearer $RAGARENN_API_KEY" https://sso-chat.ragarenn.univ-rennes.fr/api/models
export RAGARENN_MODEL=…                      # un identifiant de la liste
```

Certains modèles ne répondent que de 7 h à 19 h, du lundi au samedi. **L'appel d'outils n'est pas documenté** : passez la grille du TD2 avant de compter dessus.

## Vérifier qu'un modèle convient
Un modèle qui bavarde bien peut être incapable d'appeler un outil. Le seul test qui compte est la **grille du TD2, étape 4** : trois questions, et vous regardez dans les logs si l'outil est appelé avec les bons arguments.

## Pièges
- **Erreur 429** : quota atteint. À la minute, attendez ; à la journée, changez de profil. Relancer en boucle ne fait qu'aggraver.
- **Une clé par personne.** Les quotas se comptent par compte : une clé partagée par le groupe s'épuise en quelques minutes.
- **`openrouter/free`** change de modèle à chaque appel : vos mesures ne se compareraient pas. Choisissez un modèle précis.
- **Comparer deux architectures avec deux modèles différents** ne prouve rien. Gardez le même pendant toute une expérience, et notez-le.
- **Vos prompts partent chez le fournisseur.** Données fictives uniquement, comme dans tout le cours.
