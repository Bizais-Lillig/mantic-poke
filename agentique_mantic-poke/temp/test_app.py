"""Test de l'application MANTIC-POKE avec streamlit.testing.v1.AppTest.

Vérifie : page d'accueil (titre + bouton TIRAGE), clic sur TIRAGE,
enchaînement PASSE -> PRESENT -> FUTUR -> SYNTHESE (3 pokemons, couleurs,
synthèse), puis retour à l'accueil via « Tenter un nouveau tirage ».
"""
import importlib.util
import os
import sys
import sysconfig


def _charger_random_stdlib():
    """Enregistre le vrai random stdlib (temp/random.py masquerait sinon le stdlib)."""
    mod = sys.modules.get("random")
    if mod is not None and hasattr(mod, "randint"):
        return
    chemin = os.path.join(sysconfig.get_path("stdlib"), "random.py")
    spec = importlib.util.spec_from_file_location("random", chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["random"] = mod
    spec.loader.exec_module(mod)


_charger_random_stdlib()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "temp", "app.py")

from streamlit.testing.v1 import AppTest


def tous_textes(at):
    textes = [str(m.value) for m in at.markdown]
    for acc in ("title", "header", "subheader", "caption", "write"):
        for el in getattr(at, acc, []):
            textes.append(str(getattr(el, "value", el)))
    return textes


def labels_boutons(at):
    return [b.label for b in at.button]


def cliquer(at, label):
    for b in at.button:
        if b.label == label:
            b.click().run()
            return True
    return False


def main():
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    assert not at.exception, f"Exception au chargement : {at.exception}"
    textes = tous_textes(at)
    assert any("MANTIC-POKE" in t for t in textes), f"Titre absent : {textes}"
    assert any("dénouer les fils de la destinée" in t for t in textes), "Texte d'accueil absent"
    assert "TIRAGE" in labels_boutons(at), f"Bouton TIRAGE absent : {labels_boutons(at)}"
    print("PASS accueil : titre MANTIC-POKE + texte + bouton TIRAGE")

    assert cliquer(at, "TIRAGE"), "clic TIRAGE impossible"
    assert not at.exception, f"Exception après TIRAGE : {at.exception}"
    assert at.session_state["page"] == "passe", f"page={at.session_state['page']}"
    tirage = at.session_state["tirage"]
    assert set(tirage) == {"PASSE", "PRESENT", "FUTUR"}, f"clés tirage : {set(tirage)}"
    for role in ("PASSE", "PRESENT", "FUTUR"):
        for cle in ("numero", "nom", "type", "generation", "taille_m",
                    "poids_kg", "image", "texte", "url", "couleurs"):
            assert cle in tirage[role], f"clé {cle} manquante pour {role}"
    textes = tous_textes(at)
    assert any(tirage["PASSE"]["nom"] in t for t in textes), f"nom PASSE absent : {textes}"
    assert "Voir le PRESENT" in labels_boutons(at)
    print(f"PASS PASSE : {tirage['PASSE']['nom']} n°{tirage['PASSE']['numero']} affiché")

    assert cliquer(at, "Voir le PRESENT")
    assert at.session_state["page"] == "present"
    assert any(tirage["PRESENT"]["nom"] in t for t in tous_textes(at))
    assert "Voir le FUTUR" in labels_boutons(at)
    print(f"PASS PRESENT : {tirage['PRESENT']['nom']} n°{tirage['PRESENT']['numero']} affiché")

    assert cliquer(at, "Voir le FUTUR")
    assert at.session_state["page"] == "futur"
    assert any(tirage["FUTUR"]["nom"] in t for t in tous_textes(at))
    assert "Voir la SYNTHESE" in labels_boutons(at)
    print(f"PASS FUTUR : {tirage['FUTUR']['nom']} n°{tirage['FUTUR']['numero']} affiché")

    assert cliquer(at, "Voir la SYNTHESE")
    assert not at.exception, f"Exception synthèse : {at.exception}"
    assert at.session_state["page"] == "synthese"
    textes = tous_textes(at)
    for role in ("PASSE", "PRESENT", "FUTUR"):
        assert any(tirage[role]["nom"] in t for t in textes), f"{role} absent de la synthèse"
        assert any(role in t for t in textes), f"label {role} absent de la synthèse"
    sys.path.insert(0, os.path.dirname(os.path.abspath(APP)))
    import interpretations as interp
    numeros = [tirage[r]["numero"] for r in ("PASSE", "PRESENT", "FUTUR")]
    phrase = interp.phrase_synthese(numeros)
    assert any(phrase[:40] in t for t in textes), f"phrase de synthèse absente : {phrase!r}"
    assert any("SYNTHESE" in t for t in textes)
    assert "Tenter un nouveau tirage" in labels_boutons(at)
    zip_path = os.path.join(ROOT, "temp", "mantic_poke_tirage.zip")
    assert os.path.exists(zip_path), "zip non généré"
    import zipfile
    with zipfile.ZipFile(zip_path) as z:
        noms = z.namelist()
    assert any(n.endswith(".md") for n in noms), f"pas de .md dans le zip : {noms}"
    assert sum(n.endswith(".jpg") for n in noms) >= 6, f"zip incomplet : {noms}"
    print(f"PASS SYNTHESE : 3 pokemons + palettes + zip ({len(noms)} fichiers)")

    assert cliquer(at, "Tenter un nouveau tirage")
    assert at.session_state["page"] == "accueil"
    assert "TIRAGE" in labels_boutons(at)
    print("PASS retour accueil via « Tenter un nouveau tirage »")

    print("TOUS LES TESTS APPTEST PASSENT")


if __name__ == "__main__":
    main()
