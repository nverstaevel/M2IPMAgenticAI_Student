package fr.m2ipm.clinique.ai;

import fr.m2ipm.clinique.dto.*;
import fr.m2ipm.clinique.service.CliniqueService;
import java.time.LocalDateTime;
import java.time.format.DateTimeParseException;
import java.util.List;
import org.springframework.ai.chat.model.ToolContext;
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.ai.tool.annotation.ToolParam;
import org.springframework.stereotype.Component;

/**
 * Outils exposés au modèle : six lectures et une proposition d'écriture.
 * Trois outils sont écrits en entier (rechercherProprietaires, trouverProprietaire, rechercherCreatures) : ils sont votre modèle ;
 * la proposition d'écriture aussi (proposerConsultation, avec PropositionService) : lisez-la attentivement.
 * Vous écrivez les trois autres lectures. La description (@Tool) est ce que le modèle lit pour choisir : relisez-les.
 * Il n'existe volontairement aucun outil qui confirme ou crée une consultation.
 *
 * 🧠 À COMPLÉTER dans ce fichier : 3 zones marquées « TODO » (TD2). Tout le reste est fourni et testé : lisez-le, ne le modifiez pas.
 */
@Component
public class OutilsClinique {

    private final CliniqueService service;
    private final PropositionService propositions;

    public OutilsClinique(CliniqueService service, PropositionService propositions) {
        this.service = service;
        this.propositions = propositions;
    }

    @Tool(description = "Cherche les propriétaires dont le nom de famille contient le texte donné "
            + "(texte vide = tous les propriétaires). Renvoie id, nom, prénom et ville.")
    public List<ProprietaireVue> rechercherProprietaires(
            @ToolParam(description = "Partie du nom de famille, sans tenir compte des majuscules") String nom) {
        return service.rechercherProprietaires(nom).stream().map(OutilsClinique::vue).toList();
    }

    @Tool(description = "Donne la fiche d'un propriétaire (id, nom, prénom, ville) à partir de son identifiant.")
    public ProprietaireVue trouverProprietaire(@ToolParam(description = "Identifiant du propriétaire") Long id) {
        return vue(service.trouverProprietaire(id));
    }

    @Tool(description = "Cherche une créature par son nom (ou une partie de son nom). Renvoie id, nom, date de naissance, espèce "
            + "et l'identifiant de son propriétaire. À utiliser d'abord quand la question cite une créature.")
    public List<CreatureDto> rechercherCreatures(
            @ToolParam(description = "Nom de la créature ou partie du nom, par exemple Grognon") String nom) {
        return service.rechercherCreatures(nom);
    }

    @Tool(description = "Liste les créatures d'un propriétaire : id, nom, date de naissance, espèce.")
    public List<CreatureDto> creaturesDuProprietaire(
            @ToolParam(description = "Identifiant du propriétaire") Long proprietaireId) {
        // 🧠 TODO TD2 : à écrire — service.creaturesDuProprietaire(proprietaireId) renvoie déjà la bonne liste de CreatureDto : renvoyez-la.
        throw new UnsupportedOperationException("À écrire : creaturesDuProprietaire");
    }

    @Tool(description = "Historique des consultations d'une créature, la plus récente d'abord : date, soigneur, "
            + "motif, diagnostic et traitement (vides si la consultation n'a pas encore eu lieu).")
    public List<ConsultationDto> consultationsDeLaCreature(
            @ToolParam(description = "Identifiant de la créature") Long creatureId) {
        // 🧠 TODO TD2 : à écrire — service.consultationsDeLaCreature(creatureId) : historique, plus récent d'abord. Renvoyez-le tel quel.
        throw new UnsupportedOperationException("À écrire : consultationsDeLaCreature");
    }

    @Tool(description = "Liste les soigneurs compétents pour une espèce (ex. Dragon, Phénix, Yéti).")
    public List<SoigneurDto> soigneursPourEspece(
            @ToolParam(description = "Nom de l'espèce") String espece) {
        // 🧠 TODO TD2 : à écrire — service.soigneursPourEspece(espece).
        throw new UnsupportedOperationException("À écrire : soigneursPourEspece");
    }

    @Tool(description = "PROPOSE une consultation sans la créer : un membre du personnel devra la confirmer. "
            + "Vérifie que la créature et le soigneur existent et que le créneau est libre (30 minutes). "
            + "Renvoie un résumé de la proposition ou un message d'erreur à transmettre à l'utilisateur.")
    public String proposerConsultation(
            @ToolParam(description = "Identifiant de la créature") Long creatureId,
            @ToolParam(description = "Identifiant du soigneur") Long soigneurId,
            @ToolParam(description = "Date et heure au format ISO 8601, par exemple 2027-03-12T14:30:00") String dateHeure,
            @ToolParam(description = "Motif de la consultation") String motif,
            ToolContext contexte) {
        LocalDateTime dh;
        try {
            dh = LocalDateTime.parse(dateHeure);
        } catch (DateTimeParseException e) {
            return "Date illisible : « " + dateHeure + " ». Utilisez le format 2027-03-12T14:30:00.";
        }
        String conversationId = String.valueOf(contexte.getContext().getOrDefault("conversationId", "inconnue"));
        PropositionConsultation p = propositions.proposer(conversationId, creatureId, soigneurId, dh, motif);
        return "Proposition " + p.id() + " enregistrée (pas encore confirmée) : " + p.creatureNom() + " avec "
                + p.soigneurNom() + " le " + p.dateHeure() + " pour « " + p.motif()
                + " ». Un membre du personnel doit la confirmer avant " + p.expiration() + ".";
    }

    private static ProprietaireVue vue(ProprietaireDto p) {
        return new ProprietaireVue(p.id(), p.nom(), p.prenom(), p.ville());
    }
}
