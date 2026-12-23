package fr.m2ipm.clinique.jeu;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfSystemProperty;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

/**
 * Vraie liaison MCP : à lancer avec le serveur du jeu démarré, {@code mvn verify -Djeu.reel=true} (la CI le fait).
 * Le profil « jeu » connecte le client du starter MCP ; on découvre les outils puis on appelle {@code etat_clinique}.
 */
@SpringBootTest(properties = "agent.traces.dir=target/traces-test")
@ActiveProfiles({"simule", "jeu"})
@EnabledIfSystemProperty(named = "jeu.reel", matches = "true")
class LiaisonMcpTest {

    @Autowired JeuMcp jeu;
    @Autowired fr.m2ipm.clinique.scenario.ScenarioLoader chargeur;
    @Autowired fr.m2ipm.clinique.scenario.Orchestrateur orchestrateur;
    @Autowired @org.springframework.beans.factory.annotation.Qualifier("filtre-regles") fr.m2ipm.clinique.scenario.Agent filtre;

    /** Les graphes du jeu sont valides quand ses outils sont connectés (agents, outils, flèches). */
    @Test
    void lesScenariosDuJeuSontValides() {
        chargeur.charger().stream().filter(d -> d.id().startsWith("jeu-"))
                .forEach(d -> assertThat(orchestrateur.valider(d)).as(d.id()).isEmpty());
    }

    /** Le filtre lit les patients, les fiches et la pharmacie du vrai jeu : une ligne inventée ne passe pas. */
    @Test
    void leFiltreRetireUnPatientInconnuDuVraiJeu() {
        var entree = new fr.m2ipm.clinique.scenario.Entree("test", "filtre", "filtre", "", java.util.Map.of(), java.util.List.of(), 1,
                fr.m2ipm.clinique.scenario.Resultat.texte("P99 : eau-de-glacier"), java.util.List.of(jeu.outils()), null);
        assertThat(filtre.executer(entree).texte()).contains("aucune ligne sûre", "P99 : patient inconnu");
    }

    @Test
    void lesOutilsDuJeuSontDecouvertsEtAppelables() {
        var noms = java.util.Arrays.stream(jeu.outils()).map(o -> o.getToolDefinition().name()).toList();
        assertThat(noms).contains("etat_clinique", "lister_patients", "fiche_espece", "carnet_soins", "consulter_pharmacie",
                "examiner_patient", "soigner", "commander", "fin_de_journee");
        JeuMcp.Etat etat = jeu.etat();
        assertThat(etat.jour()).isEqualTo(1);
        assertThat(etat.pointsAction()).isEqualTo(8);
        assertThat(etat.terminee()).isFalse();
        // Une action : examiner un patient coûte un point d'action et 5 de trésorerie.
        String patients = jeu.appeler("lister_patients", "{}");
        assertThat(patients).contains("P01");
        jeu.appeler("examiner_patient", "{\"idPatient\":\"P01\"}");
        assertThat(jeu.etat().pointsAction()).isEqualTo(7);
        assertThat(jeu.appeler("fin_de_journee", "{}")).contains("Jour 2");
    }
}
