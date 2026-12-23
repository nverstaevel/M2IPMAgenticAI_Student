package fr.m2ipm.clinique.ai;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDate;
import org.junit.jupiter.api.Test;

class DateDuJourTest {

    @Test
    void laPhraseDonneLeJourDeLaSemaineEtLaDateIso() {
        assertThat(DateDuJour.phrase(LocalDate.of(2027, 3, 11))).contains("jeudi 11 mars 2027").contains("2027-03-11");
    }
}
