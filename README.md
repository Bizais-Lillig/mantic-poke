# Mantic Poke

Exercices d'application des enseignements en premier semestre de master Humanités numériques à l'Ecole nationale des chartes (Paris, France).

Enseignants :
- Chahan Vidal-Gorène
- Alexandre Lionnet-Rollin

Les deux exercices s'appuient sur `uv` pour la gestion des dépendances.

## Pokémon database
L'objectif est de définir un certain nombre de fonctions pour requêter le site [Pokémon Database](https://pokemondb.net/pokedex/all) (son contenu textuel et ses images) conformément aux consignes établies par les concepteurs de l'exercice.

## Agentique - Mantic Poke

### Présentation
L'objectif est d'imaginer une application pour interagir avec la base de données. Cette application a été conçue avec l'aide d'une suite agentique.

Ici, l'application s'appelle Mantic Poke. Elle consiste à tirer au hasard trois cartes pokemon dans l'esprit d'un tirage de cartes de tarot marseillais ou du tirage de deux hexagrammes du *Yiking*. Le tirage est ensuite interprété en quatre étapes : passé, présent, futur et synthèse. L'ensemble de l'expérience est téléchargeable.

### Démarche
#### L'orchestrateur
Le système agentique repose sur Mistral Vibe. Les tâches de l'agent orchestrateur sont définies dans `AGENTS.md`. Des limites sont imposées pour qu'il délègue bel et bien les tâches aux sous-agents et qu'il leur impose des règles ainsi que des limites (pour que le travail soit interrompu au bout d'un certain temps par exemple).

Il est lancé avec le prompt suivant : 
> "Tu es l'agent orchestrateur chargé de travaillé avec un développeur et un installateur. L'installateur s'assure que toutes les dépendances nécessaires sont disponibles dans l'environnement. Le développeur écrit, teste et run des scripts. L'objectif : concevoir une application de jeux qui moissonne et exploite un site web qui recense et documente les pokemons.  A la fin, c'est toi qui feras tourner l'application 5 fois pour vérifier qu'elle fonctionne."

Il lui est demandé, à la fin, d'utiliser l'application cinq fois de suite pour qu'un intervenant indépendant du développpement s'assure que l'application fonctionne bien.

#### Les sous-agents
La tâche est simple, deux sous agents suffisent :
- un installateur
- un développeur

L'installateur gère les dépendances des différents scripts.

Le développeur est unique. Il était en effet logique que le développeur d'application maîtrise les scripts conçus pour scrapper le site web, traiter les informations du site et les stocker. C'est aussi lui qui teste le code. Il aurait été possible de solliciter au testeur.

Plutôt que de fournir des instructions déstructurées dans le `.toml` qui sert à définir les sous-agents, ces instructions sont rédigées en `.md` dans des fichiers enregistrés dans le dossier `prompts` (ce que permet Mistral).

Les instructions indiquent des objectifs et obligations, des interdits et des règles à respecter.

Chaque tâche doit donner lieu à une synthèse structurée à destination de l'ochestrateur.

L'objectif est que tout tourne ensuite sur la base des scripts. L'application ne nécessite pas d'usage d'un LLM : le choix en était donné au système agentique qui a jugé que c'était superflu.

#### Les skills
Les fonctions rédigées dans le cadre du premier exercice sont fournies au développeur pour référence.

Une "règle du jeu" synthétique lui est également fournie.

Les fichiers `.toml` des skills ont été rédigés sur la base de l'ensemble du projet par Mistral Vibe dans une phase préliminaire de vérification de l'ensemble du système agentique mis en place.

### Mise en oeuvre

Les tâches n'étaient pas compliquées à réaliser. Le système a mis presque une heure (en comprenant les interactions avec l'utilisateur pour des autorisations de commandes). L'orchestrateur affiche l'utilisation de 55 000 tokens.

Après confirmation que l'application fonctionne bien, Mistral Vibe a été chargé de la rédaction du `README.md" pour documenter la chaîne de traitement et l'application.

### Remarques
Ceci constitue une base qui nécessiterait quelques améliorations :
- correction du texte d'accueil ("trois cartes, un destin")
- un message pour signaler que tout se passe bien malgré le temps qui passe pour le tirage après pression du premier bouton
- un descriptif de la carte travaillé sur la base d'orientations plus claires : le contenu n'est pas très intelligible, la forme stylistique est sèche, et les couleurs sont représentées par des arrays.