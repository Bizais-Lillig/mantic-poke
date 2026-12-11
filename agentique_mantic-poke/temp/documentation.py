"""Extraction des informations de chaque fiche moissonnée vers un dictionnaire
(clés : numero, nom, type, generation, taille_m, poids_kg, image, texte, url)
et compilation dans temp/tirage.json.
"""
import importlib.util
import json
import os
import re
import sys
import sysconfig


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

from bs4 import BeautifulSoup

DOSSIER_MOISSON = "moisson"
FICHIER_NUMEROS = os.path.join("temp", "numeros.json")
FICHIER_TIRAGE = os.path.join("temp", "tirage.json")


def extraire_texte(soupe):
    return "".join(p.get_text() for p in soupe.find("main").find_all("p"))


def extraire_generation(soupe):
    texte = extraire_texte(soupe)
    m = re.search(r"introduced in Generation (\d+)", texte)
    if m:
        return int(m.group(1))
    m = re.search(r"\d+", texte)
    return int(m.group(0)) if m else None


def extraire_nombre(chaine):
    m = re.search(r"(\d+(?:[.,]\d+)?)", chaine)
    return float(m.group(1).replace(",", ".")) if m else None


def extraire_fiche(nom, url):
    """Extrait le dictionnaire d infos depuis moisson/<nom>.html (hors ligne)."""
    chemin_html = os.path.join(DOSSIER_MOISSON, nom + ".html")
    with open(chemin_html, encoding="utf-8") as f:
        soupe = BeautifulSoup(f.read(), "html.parser")
    numero = type_pokemon = taille_m = poids_kg = None
    table = soupe.find("table", "vitals-table")
    for tr in table.find_all("tr"):
        th = tr.find("th").get_text(strip=True)
        td = tr.find("td")
        if th.startswith("National"):
            numero = int(td.get_text(strip=True))
        elif th == "Type":
            type_pokemon = td.get_text("/", strip=True)
        elif th == "Height":
            taille_m = extraire_nombre(td.get_text())
        elif th == "Weight":
            poids_kg = extraire_nombre(td.get_text())
    return {
        "numero": numero,
        "nom": soupe.find("h1").get_text(strip=True),
        "type": type_pokemon,
        "generation": extraire_generation(soupe),
        "taille_m": taille_m,
        "poids_kg": poids_kg,
        "image": os.path.join(DOSSIER_MOISSON, nom + ".jpg"),
        "texte": extraire_texte(soupe),
        "url": url,
    }


def compiler(pokemons):
    """Extrait toutes les fiches et écrit temp/tirage.json."""
    fiches = [extraire_fiche(p["nom"], p["url"]) for p in pokemons]
    with open(FICHIER_TIRAGE, "w", encoding="utf-8") as f:
        json.dump(fiches, f, ensure_ascii=False, indent=2)
    print(f"{len(fiches)} fiches compilées dans {FICHIER_TIRAGE}")
    return fiches


if __name__ == "__main__":
    from id import FICHIER_NUMEROS, identifier
    with open(FICHIER_NUMEROS, encoding="utf-8") as f:
        numeros = json.load(f)
    compiler(identifier(numeros))
