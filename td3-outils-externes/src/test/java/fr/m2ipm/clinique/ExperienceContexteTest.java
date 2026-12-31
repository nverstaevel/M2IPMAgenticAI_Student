package fr.m2ipm.clinique;

import static org.assertj.core.api.Assertions.assertThat;

import fr.m2ipm.clinique.experience.ExperienceContexte;
import fr.m2ipm.clinique.experience.Mesure;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;

/** L'expérience est testée avec un « modèle » qui recopie son prompt : il ne répond juste que si le contexte contient la réponse. */
class ExperienceContexteTest {

    private final ExperienceContexte experience = new ExperienceContexte(prompt -> prompt);

    @Test
    void dixQuestionsDeReference() {
        assertThat(experience.questions()).hasSize(10);
    }

    @Test
    void rechercheRenvoieAuPlusTroisPassagesCourts() {
        List<String> passages = experience.chercherDansBestiaire("phénix éclot température œuf");
        assertThat(passages).isNotEmpty().hasSizeLessThanOrEqualTo(3);
        assertThat(passages).allSatisfy(p -> assertThat(p.length()).isLessThanOrEqualTo(800));
        assertThat(passages.get(0)).contains("412");
    }

    @Test
    void lExtraitDeLaStrategieAContientToujoursLaReponseEtCoutePlusCher() throws Exception {
        Path csv = Path.of("target/mesures-test.csv");
        for (int taille : List.of(5000, 60000, 200000)) {
            List<Mesure> mesures = experience.lancer(taille, csv);
            assertThat(exactes(mesures, "A")).isEqualTo(10);
            assertThat(exactes(mesures, "B")).isGreaterThanOrEqualTo(8);
            assertThat(jetons(mesures, "B")).isLessThan(jetons(mesures, "A"));
            assertThat(jetons(mesures, "A") / 10).isLessThanOrEqualTo(taille / 4 + 100);
        }
        assertThat(Files.readAllLines(csv)).hasSize(21).first().asString().startsWith("question;strategie");
        assertThat(experience.lancer(5000, csv)).filteredOn(m -> m.strategie().equals("A"))
                .extracting(Mesure::position).contains("debut", "milieu", "fin");
    }

    /** Un serveur dont la fenêtre est trop petite coupe le prompt sans prévenir : A perd des réponses, B n'en perd pas. */
    @Test
    void uneFenetreTropPetiteFaitEchouerLaStrategieA() {
        int fenetre = 16000;
        var coupe = new ExperienceContexte(p -> p.length() > fenetre ? p.substring(p.length() - fenetre) : p);
        List<Mesure> mesures = coupe.lancer(60000, Path.of("target/mesures-coupe.csv"));
        assertThat(exactes(mesures, "A")).isLessThan(exactes(mesures, "B"));
    }

    private static int exactes(List<Mesure> l, String strategie) {
        return l.stream().filter(m -> m.strategie().equals(strategie)).mapToInt(Mesure::exactitude).sum();
    }

    private static int jetons(List<Mesure> l, String strategie) {
        return l.stream().filter(m -> m.strategie().equals(strategie)).mapToInt(Mesure::jetonsEntree).sum();
    }

    @Test
    void variationsDePositionEtDeBruit() {
        var q = experience.questions().get(0);
        for (String position : List.of("debut", "milieu", "fin")) {
            for (String bruit : List.of("aucun", "moitie", "double")) {
                assertThat(experience.avecVariation(q, position, bruit).exactitude()).isEqualTo(1);
            }
        }
        assertThat(experience.avecVariation(q, "milieu", "double").jetonsEntree())
                .isGreaterThan(experience.avecVariation(q, "milieu", "aucun").jetonsEntree());
    }

    /** Un appel refusé (contexte trop long, quota) est une mesure à 0, avec son message : l'expérience continue. */
    @Test
    void unAppelQuiEchoueNInterromptPasLExperience() throws Exception {
        Path csv = Path.of("target/mesures-erreur.csv");
        var refuse = new ExperienceContexte(p -> {
            if (p.length() > 10000) { throw new IllegalStateException("context length; exceeded"); }
            return p;
        });
        List<Mesure> mesures = refuse.lancer(20000, csv);
        assertThat(mesures).hasSize(20);
        assertThat(exactes(mesures, "A")).isZero();
        assertThat(exactes(mesures, "B")).isGreaterThanOrEqualTo(8);
        assertThat(Files.readAllLines(csv).get(1)).endsWith("0;ERREUR IllegalStateException : context length exceeded");
    }
}
