package fr.m2ipm.clinique.experience;

/**
 * Une ligne de mesures.csv. Les jetons sont estimés (1 jeton ≈ 4 caractères) : indépendant du modèle utilisé.
 * {@code reponse} garde le début de la réponse (ou de l'erreur) : relisez-la avant de croire {@code exactitude}, qui n'est qu'une
 * recherche de texte (« 3 semaines » compte 0 si la réponse attendue est « trois semaines »).
 */
public record Mesure(String question, String strategie, String position, String bruit,
                     int jetonsEntree, int jetonsSortie, long latenceMs, double coutEstime, int exactitude, String reponse) {

    static final int REPONSE_MAX = 160;

    public static String entete() {
        return "question;strategie;position;bruit;jetons_entree;jetons_sortie;latence_ms;cout_estime;exactitude;reponse";
    }

    public String ligne() {
        return String.join(";", question, strategie, position, bruit, String.valueOf(jetonsEntree),
                String.valueOf(jetonsSortie), String.valueOf(latenceMs), String.format(java.util.Locale.ROOT, "%.6f", coutEstime),
                String.valueOf(exactitude), propre(reponse));
    }

    /** Une seule ligne, sans point-virgule ni guillemet : le fichier reste lisible par un tableur. */
    private static String propre(String s) {
        String t = s == null ? "" : s.replaceAll("[;\"\\s]+", " ").strip();
        return t.length() > REPONSE_MAX ? t.substring(0, REPONSE_MAX) + "…" : t;
    }
}
