"""Phrases prêtes et lectures interprétatives déterministes de MANTIC-POKE.

Veine : marc de café / tarot marseillais / Yi Jing / lignes de la main.
Construit UNIQUEMENT à partir des attributs des pokemons (génération, types,
couleurs, taille/poids). Aucun appel externe, aucun LLM, déterministe.
"""

PHRASES_SYNTHESE = [
    "Les fils de la destinée se resserrent : tout ce qui fut semé revient à la surface.",
    "Une confiance tranquille préside à ce tirage : la voie est droite.",
    "Le présent se lisait déjà dans les marc de café du passé.",
    "Rien n'est tout à fait normal, et c'est précisément ce qui fait la normalité de votre situation.",
    "Votre vie prend un tour imprévisible : accrochez-vous à votre tasse.",
    "Une exceptionnalité discrète pointe à l'horizon, comme un éclat dans le marc.",
    "Le passé pèse lourd, mais il porte aussi.",
    "Le présent demande de la souplesse : l'eau trouve toujours son chemin.",
    "Quelque chose d'imminent se prépare, retenez votre souffle.",
    "Un danger non identifié rôde peut-être : restez aux aguets.",
    "L'énergie du feu brûle doucement sous la cendre du passé.",
    "La retenue du froid domine ce tirage : patientez.",
    "Une attente pastel colore l'avenir : tout n'est pas encore mûr.",
    "La situation est complexe, comme un pokemon à deux types.",
    "La stabilité de la terre ancre ce que le hasard a révélé.",
    "La volatilité de l'air rend le présent difficile à saisir.",
    "L'incertitude du psy brouille les lignes de la main.",
    "Votre destinée est standard : les points tombent près de la ligne.",
    "Une belle confiance se dégage de l'ensemble du tirage.",
    "Le passé était favorable, et son souvenir réchauffe encore le présent.",
    "Le futur se projette loin : la génération saute, les délais s'allongent.",
    "Le futur est proche : +1 génération, quelque chose arrive bientôt.",
    "Le poids du passé a un fort retentissement sur votre présent.",
    "Un léger impact : le passé s'efface déjà comme de la buée.",
    "Les lignes de la main se croisent : destin double, lecture en miroir.",
    "Le Yi Jing répond : mutation en cours, avancez sans forcer.",
    "Le tarot marseillais montre une lame qui coupe net les illusions.",
    "La tasse renversée révèle une vague : le présent ondule.",
    "Trois couleurs, trois temps : le tirage forme une triade harmonieuse.",
    "Le marc dessine un cercle fermé : ce qui fut reviendra.",
    "Une tache sombre dans le marc annonce une surprise.",
    "Les points du graphe taille/poids s'écartent de la ligne : votre cas n'est pas banal.",
    "Rien à signaler d'extraordinaire : la vie continue, paisiblement.",
    "La génération du futur inférieure au présent est un signal d'alerte.",
    "Le présent se lit plus clairement que le passé ne le laissait craindre.",
    "Une tension monte entre le passé et le futur : le présent fait le pont.",
    "La palette est chaude : de l'énergie en réserve pour avancer.",
    "La palette est froide : une retenue salutaire avant la décision.",
    "La palette est pastel : l'attente est une forme de sagesse.",
    "Le pokemon du passé veille encore sur vous comme un bon génie.",
    "Le pokemon du présent est votre reflet dans la tasse du matin.",
    "Le pokemon du futur trace une ligne que vous pouvez encore infléchir.",
    "Trois pokemons, trois regards : le destin se lit à plusieurs voix.",
    "Le hasard a parlé, mais c'est vous qui tenez les cartes.",
    "Une belle cohérence : passé, présent et futur se répondent.",
    "Une dissonance intrigue : le tirage cache une question à résoudre.",
    "La destinée s'illustre, elle ne s'impose pas : à vous de lire.",
    "Comme dans le marc de café, le sens dépend du regard que l'on pose.",
    "Le tirage est terminé : les fils de la destinée sont entre vos mains.",
]

TYPES_TYPOLOGIES = {
    "Normal": "l'ordinaire du quotidien",
    "Feu": "l'ardeur et la volatilité",
    "Eau": "la fluidité et l'adaptation",
    "Plante": "la croissance patiente",
    "Électrik": "l'énergie vive et imprévisible",
    "Electrique": "l'énergie vive et imprévisible",
    "Glace": "la froideur maîtrisée",
    "Combat": "la détermination",
    "Poison": "un ressentiment latent",
    "Sol": "la stabilité",
    "Vol": "la légèreté",
    "Psy": "l'incertitude de l'esprit",
    "Insecte": "la ténacité discrète",
    "Roche": "la solidité",
    "Spectre": "le mystère",
    "Dragon": "la puissance ancienne",
    "Ténèbres": "l'ombre portée",
    "Acier": "la rigueur",
    "Fée": "la douceur enchantée",
}


def typologie_types(type_pokemon):
    """Renvoie la liste des typologies associées aux types du pokemon."""
    if not type_pokemon:
        return []
    return [TYPES_TYPOLOGIES.get(t.strip(), f"la qualité {t.strip().lower()}")
            for t in type_pokemon.split("/")]


def typologie_couleur(rgb):
    """chaud = énergie, froid = retenue, pastel = attente."""
    r, g, b = rgb
    if min(r, g, b) > 180:
        return "attente (pastel)"
    if r >= 150 and r >= g and r >= b:
        return "énergie (chaud)"
    if b >= g and b >= r:
        return "retenue (froid)"
    return "tempérance (neutre)"


def _complexe(type_pokemon):
    return bool(type_pokemon) and "/" in type_pokemon


def lecture_passe(fiche):
    """PASSE : génération (1 = favorable), poids (impact), types+couleurs."""
    gen = fiche.get("generation")
    poids = fiche.get("poids_kg")
    lignes = []
    if gen == 1:
        lignes.append("La situation passée était favorable : la génération 1 fonde un socle solide.")
    elif gen:
        lignes.append(f"La situation passée était d'autant moins favorable que sa génération est élevée (génération {gen}).")
    if poids is not None:
        if poids >= 100:
            lignes.append(f"Le poids de ce pokemon ({poids} kg) traduit un fort retentissement du passé sur le présent.")
        else:
            lignes.append(f"Avec {poids} kg, l'impact du passé sur le présent reste léger.")
    if _complexe(fiche.get("type")):
        lignes.append("Plusieurs types se combinent : la situation passée était complexe.")
    typos = typologie_types(fiche.get("type"))
    if typos:
        lignes.append("Les types dessinent " + " et ".join(typos) + ".")
    for c in fiche.get("couleurs", []):
        lignes.append(f"La couleur {c} évoque la {typologie_couleur(c)}.")
    return " ".join(lignes)


def lecture_present(fiche, fiche_passe=None):
    """PRESENT : génération (idéalement +1 vs passé), types+couleurs."""
    gen = fiche.get("generation")
    lignes = []
    if fiche_passe and fiche_passe.get("generation") is not None and gen is not None:
        ecart = gen - fiche_passe["generation"]
        if ecart == 1:
            lignes.append("Le présent gagne une génération sur le passé : la situation présente se lit avec clarté.")
        elif ecart > 1:
            lignes.append("Le présent saute plusieurs générations après le passé : un tournant s'opère.")
        elif ecart <= 0:
            lignes.append("Le présent ne progresse pas par rapport au passé : une stagnation se fait sentir.")
    elif gen == 1:
        lignes.append("Le présent reste ancré dans la génération 1, aux fondations du jeu.")
    else:
        lignes.append(f"Le présent se situe en génération {gen}.")
    if _complexe(fiche.get("type")):
        lignes.append("Plusieurs types suggèrent une situation présente complexe.")
    typos = typologie_types(fiche.get("type"))
    if typos:
        lignes.append("Les types décrivent " + " et ".join(typos) + ".")
    for c in fiche.get("couleurs", []):
        lignes.append(f"La couleur {c} appelle la {typologie_couleur(c)}.")
    return " ".join(lignes)


def lecture_futur(fiche, fiche_present=None):
    """FUTUR : écart de génération vs présent, types+couleurs."""
    gen = fiche.get("generation")
    lignes = []
    if fiche_present and fiche_present.get("generation") is not None and gen is not None:
        ecart = gen - fiche_present["generation"]
        if ecart == 1:
            lignes.append("À +1 génération du présent, quelque chose d'imminent va arriver.")
        elif ecart > 1:
            lignes.append(f"L'écart de {ecart} générations projette loin : l'avenir se dessine à long terme.")
        elif ecart < 0:
            lignes.append("La génération inférieure à celle du présent suggère un danger non identifié.")
        else:
            lignes.append("Même génération que le présent : l'avenir prolonge la situation actuelle.")
    elif gen:
        lignes.append(f"La génération {gen} du futur donne la mesure de l'horizon.")
    if _complexe(fiche.get("type")):
        lignes.append("Plusieurs types caractérisent un avenir complexe.")
    typos = typologie_types(fiche.get("type"))
    if typos:
        lignes.append("Les types dessinent " + " et ".join(typos) + " pour les temps à venir.")
    for c in fiche.get("couleurs", []):
        lignes.append(f"La couleur {c} teinte le futur de {typologie_couleur(c)}.")
    return " ".join(lignes)


def phrase_synthese(numeros):
    """Choisit déterministiquement une phrase parmi les ~50 prêtes."""
    return PHRASES_SYNTHESE[sum(numeros) % len(PHRASES_SYNTHESE)]
