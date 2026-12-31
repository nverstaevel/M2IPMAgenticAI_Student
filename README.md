# M2IPMAgenticAI — Dépôt étudiants

📚 **Site d'aide aux TD** (sujets, indices progressifs, notions du cours, recettes, dépannage) : <https://nverstaevel.github.io/M2IPMAgenticAI_Student/>

Code fourni pour les TD « IA agentiques avec Spring AI » (M2 MIAGE IPM, Université Toulouse Capitole). Fil rouge : la clinique des créatures fantastiques du Dr Gribouille.

| Dossier | TD | Ce que vous faites |
|---|---|---|
| `td1-clinique` | TD1 | Application Spring Boot classique (JPA, services, API REST, pages) |
| `td2-chat` | TD2 | Chat interrogeant l'application (`ChatClient`, mémoire, outils) |
| `td3-outils-externes` | TD3 | Wikipédia, Excel, base externe, agenda, expérience de contexte |
| `td4-agent-react` | TD4 | Boucle ReAct écrite à la main, traces |
| `td5-agents-roles` | TD5 | Agents à rôles, scénarios `.md`, dossier PDF |
| `td6-mcp-jeu` | TD6 | Client MCP : Gribouille joue au jeu `jeu-bestiaire` |
| `jeu-bestiaire` | TD6 | Le jeu (serveur MCP), fourni, à ne pas modifier |
| `cours` | CM1 à CM3 | Les diapositives des cours (PDF et sources), aussi lisibles sur le site |

**Chaque dossier `tdN-…` est le point de départ du TD N** : il contient le corrigé du TD précédent, le code fourni du TD, et des squelettes (`À écrire`) pour ce que vous devez coder. Travaillez dans votre propre copie (clone, fork, ou [un ZIP par TD](https://nverstaevel.github.io/M2IPMAgenticAI_Student/code.html) : **Git est recommandé, pas obligatoire**), seul ou à deux, un dossier à la fois.

- JDK 21 requis : [préparer son ordinateur](https://nverstaevel.github.io/M2IPMAgenticAI_Student/preparation.html) (Windows et Mac). Ouvrez **le dossier d'un TD** (pas la racine) dans Spring Tools / IntelliJ : `File > Import > Maven > Existing Maven Projects`.
- Chaque TD s'exécute avec `mvn spring-boot:run` ; les profils de modèle (`lmstudio`, `gemini`, `nvidia`, `cloudflare`, `groq`, `openrouter`, `ragarenn`, `claude`, `simule`) se choisissent avec `-Dspring-boot.run.profiles=…`.

## Comment lire un dossier de TD

- **Fourni** : classes déjà écrites et testées, à lire mais pas à réécrire (la liste exacte est dans le `README.md` du dossier).
- **À écrire** : classes ou méthodes à compléter. Cherchez les marqueurs `// TODO TDn` (dans Eclipse : vue *Tasks*, dans IntelliJ : fenêtre *TODO*).
- **Corrigé du TD précédent** : le reste du code est la solution du TD N-1, pour que chacun reparte d'une base saine.
- Les tests des squelettes échouent tant que les `TODO` ne sont pas traités : c'est normal. La CI GitHub ne fait que compiler.

## Avant de lancer

- Un modèle de langage : en local (LM Studio, Ollama) ou par API, dont plusieurs gratuites, via un profil Spring ([comment choisir](https://nverstaevel.github.io/M2IPMAgenticAI_Student/recettes/choisir-son-modele.html)) ; sans modèle, le profil `simule` permet de faire tourner les tests. Les clés d'API ne vont jamais dans Git (variables d'environnement ou `application-local.yml`, déjà ignoré).
- Tenez un `JOURNAL.md` dans votre dossier de travail : 5 à 10 lignes par TD ; il sert à l'analyse critique du TD6.
- **TD6** : lancez d'abord le jeu (`mvn spring-boot:run` dans `jeu-bestiaire`, port 8090), puis la clinique avec le profil `jeu`.
- Les sujets et les diapositives sont sur le [site](https://nverstaevel.github.io/M2IPMAgenticAI_Student/).

## Améliorer le cours

Une erreur, un passage flou, un désaccord, une idée ? [Ouvrez une issue](https://github.com/nverstaevel/M2IPMAgenticAI_Student/issues/new/choose). [Comment écrire une issue utile](https://nverstaevel.github.io/M2IPMAgenticAI_Student/contribuer.html). Le dépôt est public : ni clé d'API, ni donnée personnelle.

## Crédits et usage de l'IA

Ce cours a été conçu par Nicolas Verstaevel avec l'aide d'une IA générative : fournisseur **Anthropic**, modèle **Claude Sonnet 5.5** (`claude-sonnet-5-5`) pour la phase de finalisation et **Claude Opus 5.6** (`claude-opus-5-6`) pour la relecture de décembre 2026, via l'application Claude (session agentique). Sur une phase de travail de novembre 2026, seule mesurée : 115 requêtes, 107 460 tokens de sortie, 440 083 tokens écrits en cache et 29 744 221 relus depuis le cache. Le total du cours est plus élevé. Détails sur la page « Crédits et usage de l'IA » du site (`site/content/credits.md`).
