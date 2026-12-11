"""Tirage de 3 numéros nationaux au hasard entre 1 et 1025.

Ordre conservé : 1er = PASSE, 2e = PRESENT, 3e = FUTUR.
Importable (fonction tirer_trois) et exécutable (affiche les 3 numéros).
"""
import importlib.util
import json
import os
import sys
import sysconfig


def charger_random_stdlib():
    """Charge et enregistre le vrai module random de la stdlib dans sys.modules.

    Nécessaire car ce fichier s'appelle random.py : sans cela, il masquerait
    le module stdlib random pour tout le processus (tempfile, secrets, etc.).
    """
    mod = sys.modules.get("random")
    if mod is not None and hasattr(mod, "randint"):
        return mod
    chemin = os.path.join(sysconfig.get_path("stdlib"), "random.py")
    spec = importlib.util.spec_from_file_location("random", chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["random"] = mod
    spec.loader.exec_module(mod)
    return mod


_random = charger_random_stdlib()

BORNE_MIN = 1
BORNE_MAX = 1025
N_TIRAGES = 3
ROLES = ["PASSE", "PRESENT", "FUTUR"]
FICHIER_NUMEROS = os.path.join("temp", "numeros.json")


def tirer_trois(borne_min=BORNE_MIN, borne_max=BORNE_MAX, n=N_TIRAGES):
    """Tire n chiffres au hasard entre borne_min et borne_max, ordre conservé."""
    return [_random.randint(borne_min, borne_max) for _ in range(n)]


if __name__ == "__main__":
    numeros = tirer_trois()
    for role, numero in zip(ROLES, numeros):
        print(f"{role} : n°{numero}")
    os.makedirs("temp", exist_ok=True)
    with open(FICHIER_NUMEROS, "w", encoding="utf-8") as f:
        json.dump(numeros, f)
    print(f"Numéros enregistrés dans {FICHIER_NUMEROS}")
