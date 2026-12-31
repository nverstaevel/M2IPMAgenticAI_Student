---
title: Donner une mémoire à un ChatClient
resume: Fenêtre glissante, conseiller de mémoire, identifiant de conversation, dépôt JDBC.
td: td2
famille: modele
ordre: 4
notions: memoire-conversation, chatclient-prompt, tokens-contexte
---
{{fig:memoire}}

## Ingrédients
- `MessageWindowChatMemory` (fenêtre de N messages) ;
- `MessageChatMemoryAdvisor` ;
- un `ChatMemoryRepository` (autoconfiguré : JDBC ; la base est en mémoire vive, ou dans un fichier avec le profil `persistant`).

## Squelette
```java
@Bean
ChatMemory chatMemory(ChatMemoryRepository repository) {
    return MessageWindowChatMemory.builder()
            .chatMemoryRepository(repository).maxMessages(10).build();
}

// à la construction du client
builder.defaultAdvisors(MessageChatMemoryAdvisor.builder(chatMemory).build())

// à chaque appel : l'identifiant de conversation est obligatoire
client.prompt().user(message)
      .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, conversationId))
      .call().content();
```

## Vérifier
- « Parle-moi de Flammèche. » puis « Et son propriétaire ? » : le modèle sait de qui on parle.
- Après redémarrage avec le profil `persistant`, la conversation est toujours là.

## Pièges
- Oubli de l'identifiant : l'appel est refusé (« conversationId is required »). Même identifiant pour tous : les conversations se mélangent.
- Fenêtre trop grande : chaque appel coûte plus cher (tokens d'entrée).
- Un exemple trouvé en ligne parle de *Session Memory* : c'est Spring AI 2.1, qui remplace `ChatMemory`. Le cours utilise la version 2.0, où `ChatMemory` est la bonne classe. Voir la notion [Mémoire de conversation](../notions/memoire-conversation.html).
