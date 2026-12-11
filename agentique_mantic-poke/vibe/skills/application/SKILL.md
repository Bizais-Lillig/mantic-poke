---
name: application
description: "Tâche n°2 du projet mantic-poke : construire l'application Streamlit MANTIC-POKE (tirage de 3 pokemons PASSE/PRESENT/FUTUR, lectures interprétatives, page de synthèse, téléchargement zip). À charger pour tout travail sur l'application."
user-invocable: false
---

# Application — MANTIC-POKE (Streamlit)

## Quand charger cette skill
Tâche n°2 de la pipeline : l'application Streamlit qui orchestre les scripts de la tâche n°1 (`scrapper`).

## Règles du jeu (référence)
Lire `references/mantic_poke_intro.md` : tirage de 3 chiffres (1-1025) → 3 pokemons ; lectures PASSE / PRESENT / FUTUR selon génération, types, couleurs, taille/poids ; page de synthèse finale.

## Structure de l'application
- **Accueil** : titre « MANTIC-POKE », texte « Un tirage ? Les pokemons vous aident à dénouer les fils de la destinée. », une image composée de 3 cartes pokemon, un bouton « TIRAGE ».
- **TIRAGE** lance le tirage (scripts de la tâche n°1) puis affiche la page **PASSE** (1er pokemon) : image à gauche, nom au-dessus, 3 couleurs représentatives, texte en italiques à droite, caractéristiques en double colonne, lecture interprétative en couleur ; bouton vers PRESENT.
- **PRESENT** (2e pokemon) puis **FUTUR** (3e pokemon) : même mise en page, boutons de navigation en bas de page.
- **SYNTHESE** : une phrase choisie parmi une cinquantaine, les 3 pokemons côte à côte (nom, PASSE/PRESENT/FUTUR, palette de 3 couleurs), bouton de téléchargement d'un zip (images + palettes `.jpg` + texte affiché `.md`/`.txt`), bouton « Tenter un nouveau tirage ».
- **Textes interprétatifs** : veine marc de café, tarot, Yi Jing, lignes de la main ; sur la base des attributs ou un texte par pokemon. Toute consultation d'un LLM (petit modèle Mistral via OpenRouter) doit être validée par l'utilisateur ; la clé API reste dans `.env`, jamais dans le code.

## Contraintes techniques
- Streamlit obligatoire ; l'application s'appuie sur les scripts de `scripts/` (tâche n°1).
- Exécution : `uv run ...` uniquement ; l'application est testée 5 fois avant livraison.
- Scripts écrits d'abord dans `temp/`, testés, puis enregistrés dans `scripts/`.
- Ne modifier aucun fichier de cette skill ; ne jamais lire `.env` ; aucune installation (`ModuleNotFoundError` → agent `installateur`).
