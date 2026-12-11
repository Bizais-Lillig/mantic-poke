"""Moissonnage des fiches : télécharge (si absent) la page .html et l'image .jpg
de chaque pokemon dans le dossier moisson/ à la racine du projet.

Respecte 2 secondes entre chaque requête réseau et ne retélécharge jamais
un fichier déjà présent.
"""
import importlib.util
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

ID = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
LAPSE = 15  # timeout en secondes
ATTENTE = 2  # secondes entre chaque requête réseau (obligatoire)
DOSSIER_MOISSON = "moisson"


def demander(url):
    r = requests.get(url, timeout=LAPSE, headers={"User-Agent": ID})
    if r.status_code != 200:
        raise RuntimeError(f"Erreur {r.status_code} pour l'URL : {url}")
    return r


def telecharger(url, chemin):
    """Télécharge url vers chemin en binaire ; ne fait rien si le fichier existe."""
    if os.path.exists(chemin):
        print(f"Déjà présent : {chemin}")
        return chemin
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    r = demander(url)
    time.sleep(ATTENTE)
    with open(chemin, "wb") as f:
        f.write(r.content)
    print(f"Téléchargé : {chemin}")
    return chemin


def ouvrir_fiche(nom):
    """Renvoie la fiche BeautifulSoup lue depuis moisson/<nom>.html (hors ligne)."""
    chemin = os.path.join(DOSSIER_MOISSON, nom + ".html")
    with open(chemin, encoding="utf-8") as f:
        return BeautifulSoup(f.read(), "html.parser")


def moissonner_page(pokemon):
    """Télécharge la page .html du pokemon si absente ; renvoie son chemin."""
    chemin = os.path.join(DOSSIER_MOISSON, pokemon["nom"] + ".html")
    return telecharger(pokemon["url"], chemin)


def moissonner_image(pokemon, soupe=None):
    """Télécharge l'image .jpg du pokemon si absente ; renvoie son chemin."""
    chemin = os.path.join(DOSSIER_MOISSON, pokemon["nom"] + ".jpg")
    if os.path.exists(chemin):
        print(f"Déjà présent : {chemin}")
        return chemin
    if soupe is None:
        soupe = ouvrir_fiche(pokemon["nom"])
    src = soupe.find("main").find("img")["src"]
    if src.startswith("//"):
        src = "https:" + src
    return telecharger(src, chemin)


def moissonner(pokemons):
    """Moissonne page + image de chaque pokemon de la liste."""
    os.makedirs(DOSSIER_MOISSON, exist_ok=True)
    for p in pokemons:
        moissonner_page(p)
        soupe = ouvrir_fiche(p["nom"])
        moissonner_image(p, soupe)


if __name__ == "__main__":
    from id import FICHIER_NUMEROS, identifier
    import json
    with open(FICHIER_NUMEROS, encoding="utf-8") as f:
        numeros = json.load(f)
    moissonner(identifier(numeros))
