package fr.m2ipm.clinique;

import static org.assertj.core.api.Assertions.assertThat;

import fr.m2ipm.clinique.service.CliniqueService;
import fr.m2ipm.clinique.service.ConflitDeCreneauException;
import java.time.LocalDateTime;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

/**
 * Deux personnes réservent le même créneau, au même instant. Une seule doit l'obtenir.
 * Fourni : lisez-le à l'étape 5 du sujet, qui vous demande d'enlever le verrou pour voir ce test échouer.
 * Pas de @Transactional ici : chaque demande doit avoir sa propre transaction, comme deux vraies requêtes HTTP.
 */
@SpringBootTest
class ConcurrenceTest {

    private static final int CRENEAUX = 20;

    @Autowired CliniqueService service;

    @Test
    void deuxDemandesSimultaneesUneSeuleReussit() throws Exception {
        Long proprietaire = service.rechercherProprietaires("Pailledor").get(0).id();
        Long licorne = service.creaturesDuProprietaire(proprietaire).get(0).id();
        Long soigneur = service.soigneursPourEspece("Licorne").get(0).id();

        try (var executeur = Executors.newFixedThreadPool(2)) {
            for (int i = 0; i < CRENEAUX; i++) {
                LocalDateTime creneau = LocalDateTime.of(2040, 1, 1, 8, 0).plusDays(i);
                CyclicBarrier depart = new CyclicBarrier(2);   // les deux demandes partent ensemble
                Callable<Boolean> demande = () -> {
                    depart.await();
                    try {
                        service.planifierConsultation(licorne, soigneur, creneau, "Course au créneau");
                        return true;
                    } catch (ConflitDeCreneauException e) {
                        return false;
                    }
                };
                int reussites = 0;
                for (var resultat : executeur.invokeAll(List.of(demande, demande))) {
                    if (resultat.get()) reussites++;
                }
                assertThat(reussites).as("réservations obtenues pour le créneau du %s", creneau).isEqualTo(1);
            }
        }
    }
}
