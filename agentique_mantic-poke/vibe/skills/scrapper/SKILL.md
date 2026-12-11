---
name: scrapper
description: "Tâche n°1 du projet mantic-poke : moissonner https://pokemondb.net/pokedex/all — tirer 3 numéros au hasard (1-1025), télécharger pages HTML et images des 3 pokemons, extraire leurs caractéristiques et leurs couleurs dominantes. À charger pour tout script de scraping du site pokemon."
user-invocable: false
---

# Scrapper — moisson des pokemons

## Quand charger cette skill
Tâche n°1 de la pipeline (voir AGENTS.md) : choisir trois pokemons au hasard et compiler leurs informations.

## Site cible et règles réseau
- Liste complète : https://pokemondb.net/pokedex/all ; fiche individuelle : https://pokemondb.net/pokedex/<nom>.
- Attendre 2 secondes entre chaque requête (obligatoire).
- Ne jamais lire `.env`.

## Fichiers de référence (lecture seule, ne jamais modifier)
- `references/modules.py` : fonctions réutilisables fournies par le brief.
- `references/moissons/` : exemples déjà téléchargés (pages `.html` + images `.jpg`) — s'en servir pour tester l'extraction hors ligne.

## Fonctions disponibles dans `references/modules.py`
- `demander(url)`, `recuperer_page(url, chemin)` : requête + sauvegarde HTML (ne retélécharge pas si le fichier existe).
- `liste_pokemon()` : URL de toutes les fiches.
- `choisir(adresses, n)` : sélection de n adresses.
- `page(url)` : fiche parsée (BeautifulSoup), sauvegardée dans `moisson/`.
- `telecharger_image(url, nom)` : image `.jpg` dans `moisson/`.
- `extraire_texte`, `extraire_generation`, `extraire_nombre`, `extraire_fiche(url)` : extraction vers un dictionnaire (clés : `numero`, `nom`, `type`, `generation`, `taille_m`, `poids_kg`, `image`, `texte`).
- `construire_df(adresses)` : DataFrame pandas des fiches.
- `couleurs_principales(chemin, k=3)` : jusqu'à 3 couleurs RGB dominantes d'une image.
- `graphe_types`, `graphe_generations`, `graphe_regression`, `graphe_palettes` : visualisations.

## Conventions de sortie
- Pages `.html` et images `.jpg` téléchargées vont dans le dossier `moisson/` à la racine du projet ; réutiliser les fichiers existants plutôt que retélécharger.
- Tirage : 3 chiffres entre 1 et 1025 = numéros nationaux ; ordre conservé : 1er = PASSE, 2e = PRESENT, 3e = FUTUR.
- Scripts écrits d'abord dans `temp/`, testés, puis enregistrés dans `scripts/` : `random.py`, `id.py`, `scrapping_opening.py`, `documentation.py`, `image_in_color.py`.

## Règles
- Exécution : `uv run python scripts/...` uniquement (jamais `pip`, jamais `python` seul).
- Aucune installation de dépendance : en cas de `ModuleNotFoundError`, signaler à l'agent `installateur`.
