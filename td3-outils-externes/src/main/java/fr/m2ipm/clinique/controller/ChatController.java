package fr.m2ipm.clinique.controller;

import fr.m2ipm.clinique.ai.PropositionConsultation;
import fr.m2ipm.clinique.ai.PropositionService;
import fr.m2ipm.clinique.ai.TriageResultat;
import fr.m2ipm.clinique.dto.ConsultationDto;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import java.util.List;
import java.util.Map;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.ai.chat.model.ChatResponse;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;

@RestController
@RequestMapping("/api")
public class ChatController {

    private static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger(ChatController.class);

    public record ChatRequest(@NotBlank(message = "conversationId est obligatoire") String conversationId,
                              @NotBlank(message = "message est obligatoire") String message) {}

    public record ChatReponse(String reponse, List<PropositionConsultation> propositions) {}

    public record TriageRequest(@NotBlank(message = "texte est obligatoire") String texte) {}

    private final ChatClient chat;
    private final ChatClient triage;
    private final PropositionService propositions;
    private final ChatMemory memoire;
    private final fr.m2ipm.clinique.externe.PropositionAgendaService agenda;

    public ChatController(ChatClient chat, @org.springframework.beans.factory.annotation.Qualifier("triageClient") ChatClient triage,
                          PropositionService propositions, ChatMemory memoire,
                          fr.m2ipm.clinique.externe.PropositionAgendaService agenda) {
        this.chat = chat;
        this.triage = triage;
        this.propositions = propositions;
        this.memoire = memoire;
        this.agenda = agenda;
    }

    @PostMapping("/chat")
    public ChatReponse chat(@Valid @RequestBody ChatRequest requete) {
        LOG.info("Question [conversation {}] : {}", requete.conversationId(), requete.message());
        long debut = System.nanoTime();
        ChatResponse reponse;
        try {
            reponse = chat.prompt()
                    .user(requete.message())
                    .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, requete.conversationId()))
                    .toolContext(Map.of("conversationId", requete.conversationId()))
                    .call()
                    .chatResponse();
        } catch (RuntimeException e) {
            // Fournisseur de modèle injoignable, clé refusée, modèle inconnu, surcharge (503)… : on le dit au client.
            LOG.warn("Échec de l'appel au modèle après {} ms", (System.nanoTime() - debut) / 1_000_000, e);
            Throwable racine = e;
            while (racine.getCause() != null) {
                racine = racine.getCause();
            }
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.BAD_GATEWAY,
                    "Le modèle n'a pas répondu : " + e.getClass().getSimpleName() + " — " + racine.getMessage());
        }
        String texte = reponse == null || reponse.getResult() == null ? "" : reponse.getResult().getOutput().getText();
        journaliser(reponse, (System.nanoTime() - debut) / 1_000_000);
        return new ChatReponse(texte, propositions.enAttente(requete.conversationId()));
    }

    /** Ce que la question a coûté : Spring AI additionne les tokens de tous les appels au modèle (un par tour d'outils, plus la réponse). */
    private static void journaliser(ChatResponse reponse, long ms) {
        var usage = reponse == null ? null : reponse.getMetadata().getUsage();
        if (usage == null || usage.getTotalTokens() == null || usage.getTotalTokens() == 0) {
            LOG.info("Réponse du modèle en {} ms (tokens non annoncés par le fournisseur)", ms);
        } else {
            LOG.info("Réponse du modèle en {} ms : {} tokens lus, {} tokens écrits", ms, usage.getPromptTokens(), usage.getCompletionTokens());
        }
    }

    /** Réinitialise le contexte : efface la mémoire du modèle et les propositions en attente de cette conversation. */
    @DeleteMapping("/chat/{conversationId}")
    public org.springframework.http.ResponseEntity<Void> reinitialiser(@PathVariable String conversationId) {
        memoire.clear(conversationId);
        propositions.oublier(conversationId);
        agenda.oublier(conversationId);
        return org.springframework.http.ResponseEntity.noContent().build();
    }

    /** Un morceau de réponse. Envoyé en JSON : dans un événement SSE, l'espace qui commence un texte brut serait perdu. */
    public record Fragment(String texte) {}

    /** Même conversation en flux : Server-Sent Events, un fragment de texte par événement. */
    @GetMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<Fragment> flux(@RequestParam String conversationId, @RequestParam String message) {
        return chat.prompt()
                .user(message)
                .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, conversationId))
                .toolContext(Map.of("conversationId", conversationId))
                .stream()
                .content()
                .map(Fragment::new);
    }

    /** Texte libre en entrée, record Java en sortie : le modèle remplit la structure. */
    @PostMapping("/triage")
    public TriageResultat triage(@Valid @RequestBody TriageRequest requete) {
        return triage.prompt()
                .user(requete.texte())
                .call()
                .entity(TriageResultat.class);
    }

    @GetMapping("/propositions")
    public List<PropositionConsultation> propositions(@RequestParam String conversationId) {
        return propositions.enAttente(conversationId);
    }

    /** Réservé au rôle PERSONNEL (toute écriture POST sous /api l'exige). C'est ici, et nulle part côté modèle, qu'on écrit. */
    @PostMapping("/propositions/{id}/confirmer")
    public ConsultationDto confirmer(@PathVariable String id) {
        return propositions.confirmer(id);
    }

    public record EvenementCree(String evenementId) {}

    @GetMapping("/propositions-agenda")
    public List<fr.m2ipm.clinique.externe.PropositionAgenda> propositionsAgenda(@RequestParam String conversationId) {
        return agenda.enAttente(conversationId);
    }

    /** Crée l'événement dans l'agenda : réservé au rôle PERSONNEL, comme toute écriture sous /api. */
    @PostMapping("/propositions-agenda/{id}/confirmer")
    public EvenementCree confirmerAgenda(@PathVariable String id) {
        return new EvenementCree(agenda.confirmer(id));
    }
}
