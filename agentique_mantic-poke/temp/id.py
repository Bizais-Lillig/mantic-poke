"""Identification des pokemons à partir de 3 numéros nationaux.

S'appuie sur la liste de https://pokemondb.net/pokedex/all, ordonnée par
numéro national : l'index i correspond au numéro i+1.
Réutilise moisson/all_pokemons.html si le fichier existe déjà.
"""
import importlib.util
import json
import os
import sys
import sysconfig
import time


def _charger_random_stdlib():
    """Enregistre le vrai module random de la stdlib dans sys.modules, car le
    fichier random.py de ce projet masquerait sinon le module stdlib."""
    mod = sys.modules.get("random")
    if mod is not None and hasattr(mod, "randint"):
        return
    chemin = os.path.join(sysconfig.get_path("stdlib"), "random.py")
    spec = importlib.util.spec_from_file_location("random", chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["random"] = mod
    spec.loader.exec_module(mod)


_charger_random_stdlib()

import requests
from bs4 import BeautifulSoup

URL = "https://pokemondb.net/pokedex/all"
ID = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
LAPSE = 15  # timeout en secondes
ATTENTE = 2  # secondes entre chaque requête réseau (obligatoire)
DOSSIER_MOISSON = "moisson"
FICHIER_LISTE = os.path.join(DOSSIER_MOISSON, "all_pokemons.html")
FICHIER_NUMEROS = os.path.join("temp", "numeros.json")


def demander(url):
    r = requests.get(url, timeout=LAPSE, headers={"User-Agent": ID})
    if r.status_code != 200:
        raise RuntimeError(f"Erreur {r.status_code} pour l'URL : {url}")
    return r


def recuperer_page(url, chemin):
    """Renvoie le HTML de l'url, en le lisant depuis le disque si déjà téléchargé."""
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            return f.read()
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    r = demander(url)
    time.sleep(ATTENTE)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(r.text)
    return r.text


def liste_pokemon():
    """URLs des fiches, ordonnées par numéro national (index i -> n° i+1)."""
    html = recuperer_page(URL, FICHIER_LISTE)
    soupe = BeautifulSoup(html, "html.parser")
    liens, vus = [], set()
    for a in soupe.find_all("a", "ent-name"):
        href = a.get("href", "")
        if href.startswith("/pokedex/"):
            url = "https://pokemondb.net" + href
            if url not in vus:
                vus.add(url)
                liens.append(url)
    return liens


def nom_depuis_url(url):
    return url.rstrip("/").split("/")[-1]


def identifier(numeros):
    """Renvoie [{numero, nom, url}] pour chaque numéro national donné."""
    liste = liste_pokemon()
    pokemons = []
    for n in numeros:
        if not 1 <= n <= len(liste):
            raise ValueError(f"Numéro {n} hors limites (1..{len(liste)})")
        url = liste[n - 1]  # index i correspond au numéro i+1
        pokemons.append({"numero": n, "nom": nom_depuis_url(url), "url": url})
    return pokemons


if __name__ == "__main__":
    if len(sys.argv) == 4:
        numeros = [int(x) for x in sys.argv[1:4]]
    elif os.path.exists(FICHIER_NUMEROS):
        with open(FICHIER_NUMEROS, encoding="utf-8") as f:
            numeros = json.load(f)
    else:
        print("Usage : uv run python scripts/id.py <n1> <n2> <n3> "
              "(ou temp/numeros.json présent)")
        sys.exit(1)
    for p in identifier(numeros):
        print(f"n°{p['numero']} -> {p['nom']} ({p['url']})")
