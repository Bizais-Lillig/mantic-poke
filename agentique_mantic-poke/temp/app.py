"""MANTIC-POKE — application Streamlit.

Lancement : uv run streamlit run scripts/app.py (depuis la racine du projet).
Navigation par st.session_state : accueil -> PASSE -> PRESENT -> FUTUR -> SYNTHESE.
S'appuie sur les scripts de la tâche n°1 (scripts/tirage.py) et lit temp/tirage.json.
"""
import importlib.util
import io
import json
import os
import sys
import sysconfig
import zipfile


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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(ROOT, "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)

import streamlit as st
from PIL import Image

import interpretations as interp
import tirage as tirage_mod

TEMP = os.path.join(ROOT, "temp")
MOISSON = os.path.join(ROOT, "moisson")
FICHIER_TIRAGE = os.path.join(TEMP, "tirage.json")
ROLES = ["PASSE", "PRESENT", "FUTUR"]


def hex_couleur(rgb):
    return "#{:02x}{:02x}{:02x}".format(*[int(c) for c in rgb])


def image_accueil():
    """Image composée de 3 cartes pokemon (depuis moisson/), sauvée dans temp/."""
    jpgs = sorted(f for f in os.listdir(MOISSON) if f.endswith(".jpg")) if os.path.isdir(MOISSON) else []
    if not jpgs:
        return None
    choix = [jpgs[int(i * (len(jpgs) - 1) / 2)] for i in range(3)] if len(jpgs) >= 3 else jpgs * 3
    cartes = []
    for nom in choix[:3]:
        im = Image.open(os.path.join(MOISSON, nom)).convert("RGB")
        im.thumbnail((220, 220))
        cartes.append(im)
    w = sum(im.width for im in cartes)
    h = max(im.height for im in cartes)
    compose = Image.new("RGB", (w, h), (20, 20, 30))
    x = 0
    for im in cartes:
        compose.paste(im, (x, 0))
        x += im.width
    chemin = os.path.join(TEMP, "accueil_cartes.jpg")
    os.makedirs(TEMP, exist_ok=True)
    compose.save(chemin)
    return chemin


def palette_jpg(couleurs, chemin):
    """Image palette de 3 bandes RGB, sauvée dans temp/."""
    n = max(len(couleurs), 1)
    im = Image.new("RGB", (60 * n, 60))
    for i, c in enumerate(couleurs):
        bande = Image.new("RGB", (60, 60), tuple(int(v) for v in c))
        im.paste(bande, (60 * i, 0))
    im.save(chemin)
    return chemin


def lancer_tirage():
    """Déclenche le tirage via les scripts de la tâche n°1."""
    resultat = tirage_mod.tirage_complet()  # écrit aussi temp/tirage.json
    st.session_state["tirage"] = resultat
    st.session_state["lectures"] = construire_lectures(resultat)
    st.session_state["page"] = "passe"


def nouveau_tirage():
    st.session_state.pop("tirage", None)
    st.session_state.pop("lectures", None)
    st.session_state["page"] = "accueil"


def construire_lectures(resultat):
    return {
        "PASSE": interp.lecture_passe(resultat["PASSE"]),
        "PRESENT": interp.lecture_present(resultat["PRESENT"], resultat["PASSE"]),
        "FUTUR": interp.lecture_futur(resultat["FUTUR"], resultat["PRESENT"]),
    }


def charger_tirage_existant():
    if os.path.exists(FICHIER_TIRAGE):
        with open(FICHIER_TIRAGE, encoding="utf-8") as f:
            resultat = json.load(f)
        st.session_state["tirage"] = resultat
        st.session_state["lectures"] = construire_lectures(resultat)
        return True
    return False


def page_accueil():
    st.title("MANTIC-POKE")
    st.write("Un tirage ? Les pokemons vous aident à dénouer les fils de la destinée.")
    img = image_accueil()
    if img:
        st.image(img, caption="Trois cartes, trois destins")
    st.button("TIRAGE", on_click=lancer_tirage)


def page_pokemon(role):
    tirage = st.session_state["tirage"]
    fiche = tirage[role]
    st.title(fiche["nom"])
    gauche, droite = st.columns(2)
    with gauche:
        st.image(fiche["image"], caption=f"N°{fiche['numero']} — {role}")
        st.write("Couleurs représentatives :")
        ccols = st.columns(3)
        for col, c in zip(ccols, fiche.get("couleurs", [])):
            col.markdown(
                f'<div style="background-color:{hex_couleur(c)};height:40px;'
                f'border-radius:6px;" title="{c}"></div>',
                unsafe_allow_html=True)
    with droite:
        st.markdown(f"*{fiche['texte']}*")
        a, b = st.columns(2)
        with a:
            st.write(f"**Numéro** : {fiche['numero']}")
            st.write(f"**Type** : {fiche['type']}")
            st.write(f"**Génération** : {fiche['generation']}")
        with b:
            st.write(f"**Taille** : {fiche['taille_m']} m")
            st.write(f"**Poids** : {fiche['poids_kg']} kg")
            st.write(f"[Fiche pokemondb]({fiche['url']})")
    lecture = st.session_state["lectures"][role]
    couleur = hex_couleur(fiche["couleurs"][0]) if fiche.get("couleurs") else "#aa3377"
    st.markdown(
        f'<p style="color:{couleur}; font-size:18px; font-style:italic;">{lecture}</p>',
        unsafe_allow_html=True)
    suivant = {"PASSE": ("Voir le PRESENT", "present"),
               "PRESENT": ("Voir le FUTUR", "futur"),
               "FUTUR": ("Voir la SYNTHESE", "synthese")}[role]
    st.button(suivant[0], on_click=lambda p=suivant[1]: st.session_state.update(page=p))


def construire_zip(resultat, lectures):
    """Zip dans temp/ : images des 3 pokemons, palettes .jpg, texte affiché .md."""
    os.makedirs(TEMP, exist_ok=True)
    chemin_zip = os.path.join(TEMP, "mantic_poke_tirage.zip")
    lignes_md = ["# MANTIC-POKE — texte du tirage", ""]
    numeros = []
    with zipfile.ZipFile(chemin_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for role in ROLES:
            f = resultat[role]
            numeros.append(f["numero"])
            nom_fichier = f["nom"].lower()
            z.write(f["image"], arcname=f"{nom_fichier}.jpg")
            pal = palette_jpg(f.get("couleurs", []),
                              os.path.join(TEMP, f"palette_{nom_fichier}.jpg"))
            z.write(pal, arcname=f"palette_{nom_fichier}.jpg")
            lignes_md += [
                f"## {role} — {f['nom']} (n°{f['numero']})",
                f"- URL : {f['url']}",
                f"- Type : {f['type']} | Génération : {f['generation']}",
                f"- Taille : {f['taille_m']} m | Poids : {f['poids_kg']} kg",
                f"- Couleurs : {f.get('couleurs', [])}",
                "",
                f"*{f['texte']}*",
                "",
                f"**Lecture** : {lectures[role]}",
                "",
            ]
        lignes_md += ["## Synthèse", "", interp.phrase_synthese(numeros), ""]
        z.writestr("tirage.md", "\n".join(lignes_md))
    with open(chemin_zip, "rb") as f:
        return f.read()


def page_synthese():
    resultat = st.session_state["tirage"]
    lectures = st.session_state["lectures"]
    numeros = [resultat[r]["numero"] for r in ROLES]
    st.title("SYNTHESE")
    st.markdown(f"*{interp.phrase_synthese(numeros)}*")
    cols = st.columns(3)
    for col, role in zip(cols, ROLES):
        f = resultat[role]
        with col:
            st.image(f["image"])
            st.subheader(f["nom"])
            st.write(role)
            pal = palette_jpg(f.get("couleurs", []),
                              os.path.join(TEMP, f"palette_{f['nom'].lower()}.jpg"))
            st.image(pal)
    zip_bytes = construire_zip(resultat, lectures)
    st.download_button("Télécharger le zip du tirage", data=zip_bytes,
                       file_name="mantic_poke_tirage.zip", mime="application/zip")
    st.button("Tenter un nouveau tirage", on_click=nouveau_tirage)


def main():
    st.set_page_config(page_title="MANTIC-POKE", layout="wide")
    page = st.session_state.get("page", "accueil")
    if page == "accueil":
        page_accueil()
    else:
        if "tirage" not in st.session_state:
            if not charger_tirage_existant():
                st.session_state["page"] = "accueil"
                st.rerun()
        if page == "synthese":
            page_synthese()
        else:
            page_pokemon(page.upper())


main()
