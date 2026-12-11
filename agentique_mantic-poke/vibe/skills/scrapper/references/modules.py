import re
import time
from urllib.parse import urljoin

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import seaborn as sns
from bs4 import BeautifulSoup as BSoup
from PIL import Image

import os
from urllib.parse import urlsplit

def demander(url, stream=False):
    r = requests.get(url, timeout=LAPSE, headers={"User-Agent": f'{ID}'},stream=True) # stream = stream n'est pas accepté, le paramètre exige un booléen.
    if r.status_code != 200:
        print(f'Error {r.status_code} for URL: {url}')
        return None
    else:
        return(r)

def recuperer_page(url, chemin):
    if os.path.exists(chemin):
         with open(chemin, "r") as f:
            return f.read()
    else:
        r = demander(url)
        if r is None:
            print('URL inaccessible, page non sauvegardée')
            return None
        else:
            with open (chemin, "w") as f:
                f.write(r.text)
            print("Fichier sauvegardé")
            return r.text

def liste_pokemon():
    liste_liens = []
    r = recuperer_page(URL,"moisson/all_pokemons.html")
    if r is None:
        print("No pokemon page here anymore.")
        return liste_liens
    else:
        page = BSoup(r,'html.parser')
        all_poks = page.find_all('a',"ent-name")
        for a in all_poks:
            laref = "https://pokemondb.net" + a['href']
            liste_liens.append(laref)
        liste_propre = pd.Series(liste_liens).drop_duplicates().tolist()
        return liste_propre

def choisir(adresses, n):
    index = np.linspace(0, len(adresses) - 1, n)
    selection = []
    for i in index:
        selection.append(adresses[int(i)])
    return selection

def page(url):
    court = urlsplit(url).path
    filename = court.split("/")[2] # je ne ferais pas exactement comme ça : je voudrais enregistrer tous mes ifchiers
    path_filename = "moisson/" + filename + ".html"
    fiche = recuperer_page(url, path_filename)
#    fiche = recuperer_page(url,filename)
    if fiche is None:
        print("FAILED")
        return None
    else:
        mafiche = BSoup(fiche,'html.parser')
        return mafiche

def telecharger_image(source, chemin):
    path = "moisson/" + chemin + ".jpg"
    if os.path.exists(path):
        print("Fichier image déjà enregistré dans le dossier moisson.")
        im = Image.open(path)
        return im, path
    else:
        try:
            contenu = page(source)
            balise_img = (contenu.find("main")).find("img")
            url = balise_img['src']
            r = demander(url)
            im = Image.open(r.raw)
            im.save(f'{path}')
            return im, path
        except:
            print("FAILED")
            return None

def extraire_texte(lasoupe):
    #lafiche = page(lasoupe)
    letexte = ""
    for element in (lasoupe.find("main")).find_all("p"):
        letexte = letexte + element.get_text()
    return letexte

def extraire_generation(lasoupe):
#    if arg.startswith("http"):
#        letexte = extraire_texte(arg)
#    else:
#        letexte = arg
        # if letexte is None:
        #     print("Le texte n'est pas chargé")
        #     return None
    letexte=extraire_texte(lasoupe)
    pattern = r"\d+"
    match = re.search(pattern,letexte)
    if match:
        gen_num = int(match.group(0))
        print(gen_num)
        return gen_num
    else:
        print("Pas d'élément générationnel trouvé")
        return None

def extraire_nombre(arg):
    if arg.startswith("http"):
        letexte = extraire_texte(arg)
    else:
        letexte = arg
    pattern = r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\D*?(?:kg|m)\b" #r"(\d+(?:\.\d+)?)\D*?kg"
    match = re.search(pattern,letexte)
    if match:
        poids = match.group(1)
        poids_kg = float(poids.split(" ")[0])
        print(poids_kg)
        return poids_kg
    else:
        print("Pas d'élément de poids trouvé")
        return None

def extraire_fiche(url):
    fiche = page(url)
    if fiche == None:
        print("Rien à extraire")
        return None
    else:
        court = urlsplit(url).path
        filename = court.split("/")[2]
        path_html = "moisson/" + filename + ".html"
        path_image = "moisson/" + filename + ".jpg"
        nom = fiche.find("h1").get_text()
        texte = extraire_texte(fiche) #idem
        generation = extraire_generation(fiche)
        image = telecharger_image(url,filename)[1]
        table = fiche.find("table","vitals-table")
        all_info = table.find_all("tr")
        for info in all_info:
            if ((info.find("th")).get_text()).startswith("National "):
                 numero = int((info.find("td")).get_text())
            if (info.find("th")).get_text() == "Type":
                type = (info.find("td")).get_text("/", strip=True)
            if (info.find("th")).get_text() == "Weight":
                info_poids = (info.find("td")).get_text()
                poids_kg = extraire_nombre(info_poids)
            if (info.find("th")).get_text() == "Height":
                info_taille =  (info.find("td")).get_text()
                taille_m = extraire_nombre(info_taille)
        resultat = {
            'numero' : numero,
            'nom': nom,
            'type': type,
            'generation': generation,
            'taille_m': taille_m,
            'poids_kg' : poids_kg,
            'image': image,
            'texte': texte
        }
        return resultat

def construire_df(adresses):
    liste_infos = []
    for id in adresses:
        id_info = extraire_fiche(id)
        if id_info is None:
            pass
        else:
            liste_infos.append(id_info)
    data = pd.DataFrame(liste_infos)
    return data

def couleurs_principales(chemin, k=3, n=32, ecart=60, fond=240):
    """Renvoie au plus k couleurs RGB, éloignées les unes des autres, sans le fond blanc."""
    #On ouvre l'image avec PIL, on s'assure de l'ordre des canaux Rouge-Vert-Bleu
    im = Image.open(chemin).convert("RGB")
    #on crée une vignette à partir de l'image chargée, elle aura une largeur de 100 pixels, les proportions sont conservées
    im.thumbnail((100, 100))
    #On convertit l'image pour qu'elle ne contienne plus que n couleurs en RGB, puis on récupère la liste des couleurs dans l'image convertie. 
    comptes = im.quantize(colors=n).convert("RGB").getcolors()
    #On ordonne la liste des couleurs de celle avec les valeurs les plus élevées (en première position dans chaque tuple) à celles avec les valeurs les moins élevées
    #La première valeur dans chaque tuple correspond au nombre de pixels de la couleur exprimée dans la deuxième valeur du tuple
    comptes.sort(reverse=True)
    couleurs = []
    #On parcourt comptes et on convertit la deuxième valeur de chaque tuple en array
    for nombre, c in comptes:
        c = np.array(c)
    # si la valeur minimale parmi les trois valeurs du tuple est supérieure à la couleur du fond, on ignore ce type.
        if c.min() > fond:
            continue
    # on mesure l'écart entre la norme du candidat et celle des éléments stockés dans la liste couleurs. S'il est supérieur à l'écart défini en argument, on ajoute le candidat à la liste couleurs.
        if all(np.linalg.norm(c - g) > ecart for g in couleurs):
            couleurs.append(c)
    # une fois que la liste couleurs contient k éléments, on cesse de chercher des candidats.
        if len(couleurs) == k:
            break
    #les éléments de la liste ainsi obtenus sont convertis en listes
    return [c.tolist() for c in couleurs]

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

def types_separes(df):
    df4types = df.assign(type=df["type"].str.split("/")).explode("type")
    return df4types["type"].value_counts(ascending = False)

def graphe_types(df):
    lestypes = types_separes(df)
    fig,ax = plt.subplots()

    lestypes.plot(kind="barh")
    ax.yaxis.set_inverted(True)
    ax.set_xlabel('Nombre de pokemons')
    ax.set_title('Distribution des pokemons par type')

    plt.show()

def graphe_generations(df):
    dfbygen = df["generation"].value_counts()

    fig,ax = plt.subplots()
    
    dfbygen.sort_index().plot(kind="bar")
    ax.set_ylabel('Nombre')
    ax.set_xlabel('Générations')
    ax.set_title('Distribution des pokemons par génération')
    
    plt.show()

def graphe_regression(df):
    fig,axes = plt.subplots(1,2, figsize=(11,4))
    sns.regplot(data = df, x = 'taille_m', y='poids_kg', ax = axes [0])
    sns.regplot(data = df, x = np.log10(df['taille_m']),y = np.log10(df['poids_kg']), ax = axes [1])
    axes[0].set_xlabel("poids (en kg)")
    axes[0].set_ylabel("taille (en m)")
    axes[1].set_xlabel("log 10 du poids")
    axes[1].set_ylabel("log 10 de la taille")
    axes[0].set(title = "Poids / taille : valeurs brutes")
    axes[1].set(title = "Poids / taille : logarithme")
    plt.show()

def graphe_palettes(df, type_choisi, n=6):
    #1.
    adresses = liste_pokemon()
    #2
    liste_type_choisi = []
    
    for poke in adresses:
        if len(liste_type_choisi)>=n:
            break
        else:
            fiche = page(poke)
            if fiche == None:
                print("Rien à extraire")
                continue
            # else:
            table = fiche.find("table","vitals-table")
            all_info = table.find_all("tr")
            for info in all_info:
                    if (info.find("th")).get_text() == "Type":
                        td = info.find("td")
                        liste_types = [a.get_text(strip=True) for a in td.find_all("a")]
                        if type_choisi in liste_types:
                            liste_type_choisi.append(poke)
    #3
    df = construire_df(liste_type_choisi)
    df["couleurs"] = df["image"].apply(couleurs_principales)

    liste_refs = list(zip(df['nom'],df['image'],df['couleurs']))
    #4
    fig,axes= plt.subplots(2,len(liste_refs),figsize=(14,4))
    for ax in axes.flat: #une solution trouvée avec l'aide de Vibe
        ax.axis('off')
           
    for i,ref in enumerate(liste_refs):
        nom, chemin,coloris = ref
        axes[0,i].imshow(Image.open(chemin)) #pb : je le construis avec le dataframe, pas avec une liste
        axes[1,i].imshow(np.array([coloris],dtype=np.uint8)) # idem
        axes[0,i].set_title(nom)

    titre = "Type "+ type_choisi
    fig.suptitle(titre)
    return plt.show()