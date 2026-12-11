"""Extraction des jusqu'à 3 couleurs RGB dominantes de chaque image moissonnée,
ajoutées au dictionnaire de chaque pokemon (clé 'couleurs').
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
        return
    chemin = os.path.join(sysconfig.get_path("stdlib"), "random.py")
    spec = importlib.util.spec_from_file_location("random", chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["random"] = mod
    spec.loader.exec_module(mod)


_charger_random_stdlib()

import numpy as np
from PIL import Image

FICHIER_TIRAGE = os.path.join("temp", "tirage.json")


def couleurs_principales(chemin, k=3, n=32, ecart=60, fond=240):
    """Renvoie au plus k couleurs RGB, éloignées les unes des autres, sans le fond blanc."""
    im = Image.open(chemin).convert("RGB")
    im.thumbnail((100, 100))
    comptes = im.quantize(colors=n).convert("RGB").getcolors()
    comptes.sort(reverse=True)
    couleurs = []
    for nombre, c in comptes:
        c = np.array(c)
        if c.min() > fond:
            continue
        if all(np.linalg.norm(c - g) > ecart for g in couleurs):
            couleurs.append(c)
        if len(couleurs) == k:
            break
    return [c.tolist() for c in couleurs]


def ajouter_couleurs(fiche):
    """Ajoute la clé 'couleurs' (3 RGB) au dictionnaire d'une fiche."""
    fiche["couleurs"] = couleurs_principales(fiche["image"])
    return fiche


if __name__ == "__main__":
    with open(FICHIER_TIRAGE, encoding="utf-8") as f:
        fiches = json.load(f)
    fiches = [ajouter_couleurs(fiche) for fiche in fiches]
    with open(FICHIER_TIRAGE, "w", encoding="utf-8") as f:
        json.dump(fiches, f, ensure_ascii=False, indent=2)
    print(f"Couleurs ajoutées pour {len(fiches)} pokemons dans {FICHIER_TIRAGE}")
