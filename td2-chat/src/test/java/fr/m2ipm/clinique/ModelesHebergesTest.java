package fr.m2ipm.clinique;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

/** Chaque profil de fournisseur démarre et câble le bon modèle. Aucun appel réseau, aucune clé nécessaire. */
class ModelesHebergesTest {

    abstract static class Cablage {
        @Autowired ChatModel modele;
        @Value("${spring.ai.openai.base-url}") String url;

        abstract String hote();

        @Test
        void leProfilCableLeModeleCompatibleOpenAi() {
            assertThat(modele.getClass().getSimpleName()).isEqualTo("ModeleSansRaisonnement");
            assertThat(url).startsWith("https://").contains(hote());
        }
    }

    @Nested @SpringBootTest @ActiveProfiles("nvidia")
    class Nvidia extends Cablage { String hote() { return "integrate.api.nvidia.com"; } }

    @Nested @SpringBootTest @ActiveProfiles("openrouter")
    class OpenRouter extends Cablage { String hote() { return "openrouter.ai"; } }

    @Nested @SpringBootTest @ActiveProfiles("cloudflare")
    class Cloudflare extends Cablage { String hote() { return "api.cloudflare.com"; } }

    @Nested @SpringBootTest @ActiveProfiles("ragarenn")
    class Ragarenn extends Cablage { String hote() { return "ragarenn.univ-rennes.fr"; } }
}
