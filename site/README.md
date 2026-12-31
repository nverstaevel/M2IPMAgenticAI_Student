# Site d'aide aux TD

Site statique (GitHub Pages) : https://nverstaevel.github.io/M2IPMAgenticAI_Student/

Il est construit par `python site/build.py` (dépendances : `pip install markdown pygments`), résultat dans `site/_build/` (ignoré par Git). Le workflow `.github/workflows/pages.yml` le publie à chaque push sur `main`.

| Contenu | Où le modifier |
|---|---|
| Sujets des TD | `site/content/sujets/*.md` (copie de `supports/sujets` du dépôt enseignant, sans les notes enseignant) |
| Fiches Notions | `site/content/notions/*.md` (en-tête : `title`, `resume`, `cm`, `td`) |
| Architectures (design patterns) | `site/content/patterns/*.md` (en-tête : `title`, `famille`, `niveau`, `cout`, `controle`, `resume`, `td`, `notions`, `recettes`) |
| Schémas | `site/figures.py` (SVG ; insérer `{{fig:nom}}` dans un Markdown) |
| Recettes | `site/content/recettes/*.md` (en-tête : `title`, `resume`, `td`, `notions` : chaque recette liste les notions qu'elle mobilise ; les liens notion → recettes en sont déduits) |
| Indices et liens par étape | `site/content/aides.json` (clé = TD puis numéro d'étape ; `avant` = « Avant la séance ») |
| Préparer son ordinateur | `site/content/preparation.md` |
| Marqueurs TODO, carte du code | générés depuis les dossiers `tdN-…` et le tableau « Fourni / À vous » de chaque sujet |
| Archives ZIP | une par TD, fabriquées par le build à partir des fichiers suivis par Git (`site/_build/zip/`) ; celle du TD6 contient aussi `jeu-bestiaire` |
| Style, comportement | `site/assets/site.css`, `site/assets/site.js` |

Prévisualiser : `python site/build.py && python -m http.server -d site/_build 8000`.

Les indices orientent sans donner la solution ; les exemples des recettes sont hors clinique pour ce que les étudiants doivent écrire.

Liens : notion ⇄ recette (via `notions:` des recettes), recette/notion ⇄ pattern (via `notions:` et `recettes:` des patterns), TD ⇄ pattern (via `td:`). Le build signale toute notion sans recette.
Format d'auto-test dans un Markdown : deux lignes `Q: …` puis `R: …`.

## Cours (diapositives)
`cours/` à la racine du dépôt contient les diapositives : `python3 site/import_cours.py <chemin du dossier supports/cm enseignant>` les copie **sans les notes de l'enseignant** (balises `<aside>`), puis `python3 site/pdf_cours.py` régénère `CM1.pdf` à `CM3.pdf` (Playwright + Chrome). Le build les convertit en pages `cours/cm1.html`… (formes et connecteurs de l'éditeur de slides convertis en HTML/SVG, CSS limité à `.deck`) et relie les notions aux diapositives par le titre (champ `cm:` des notions).

## Conception de l'interface

- **Navigation** : quatre entrées, par intention (Séances, Comprendre, Faire, Aide). Elles sont définies par `GROUPES` dans `build.py`.
- **Couleurs** : vert = la séance et ce qui est acquis ; indigo = comprendre ; brique = faire, « à vous ». Le reste est neutre.
- **Polices** : Atkinson Hyperlegible Next et Mono (lecture et code), Bricolage Grotesque (titres), hébergées ici, licence OFL (`site/assets/fonts/LICENCES.txt`).
- **Page de TD** : le build découpe le sujet en parties. Dans une étape, l'aide (`aides.json`) vient après l'énoncé et avant le point de contrôle. Les durées viennent du tableau « Parcours guidé ». Les pictogrammes des sujets deviennent « À vous » et « Fourni ».
- **Accueil** : ce que chaque TD ajoute à l'application est dans `CROISSANCE` et `schema_croissance()`.
- **Dépannage** : pannes communes dans `site/content/depannage-commun.md`, les autres viennent des sujets.
- **Hors ligne** : `sw.js` garde une copie des pages. Le réseau passe toujours en premier.
- **Progression, dernière étape, préférences** : dans le navigateur de l'étudiant seulement (`localStorage`).
