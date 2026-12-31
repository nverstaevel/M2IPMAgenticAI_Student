Une heure environ, plus les téléchargements (environ 5 Go). Prévoyez 10 Go d'espace disque libre. **Les étapes 1 à 3 servent dès le TD1, les étapes 4 et 5 dès le TD2.** Faites-les chez vous : le réseau de la salle ne suffira pas pour tout le monde.

## 1. Java 21, Maven et Git

### Windows

1. **Java 21** : sur [adoptium.net](https://adoptium.net), téléchargez le JDK 21 au format `.msi`. Pendant l'installation, activez l'option **Set JAVA_HOME variable**.
2. **Git pour Windows** : [git-scm.com](https://git-scm.com/install/windows), options par défaut. Il apporte **Git Bash**, le terminal à utiliser pendant tout le cours : les commandes des sujets ne fonctionnent pas telles quelles dans PowerShell.
3. **Maven** : sur [maven.apache.org](https://maven.apache.org/download.cgi), téléchargez le *Binary zip archive* de la version 3 la plus récente (3.9 ou 3.10 ; pas la version 4). Décompressez-le, par exemple dans `C:\outils`. Cherchez ensuite « variables d'environnement » dans le menu Démarrer et ajoutez à `Path` le dossier `bin` de Maven.
4. Fermez puis rouvrez Git Bash.

### Mac

Installez [Homebrew](https://brew.sh) si vous ne l'avez pas, puis, dans le Terminal :

```bash
brew install --cask temurin@21
brew install maven git
echo 'export JAVA_HOME=$(/usr/libexec/java_home -v 21)' >> ~/.zshrc
source ~/.zshrc
```

### Contrôle

```bash
java -version
mvn -version      # doit afficher « Java version: 21 »
git --version
```

Si `mvn -version` affiche une autre version de Java, c'est `JAVA_HOME` qui est mal réglé.

## 2. Un IDE

Celui que vous connaissez : [IntelliJ IDEA](https://www.jetbrains.com/idea/download/) ou [Spring Tools](https://spring.io/tools) (Eclipse). Sur un Mac à puce Apple, prenez la version « Apple Silicon » ou « ARM64 ».

## 3. Le code du cours

Dans un dossier de travail, de préférence **hors de OneDrive ou d'iCloud** :

```bash
git clone https://github.com/nverstaevel/M2IPMAgenticAI_Student.git
cd M2IPMAgenticAI_Student/td1-clinique
mvn -q compile
cd ../td2-chat
mvn -q test-compile
```

Sans Git, téléchargez les dossiers en ZIP depuis la page [Code](code.html), puis lancez les mêmes commandes `mvn`.

Le premier passage de Maven télécharge les bibliothèques : plusieurs minutes. **Contrôle** : les deux commandes `mvn` se terminent sans « ERROR ». N'essayez pas de lancer le TD1 : il ne démarre pas encore, vous le compléterez en séance.

Dans l'IDE, ouvrez **le dossier d'un TD**, pas la racine du dépôt.

## 4. Un modèle sur votre machine

| Votre ordinateur | Ce qu'il faut faire |
|---|---|
| Windows, ou Mac à puce Apple (macOS 14 ou plus), 16 Go de mémoire | LM Studio, ci-dessous |
| La même chose avec 8 Go | LM Studio en fermant vos autres applications ; prévoyez surtout l'étape 5 |
| Mac à processeur Intel (macOS 14 ou plus) | LM Studio n'est pas compatible : prenez Ollama. Ce sera lent, prévoyez aussi l'étape 5 |
| Machine trop ancienne | passez à l'étape 5 |

### LM Studio

1. Installez [LM Studio](https://lmstudio.ai).
2. Dans la recherche de modèles, téléchargez `qwen/qwen3.5-4b` (environ 3 Go).
3. Avant de charger le modèle, réglez **Context Length** sur `8192` et désactivez **Enable Thinking**. Avec un contexte plus petit, les descriptions d'outils et l'historique ne tiennent pas ; avec la réflexion, chaque réponse devient très longue.
4. Chargez-le et dites-lui bonjour dans l'onglet de discussion.
5. Dans l'onglet **Developer**, démarrez le serveur. Il écoute sur le port 1234.

### Ollama

Installez [Ollama](https://ollama.com), puis :

```bash
ollama pull qwen3.5:4b        # 3,4 Go
```

### Contrôle avec le code du cours

Dans un premier terminal, depuis `td2-chat` :

```bash
mvn spring-boot:run -Dspring-boot.run.profiles=lmstudio      # avec Ollama : mvn spring-boot:run
```

Quand l'application a démarré, dans un second terminal :

```bash
curl -u gribouille:gribouille localhost:8080/api/diagnostic/modele
```

La réponse doit contenir `"statut":"OK"`. Le premier essai peut être trop long, le temps que le modèle se charge : relancez la commande. Modèle introuvable ? Tapez `export LMSTUDIO_MODEL=…` avec le nom exact affiché dans l'onglet *Developer*, puis relancez l'application.

## 5. Un plan B gratuit, en ligne

Créez un compte chez un fournisseur gratuit, au cas où votre machine serait trop lente ou le quota de votre premier choix épuisé. La recette [Choisir son modèle, gratuitement](recettes/choisir-son-modele.html) les compare. Aucun achat n'est demandé pour ce cours.

**Votre clé est personnelle** : ne la partagez pas et ne la mettez jamais dans Git.

## Liste de contrôle

- [ ] `mvn -version` affiche Java 21
- [ ] `td1-clinique` et `td2-chat` compilent sans erreur
- [ ] le TD1 s'ouvre dans mon IDE
- [ ] le diagnostic du modèle répond `OK`
- [ ] j'ai un compte chez un fournisseur en ligne

Un problème ? Commencez par la page [Dépannage](depannage.html). Sinon, demandez de l'aide **avant** la séance en donnant votre système (Windows ou Mac, quelle puce), l'étape, la commande tapée et le message d'erreur complet.
