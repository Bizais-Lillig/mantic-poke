# MANTIC-POKE

Un jeu de tarot inspiré du tarot marseillais, du Yi Jing et de la lecture du marc de café,
illustré par des Pokemons. On tire trois chiffres au hasard entre 1 et 1025 (les numéros
nationaux), chacun associé à un Pokemon moissonné sur [pokemondb.net](https://pokemondb.net/pokedex/all).
Le premier Pokemon éclaire le **PASSÉ**, le deuxième le **PRÉSENT**, le troisième le **FUTUR**.

L'application est une application **Streamlit** qui orchestre toute la chaîne : tirage, moisson
web, extraction des fiches, couleurs dominantes, lectures interprétatives et synthèse téléchargeable.

## Arborescence

```text
mantic-poke/
├── AGENTS.md                  # règles du projet et pipeline orchestrateur
├── pyproject.toml / uv.lock   # dépendances (uv)
├── scripts/                   # chaîne de traitement et application
│   ├── random.py              # tirage de 3 numéros au hasard (1-1025)
│   ├── id.py                  # numéros -> noms/URLs des Pokemons
│   ├── scrapping_opening.py   # téléchargement .html/.jpg dans moisson/ (idempotent)
│   ├── documentation.py       # extraction des fiches -> dictionnaires
│   ├── image_in_color.py      # 3 couleurs RGB dominantes par image
│   ├── tirage.py              # orchestration complète -> temp/tirage.json
│   ├── interpretations.py     # lectures PASSE/PRÉSENT/FUTUR + ~50 phrases de synthèse
│   └── app.py                 # application Streamlit MANTIC-POKE
├── temp/                      # résultats et scripts de test (tirage.json, zip, logs…)
├── moisson/                   # pages .html et images .jpg téléchargées (réutilisées)
└── .vibe/                     # skills et références (lecture seule)
```

## Installation

Tout passe par **uv** (jamais `pip`, jamais `python` seul) :

```bash
cd mantic-poke
uv sync
# dépendances déjà déclarées dans pyproject.toml :
# requests, beautifulsoup4, pillow, pandas, numpy, matplotlib, seaborn,
# streamlit, python-dotenv
```

## La chaîne de scraping (tâche n°1)

Site cible : `https://pokemondb.net/pokedex/all` (fiche individuelle : `/pokedex/<nom>`).
**Règle réseau obligatoire : attendre 2 secondes entre chaque requête.** Les fichiers déjà
présents dans `moisson/` sont réutilisés sans retéléchargement.

```bash
uv run python scripts/random.py            # affiche 3 numéros (PASSE, PRESENT, FUTUR)
uv run python scripts/id.py 6 68 591       # n° -> charizard / machamp / amoonguss
uv run python scripts/tirage.py            # chaîne complète, écrit temp/tirage.json
```

`temp/tirage.json` contient les clés `PASSE`, `PRESENT`, `FUTUR`, chacune avec :
`numero`, `nom`, `type`, `generation`, `taille_m`, `poids_kg`, `image` (chemin dans `moisson/`),
`texte`, `url`, `couleurs` (3 RGB).

## L'application (tâche n°2)

```bash
uv run streamlit run scripts/app.py
```

Navigation (par `st.session_state`) :

```text
Accueil (titre MANTIC-POKE + bouton TIRAGE)
  -> PASSE   (1er Pokemon : image, nom, 3 couleurs, texte en italiques,
               caractéristiques en double colonne, lecture colorée)
  -> PRESENT (2e Pokemon, même mise en page)
  -> FUTUR   (3e Pokemon, même mise en page)
  -> SYNTHESE (phrase parmi ~50, 3 Pokemons côte à côte avec palettes,
               zip téléchargeable : 3 images + 3 palettes .jpg + tirage.md,
               bouton « Tenter un nouveau tirage »)
```

Les lectures interprétatives (`scripts/interpretations.py`) sont **100 % déterministes et
locales** : elles se construisent à partir de la génération, des types, des couleurs et de la
taille/poids selon les règles du jeu (génération 1 = passé favorable, écart de génération pour
le futur, types+couleurs = complexité/énergie/retenue/attente). Aucun appel à un LLM, aucune
clé API requise.

## Tests

```bash
uv run python temp/test_app.py scripts/app.py   # test fonctionnel complet (AppTest)
```

Vérifie : accueil -> TIRAGE (tirage réel) -> PASSE -> PRESENT -> FUTUR -> SYNTHESE (zip généré)
-> retour accueil. L'application a été exécutée **5 fois** avec succès par l'orchestrateur
(5/5 AppTest exit 0 + serveur Streamlit répondant HTTP 200 à chaque run).

## Règles importantes

- Exécutions uniquement via `uv run ...` depuis la racine du projet.
- La clé API éventuelle vit dans `.env` (lu uniquement par les scripts via python-dotenv) :
  jamais affichée, jamais copiée. Aucun script de ce projet n'en a besoin actuellement.
- Ne jamais écrire dans `results/` ni modifier `.vibe/skills/` (références en lecture seule).
- Les agents écrivent leurs scripts dans `scripts/` et leurs résultats dans `temp/`.
- Aucune dépendance n'est installée hors `uv add` (agent installateur uniquement).

## Limites connues

- `scripts/random.py` masque le module stdlib `random` : chaque script démarre par un préambule
  qui restaure le vrai module `random` dans `sys.modules`.
- Le tirage étant aléatoire, chaque exécution produit un JSON différent ; les moissons déjà
  présentes sont réutilisées.
- `.env` est absent du dépôt : aucune fonctionnalité ne l'exige pour l'instant.
