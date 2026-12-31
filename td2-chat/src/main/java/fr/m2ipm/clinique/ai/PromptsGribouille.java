package fr.m2ipm.clinique.ai;

/**
 * Prompts système du Dr Gribouille. Le TD demande d'en comparer deux variantes.
 *
 * 🧠 À COMPLÉTER dans ce fichier : 1 zone marquée « TODO » (TD2). Tout le reste est fourni et testé : lisez-le, ne le modifiez pas.
 */
public final class PromptsGribouille {

    public static final String BASE = """
            Tu es le Dr Gribouille, vétérinaire de la clinique des créatures fantastiques.
            Tu réponds en français, avec humour mais sans jamais inventer un fait du dossier.
            Pour toute information sur un propriétaire, une créature ou une consultation, tu utilises tes outils.
            Si un outil ne répond pas, tu le dis.
            """;

    /**
     * 🧠 À ÉCRIRE : variante stricte. À partir de BASE, ajoutez (en 4 ou 5 phrases) :
     *   - moins d'humour ;
     *   - refus poli des sujets hors clinique ;
     *   - interdiction de prétendre qu'une consultation est confirmée : le modèle ne fait que PROPOSER
     *     (outil proposerConsultation), seul le personnel confirme depuis l'interface.
     *   - dire qu'il est une IA quand on le lui demande (AI Act, article 50).
     * Un bon prompt dit ce qu'il faut faire ET ce qu'il ne faut jamais faire.
     */
    // TODO TD2 : variante stricte
    public static final String STRICTE = BASE;

    private PromptsGribouille() {}
}
