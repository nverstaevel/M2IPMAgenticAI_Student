package fr.m2ipm.clinique.service;

import fr.m2ipm.clinique.domain.*;
import fr.m2ipm.clinique.dto.*;
import fr.m2ipm.clinique.repository.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Locale;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Couche service de la clinique. Les signatures publiques sont imposées par le sujet :
 * les TD suivants les exposeront au modèle de langage sous forme d'outils.
 *
 * 🧠 À COMPLÉTER dans ce fichier : 2 zones marquées « TODO » (TD1). Tout le reste est fourni et testé : lisez-le, ne le modifiez pas.
 */
@Service
@Transactional(readOnly = true)
public class CliniqueService {

    private static final BigDecimal TARIF_PAR_DEFAUT = new BigDecimal("40.00");
    private static final DateTimeFormatter FORMAT_JOUR = DateTimeFormatter.ofPattern("dd/MM", Locale.FRANCE);
    private static final DateTimeFormatter FORMAT_HEURE = DateTimeFormatter.ofPattern("HH'h'mm", Locale.FRANCE);

    private final ProprietaireRepository proprietaires;
    private final CreatureRepository creatures;
    private final SoigneurRepository soigneurs;
    private final ConsultationRepository consultations;

    public CliniqueService(ProprietaireRepository proprietaires, CreatureRepository creatures,
                           SoigneurRepository soigneurs, ConsultationRepository consultations) {
        this.proprietaires = proprietaires;
        this.creatures = creatures;
        this.soigneurs = soigneurs;
        this.consultations = consultations;
    }

    // ---------------------------------------------------------------- lectures

    /** Recherche partielle, insensible à la casse. Une chaîne vide renvoie tous les propriétaires. */
    public List<ProprietaireDto> rechercherProprietaires(String nom) {
        String motif = nom == null ? "" : nom.trim();
        return proprietaires.findByNomContainingIgnoreCaseOrderByNom(motif).stream()
                .map(CliniqueService::versDto).toList();
    }

    public ProprietaireDto trouverProprietaire(Long id) {
        return versDto(proprietaire(id));
    }

    public List<CreatureDto> creaturesDuProprietaire(Long proprietaireId) {
        proprietaire(proprietaireId); // 404 explicite si le propriétaire n'existe pas
        return creatures.findByProprietaireIdOrderByNom(proprietaireId).stream()
                .map(CliniqueService::versDto).toList();
    }

    /** Historique d'une créature, consultation la plus récente d'abord. */
    public List<ConsultationDto> consultationsDeLaCreature(Long creatureId) {
        creature(creatureId);
        return consultations.findByCreatureIdOrderByDateHeureDesc(creatureId).stream()
                .map(CliniqueService::versDto).toList();
    }

    public List<SoigneurDto> soigneursPourEspece(String espece) {
        String nom = espece == null ? "" : espece.trim();
        return soigneurs.findByEspece(nom).stream().map(CliniqueService::versDto).toList();
    }

    /** Méthode utilitaire pour les pages web (non imposée par le sujet). */
    public CreatureDto trouverCreature(Long id) {
        return versDto(creature(id));
    }

    // ---------------------------------------------------------------- écritures

    /**
     * Planifie une consultation de 30 minutes. À ÉCRIRE : ce sont les règles de gestion du TD (étapes 3 et 4 du sujet).
     *   1. retrouver la créature : creature(creatureId) lève déjà une exception claire si elle n'existe pas ;
     *   2. retrouver le soigneur AVEC son verrou : soigneurs.findByIdPourPlanification(soigneurId) renvoie un Optional ;
     *   3. refuser un chevauchement : consultations.quiCommencentEntre(soigneurId, apres, avant).
     *      À vous de trouver les deux bornes ; messageConflit(soigneur, consultation) rédige la phrase ;
     *   4. enregistrer (new Consultation(..., TARIF_PAR_DEFAUT)) et renvoyer versDto(...).
     * Il manque une règle à cette liste : l'étape 4 du sujet vous la fait découvrir.
     */
    @Transactional
    public ConsultationDto planifierConsultation(Long creatureId, Long soigneurId,
                                                 LocalDateTime dateHeure, String motif) {
        // TODO TD1 : à écrire
        throw new UnsupportedOperationException("À écrire : planifierConsultation");
    }

    /**
     * Clôt une consultation. À ÉCRIRE : retrouver la consultation (sinon RessourceIntrouvableException
     * « Aucune consultation d'identifiant … »), refuser un second diagnostic (OperationInvalideException
     * « La consultation … a déjà un diagnostic. »), puis c.cloturer(diagnostic, traitement).
     * Pas de save() : l'entité est gérée, la transaction enregistre la modification.
     */
    @Transactional
    public void enregistrerDiagnostic(Long consultationId, String diagnostic, String traitement) {
        // TODO TD1 : à écrire
        throw new UnsupportedOperationException("À écrire : enregistrerDiagnostic");
    }

    // ---------------------------------------------------------------- utilitaires

    /** Le message donne le créneau réellement occupé : c'est ce qu'il faut savoir pour en proposer un autre. */
    private static String messageConflit(Soigneur soigneur, Consultation occupee) {
        LocalDateTime debut = occupee.getDateHeure();
        return "Le soigneur " + soigneur.getId() + " (" + soigneur.getNom() + ") est déjà pris le "
                + FORMAT_JOUR.format(debut) + " de " + FORMAT_HEURE.format(debut) + " à "
                + FORMAT_HEURE.format(debut.plusMinutes(Consultation.DUREE_MINUTES))
                + " : une consultation dure " + Consultation.DUREE_MINUTES + " minutes.";
    }

    private Proprietaire proprietaire(Long id) {
        return proprietaires.findById(id).orElseThrow(
                () -> new RessourceIntrouvableException("Aucun propriétaire d'identifiant " + id));
    }

    private Creature creature(Long id) {
        return creatures.findById(id).orElseThrow(
                () -> new RessourceIntrouvableException("Aucune créature d'identifiant " + id));
    }

    private static ProprietaireDto versDto(Proprietaire p) {
        return new ProprietaireDto(p.getId(), p.getNom(), p.getPrenom(), p.getVille(), p.getTelephone());
    }

    private static CreatureDto versDto(Creature c) {
        return new CreatureDto(c.getId(), c.getNom(), c.getDateNaissance(),
                c.getEspece().getNom(), c.getProprietaire().getId());
    }

    private static SoigneurDto versDto(Soigneur s) {
        return new SoigneurDto(s.getId(), s.getNom(),
                s.getEspecesSoignees().stream().map(Espece::getNom).sorted().toList());
    }

    private static ConsultationDto versDto(Consultation c) {
        return new ConsultationDto(c.getId(), c.getDateHeure(), c.getCreature().getId(), c.getCreature().getNom(),
                c.getSoigneur().getId(), c.getSoigneur().getNom(), c.getMotif(),
                c.getDiagnostic(), c.getTraitement(), c.getTarif());
    }
}
