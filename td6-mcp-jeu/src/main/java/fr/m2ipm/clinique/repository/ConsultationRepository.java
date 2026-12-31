package fr.m2ipm.clinique.repository;

import fr.m2ipm.clinique.domain.Consultation;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ConsultationRepository extends JpaRepository<Consultation, Long> {

    List<Consultation> findByCreatureIdOrderByDateHeureDesc(Long creatureId);

    /** Consultations du soigneur qui commencent strictement entre les deux bornes (bornes exclues). */
    @Query("select c from Consultation c where c.soigneur.id = :soigneurId "
            + "and c.dateHeure > :apres and c.dateHeure < :avant order by c.dateHeure")
    List<Consultation> quiCommencentEntre(@Param("soigneurId") Long soigneurId,
                                          @Param("apres") LocalDateTime apres, @Param("avant") LocalDateTime avant);
}
