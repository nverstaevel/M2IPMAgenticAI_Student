package fr.m2ipm.clinique.experience;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.text.Normalizer;
import java.util.*;
import java.util.function.Function;
import org.springframework.core.io.ClassPathResource;

/**
 * Expérience « contexte » : comment donner au modèle la bonne information dans un grand corpus ?
 * <ul>
 *   <li>Stratégie A : un gros extrait du corpus ({@code tailleMax} caractères, passage utile compris) dans le prompt ;</li>
 *   <li>Stratégie B : un outil de recherche renvoie au plus 3 passages de 800 caractères ;</li>
 *   <li>variations : position du passage utile (début, milieu, fin) et bruit (aucun, moitié, double).</li>
 * </ul>
 * Le modèle est un simple {@code Function<String,String>} (prompt → réponse) : un vrai ChatClient en production,
 * un faux dans les tests. Les coûts sont fictifs (voir {@link #TARIF_ENTREE}).
 */
public class ExperienceContexte {

    public static final double TARIF_ENTREE = 0.000002;   // € par jeton d'entrée (fictif)
    public static final double TARIF_SORTIE = 0.000006;   // € par jeton de sortie (fictif)
    static final int PASSAGES_MAX = 3;
    static final int PASSAGE_LONGUEUR = 800;

    public record Question(String id, String texte, String attendu) {}

    private final List<String> paragraphes;
    private final List<Question> questions;
    private final Function<String, String> modele;

    public ExperienceContexte(Function<String, String> modele) {
        this(lireRessource("experience/grand-bestiaire.txt"), lireRessource("experience/questions-reference.csv"), modele);
    }

    public ExperienceContexte(String corpus, String questionsCsv, Function<String, String> modele) {
        this.paragraphes = Arrays.stream(corpus.split("\n\\s*\n")).map(String::strip).filter(s -> !s.isEmpty()).toList();
        this.questions = Arrays.stream(questionsCsv.split("\n")).skip(1).filter(l -> !l.isBlank())
                .map(l -> l.split(";", 3)).map(c -> new Question(c[0], c[1], c[2].strip())).toList();
        this.modele = modele;
    }

    public List<Question> questions() {
        return questions;
    }

    /**
     * Stratégie A : un gros extrait du corpus, d'environ {@code taille} caractères, est collé dans le prompt. L'extrait contient
     * TOUJOURS le passage utile, à une position qui change d'une question à l'autre (Q1 au début, Q10 à la fin) : on mesure donc
     * l'effet de la taille du contexte, pas celui d'une réponse coupée. À partir de la taille du corpus, tout y est.
     */
    public Mesure strategieA(Question q, int taille) {
        String utile = passageUtile(q);
        List<String> contexte = new ArrayList<>();
        int longueur = utile.length();
        for (String p : paragraphes) {
            if (p.equals(utile)) continue;
            if (longueur + p.length() + 2 > taille) break;
            contexte.add(p);
            longueur += p.length() + 2;
        }
        double fraction = questions.size() < 2 ? 0 : (double) questions.indexOf(q) / (questions.size() - 1);
        contexte.add((int) Math.round(fraction * contexte.size()), utile);
        String position = fraction < 1 / 3.0 ? "debut" : fraction <= 2 / 3.0 ? "milieu" : "fin";
        return mesurer(q, "A", position, "-", prompt(String.join("\n\n", contexte), q));
    }

    private String passageUtile(Question q) {
        return paragraphes.stream().filter(p -> contient(p, q.attendu())).findFirst().orElseThrow();
    }

    /** Stratégie B : seuls les passages retrouvés par {@link #chercherDansBestiaire} sont fournis. */
    public Mesure strategieB(Question q) {
        return mesurer(q, "B", "-", "-", prompt(String.join("\n\n", chercherDansBestiaire(q.texte())), q));
    }

    /**
     * Variation : le passage utile est placé au début, au milieu ou à la fin d'un contexte de remplissage
     * dont la taille dépend du bruit (« aucun » = 10 paragraphes, « moitie » = 15, « double » = 30 autour du passage).
     */
    public Mesure avecVariation(Question q, String position, String bruit) {
        String utile = passageUtile(q);
        List<String> remplissage = paragraphes.stream().filter(p -> !p.equals(utile)).toList();
        int n = switch (bruit) { case "aucun" -> 10; case "moitie" -> 15; case "double" -> 30; default -> throw new IllegalArgumentException(bruit); };
        List<String> contexte = new ArrayList<>(remplissage.subList(0, Math.min(n, remplissage.size())));
        int index = switch (position) { case "debut" -> 0; case "milieu" -> contexte.size() / 2; case "fin" -> contexte.size(); default -> throw new IllegalArgumentException(position); };
        contexte.add(index, utile);
        return mesurer(q, "A", position, bruit, prompt(String.join("\n\n", contexte), q));
    }

    /** Recherche par mots-clés : au plus 3 paragraphes, 800 caractères chacun, triés par nombre de mots communs. */
    public List<String> chercherDansBestiaire(String motsCles) {
        Set<String> mots = mots(motsCles);
        return paragraphes.stream()
                .map(p -> Map.entry(p, mots(p).stream().filter(mots::contains).count()))
                .filter(e -> e.getValue() > 0)
                .sorted(Map.Entry.<String, Long>comparingByValue().reversed())
                .limit(PASSAGES_MAX)
                .map(e -> e.getKey().length() > PASSAGE_LONGUEUR ? e.getKey().substring(0, PASSAGE_LONGUEUR) : e.getKey())
                .toList();
    }

    /** Exécute les 10 questions avec A (extrait de {@code tailleMaxA} caractères) et B, et écrit le CSV. */
    public List<Mesure> lancer(int tailleMaxA, Path sortie) {
        return lancer(tailleMaxA, sortie, 0);
    }

    /**
     * @param pauseMs pause avant chaque appel au modèle, pour respecter le quota par minute d'une offre gratuite (0 = aucune).
     * Le fichier est réécrit après chaque question : une panne en cours de route ne fait pas perdre les mesures déjà faites.
     */
    public List<Mesure> lancer(int tailleMaxA, Path sortie, long pauseMs) {
        List<Mesure> mesures = new ArrayList<>();
        for (Question q : questions) {
            attendre(pauseMs);
            mesures.add(strategieA(q, tailleMaxA));
            attendre(pauseMs);
            mesures.add(strategieB(q));
            ecrire(mesures, sortie);
        }
        return mesures;
    }

    private static void attendre(long ms) {
        if (ms <= 0) { return; }
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    public static void ecrire(List<Mesure> mesures, Path sortie) {
        List<String> lignes = new ArrayList<>();
        lignes.add(Mesure.entete());
        mesures.forEach(m -> lignes.add(m.ligne()));
        try {
            if (sortie.getParent() != null) Files.createDirectories(sortie.getParent());
            Files.write(sortie, lignes, StandardCharsets.UTF_8);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    /** Fonction de mesure commune : chronomètre, jetons estimés, coût fictif, exactitude 0/1. */
    Mesure mesurer(Question q, String strategie, String position, String bruit, String prompt) {
        long debut = System.nanoTime();
        String reponse;
        boolean echec = false;
        try {
            reponse = modele.apply(prompt);
        } catch (RuntimeException e) {
            // Contexte trop long, quota dépassé… : c'est un résultat, pas une raison de perdre toute l'expérience.
            reponse = "ERREUR " + e.getClass().getSimpleName() + " : " + e.getMessage();
            echec = true;
        }
        long ms = (System.nanoTime() - debut) / 1_000_000;
        int in = jetons(prompt);
        int out = echec ? 0 : jetons(reponse);
        double cout = in * TARIF_ENTREE + out * TARIF_SORTIE;
        return new Mesure(q.id(), strategie, position, bruit, in, out, ms, cout, !echec && contient(reponse, q.attendu()) ? 1 : 0, reponse);
    }

    private static String prompt(String contexte, Question q) {
        return "Réponds uniquement d'après le contexte.\n\nContexte :\n" + contexte + "\n\nQuestion : " + q.texte();
    }

    static int jetons(String s) {
        return (s == null ? 0 : s.length() + 3) / 4;
    }

    static boolean contient(String texte, String attendu) {
        return normaliser(texte).contains(normaliser(attendu));
    }

    private static Set<String> mots(String s) {
        Set<String> r = new HashSet<>();
        for (String m : normaliser(s).split("[^a-z0-9]+")) {
            if (m.length() > 3) r.add(m);
        }
        return r;
    }

    private static String normaliser(String s) {
        return Normalizer.normalize(s == null ? "" : s, Normalizer.Form.NFD).replaceAll("\\p{M}+", "").toLowerCase(Locale.ROOT);
    }

    private static String lireRessource(String chemin) {
        try {
            return new String(new ClassPathResource(chemin).getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
