"""Orchestration complète de la chaîne de scraping :
tirage -> identification -> moisson -> extraction -> couleurs -> temp/tirage.json.
"""
import importlib.util
import json
import os
import sys
import sysconfig


def _charger_random_stdlib():
    """Enregistre le vrai module random de la stdlib dans sys.modules, car le
    fichier random.py de ce projet masquerait sinon le module stdlib."""
    mod = sys.modules.get("random")
    if mod is not None and hasattr(mod, "randint"):
        return mod
    chemin = os.path.join(sysconfig.get_path("stdlib"), "random.py")
    spec = importlib.util.spec_from_file_location("random", chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["random"] = mod
    spec.loader.exec_module(mod)
    return mod


def _charger_voisin(nom):
    """Charge un module de ce dossier (notre random.py notamment) sous un nom
    distinct du module stdlib 'random'."""
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "mp_" + nom, os.path.join(here, nom + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_charger_random_stdlib()

mp_random = _charger_voisin("random")
from id import identifier
from scrapping_opening import moissonner
from documentation import extraire_fiche
from image_in_color import ajouter_couleurs

ROLES = mp_random.ROLES
tirer_trois = mp_random.tirer_trois

FICHIER_NUMEROS = os.path.join("temp", "numeros.json")
FICHIER_TIRAGE = os.path.join("temp", "tirage.json")


def tirage_complet():
    # 1. Tirage de 3 numéros au hasard (1er=PASSE, 2e=PRESENT, 3e=FUTUR)
    numeros = tirer_trois()
    os.makedirs("temp", exist_ok=True)
    with open(FICHIER_NUMEROS, "w", encoding="utf-8") as f:
        json.dump(numeros, f)
    print(f"Tirage : {dict(zip(ROLES, numeros))}")

    # 2. Identification des pokemons concernés
    pokemons = identifier(numeros)
    for p in pokemons:
        print(f"  n°{p['numero']} -> {p['nom']} ({p['url']})")

    # 3. Moisson des pages .html et images .jpg dans moisson/
    moissonner(pokemons)

    # 4. Extraction des informations + 5. couleurs dominantes
    resultat = {}
    for role, p in zip(ROLES, pokemons):
        fiche = extraire_fiche(p["nom"], p["url"])
        resultat[role] = ajouter_couleurs(fiche)

    # 6. Écriture du JSON complet
    with open(FICHIER_TIRAGE, "w", encoding="utf-8") as f:
        json.dump(resultat, f, ensure_ascii=False, indent=2)
    print(f"JSON complet écrit dans {FICHIER_TIRAGE}")
    return resultat


if __name__ == "__main__":
    tirage_complet()
