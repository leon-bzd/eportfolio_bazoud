"""
Générateur interactif d'une page Twig pour un apprentissage critique (AC).

FONCTIONNEMENT
1. Le programme pose les questions et range les réponses dans un dictionnaire.
   Une réponse vide devient None ; les images sont conservées dans une liste
   de dictionnaires contenant leur chemin, leur texte alternatif et leur légende.
   La compétence et son niveau sont déduits du préfixe AC11, AC12 ou AC13.

2. Il vérifie les champs obligatoires, le numéro d'AC, la date, l'auto-évaluation
   et les images locales. Il faut fournir au moins une image ou un lien externe.

3. Il prépare les textes et les blocs HTML/Twig. Les blocs du lien et de
   l'appréciation sont omis lorsqu'ils ne sont pas renseignés.

4. Il lit le gabarit tools/templates/page_ac.twig.tpl en UTF-8, vérifie que ses
   marqueurs correspondent aux valeurs préparées, puis les remplace en une passe.
5. Il affiche un récapitulatif et demande confirmation avant de créer le fichier.

RÉSULTAT
Une fiche par AC est créée dans templates/portail/portfolio/, avec un nom dérivé
du numéro : AC11.03 devient ac11-03.html.twig. Le fichier existant n'est jamais
écrasé. Le script ne modifie ni la route du contrôleur ni l'index du portfolio :
ces deux mises à jour restent manuelles. Le lien externe n'est pas validé.

Les grandes phases sont détaillées dans les bandeaux plus bas. Le programme
principal, placé en fin de fichier, les appelle dans l'ordre.
"""

import html
import re  # Les chaînes brutes r"..." simplifient l'écriture des expressions régulières.
from datetime import datetime
from pathlib import Path


CHAMPS_OBLIGATOIRE = (
    "numero_ac",
    "intitule_ac",
    "ressource_sae",
    "type_preuve",
    "reference_document",
    "date_realisation",
    "contexte",
    "description_preuve",
    "auto_evaluation",
    "gibbs_situation",
    "gibbs_ressenti",
    "gibbs_evaluation",
    "gibbs_analyse",
    "gibbs_conclusion",
    "gibbs_plan_progression",
)

# Les préfixes des AC du portfolio de BUT 1 déterminent leur compétence et leur niveau.
COMPETENCES_PAR_PREFIXE_AC = {
    "AC11": {
        "competence": "Administrer les réseaux et l'Internet",
        "niveau_competence": "Assister l'administrateur du réseau",
    },
    "AC12": {
        "competence": "Connecter les entreprises et les usagers",
        "niveau_competence": "Découvrir les transmissions et la ToIP",
    },
    "AC13": {
        "competence": "Créer des outils et des applications informatiques pour les R&T",
        "niveau_competence": "S'intégrer dans un service informatique",
    },
}


# =============================================================================
# PHASE 1/5 — RÉCOLTER
# Poser les questions et stocker les réponses dans le dictionnaire de la fiche.
# =============================================================================
def demander_texte(question):
    """Lit une valeur sur une ligne et convertit une réponse vide en None."""
    # strip() enlève les espaces superflus ; une réponse vide devient None.
    valeur = input(question).strip()
    return valeur or None


def demander_texte_multiligne(question):
    """Lit un texte jusqu'à une ligne contenant uniquement un point."""
    print(question)
    print(
        "Saisis le texte sur plusieurs lignes, puis termine par un point seul. "
        "Appuie directement sur Entrée pour laisser vide."
    )

    premiere_ligne = input()
    if premiere_ligne == "":
        return None

    # Le point seul sert de marqueur de fin et n'est pas ajouté à la réponse.
    lignes = [premiere_ligne]
    while True:
        ligne = input()
        if ligne == ".":
            break
        lignes.append(ligne)

    texte = "\n".join(lignes).strip()
    return texte or None


def demander_auto_evaluation():
    """Convertit la réponse en entier ; la validation vérifiera l'intervalle."""
    while True:
        valeur = demander_texte(
            "Auto-évaluation : saisis un entier de 1 à 4 "
            "(1 = débutant, 4 = autonome) : "
        )
        if valeur is None:
            return None

        try:
            return int(valeur)
        except ValueError:
            print("Saisis un nombre entier, ou appuie sur Entrée pour laisser vide.")


def demander_preuves():
    """Collecte zéro ou plusieurs preuves locales dans l'ordre d'affichage."""
    # Chaque image est décrite par son chemin, son texte alternatif et sa légende.
    preuves = []

    while True:
        chemin = demander_texte(
            "Chemin relatif d'une image de preuve déjà présente dans public "
            "(ex. preuves\\ac11-03\\capture.png, sans écrire public\\ ; "
            "extensions acceptées : AVIF, GIF, JPEG, PNG, SVG, WebP). "
            "Appuie sur Entrée s'il n'y a pas d'autre image : "
        )
        if chemin is None:
            break

        texte_alternatif = demander_texte_multiligne(
            "Texte alternatif de cette image : décris son contenu de façon "
            "utile à une personne qui ne peut pas la voir, sans écrire "
            "« image de »."
        )
        legende = demander_texte_multiligne(
            "Légende visible sous cette image : indique brièvement ce qu'elle "
            "illustre ou démontre."
        )

        preuves.append({
            "chemin": chemin,
            "texte_alternatif": texte_alternatif,
            "legende": legende,
        })

    return preuves


def creer_fiche_vide():
    """Initialise toutes les clés de la fiche avant la saisie."""
    # Les champs facultatifs commencent à None ; la liste de preuves commence vide.
    return {
        "numero_ac": None,
        "competence": None,
        "niveau_competence": None,
        "intitule_ac": None,
        "ressource_sae": None,
        "type_preuve": None,
        "reference_document": None,
        "date_realisation": None,
        "contexte": None,
        "description_preuve": None,
        "preuves": [],
        "lien_externe": None,
        "auto_evaluation": None,
        "gibbs_situation": None,
        "gibbs_ressenti": None,
        "gibbs_evaluation": None,
        "gibbs_analyse": None,
        "gibbs_conclusion": None,
        "gibbs_plan_progression": None,
        "appreciation_enseignant": None,
    }


def recueillir_fiche():
    """Demande les valeurs et les range dans le dictionnaire de la fiche."""
    fiche = creer_fiche_vide()

    # Chaque réponse est rangée sous une clé définie ici, jamais saisie par l'utilisateur.
    fiche["numero_ac"] = demander_texte(
        "Numéro de l'AC, au format AC suivi de deux chiffres, d'un point "
        "et de deux chiffres (ex. AC11.03 ; préfixes reconnus : "
        "AC11, AC12, AC13) : "
    )
    if fiche["numero_ac"] is not None:
        correspondance = COMPETENCES_PAR_PREFIXE_AC.get(
            fiche["numero_ac"][:4]
        )
        if correspondance is not None:
            fiche["competence"] = correspondance["competence"]
            fiche["niveau_competence"] = correspondance["niveau_competence"]

    fiche["intitule_ac"] = demander_texte(
        "Intitulé officiel de l'apprentissage critique, sans répéter son numéro : "
    )
    fiche["ressource_sae"] = demander_texte(
        "Nom ou code de la ressource ou de la SAE pendant laquelle tu as travaillé "
        "cet AC (ex. R1.01b ou SAE1.03) : "
    )
    fiche["type_preuve"] = demander_texte(
        "Type de preuve présenté (ex. capture d'écran, schéma, extrait de code) : "
    )
    fiche["reference_document"] = demander_texte(
        "Titre ou référence permettant d'identifier le document "
        "(ex. Configuration Packet Tracer) : "
    )
    fiche["date_realisation"] = demander_texte(
        "Date de réalisation au format JJ/MM/AAAA "
        "(ex. 05/12/2026 ; utilise une date réelle du calendrier) : "
    )
    fiche["contexte"] = demander_texte_multiligne(
        "Contexte de réalisation : indique la ressource ou la SAE, la situation "
        "et la tâche qui t'a été demandée."
    )
    fiche["description_preuve"] = demander_texte_multiligne(
        "Description de la preuve : explique ce que montre le document et en quoi "
        "il démontre précisément l'AC. Pour chaque image, tu ajouteras ensuite "
        "un texte alternatif et une légende."
    )

    fiche["preuves"] = demander_preuves()
    fiche["lien_externe"] = demander_texte(
        "Lien externe facultatif vers un document trop volumineux pour être ajouté "
        "comme image (colle le lien tel qu'il devra être utilisé ; son format "
        "ne sera pas vérifié) : "
    )
    fiche["auto_evaluation"] = demander_auto_evaluation()

    fiche["gibbs_situation"] = demander_texte_multiligne(
        "Gibbs 1 - Situation d'apprentissage : décris objectivement le travail "
        "réalisé, le contexte et la tâche demandée pour cet AC."
    )
    fiche["gibbs_ressenti"] = demander_texte_multiligne(
        "Gibbs 2 - Ressenti : indique tes émotions, ta confiance et la difficulté "
        "ressentie avant et pendant le travail."
    )
    fiche["gibbs_evaluation"] = demander_texte_multiligne(
        "Gibbs 3 - Évaluation au regard de l'AC : précise ce qui a bien ou moins "
        "bien fonctionné, pourquoi, et quels attendus ou indicateurs de l'AC "
        "sont atteints."
    )
    fiche["gibbs_analyse"] = demander_texte_multiligne(
        "Gibbs 4 - Analyse : explique pourquoi le travail s'est déroulé ainsi, "
        "quels savoirs, méthodes et outils tu as mobilisés, et quels écarts "
        "restent avec le niveau attendu."
    )
    fiche["gibbs_conclusion"] = demander_texte_multiligne(
        "Gibbs 5 - Conclusion et transfert : indique ce que tu retiens, ce que "
        "tu ferais autrement et ce qui pourra être réutilisé dans une autre "
        "situation."
    )
    fiche["gibbs_plan_progression"] = demander_texte_multiligne(
        "Gibbs 6 - Plan de progression : décris des actions concrètes pour "
        "consolider ou approfondir cet AC, avec les ressources à utiliser et "
        "une échéance si possible."
    )
    fiche["appreciation_enseignant"] = demander_texte_multiligne(
        "Appréciation du professeur (facultative) : saisis le retour de "
        "l'enseignant sur cette preuve, ou appuie directement sur Entrée "
        "pour ne pas afficher ce bloc."
    )

    return fiche


# =============================================================================
# PHASE 2/5 — VÉRIFIER
# Contrôler les champs obligatoires, les formats et les fichiers de preuve.
# =============================================================================
def valider_fiche(fiche):
    """Vérifie la structure et les valeurs essentielles de la fiche."""
    erreurs = []

    # Les champs requis sont tous contrôlés pour afficher les erreurs en une fois.
    for clé in CHAMPS_OBLIGATOIRE:
        if fiche.get(clé) is None:
            erreurs.append("Champ obligatoire vide : " + clé)

    numero_ac = fiche.get("numero_ac")
    # r"..." est une chaîne brute : le \d de l'expression régulière reste un antislash + d.
    if numero_ac is not None and not re.fullmatch(
        r"AC\d{2}\.\d{2}", numero_ac
    ):
        erreurs.append("Format invalide pour numero_ac : attendu AC11.03")
    elif numero_ac is not None:
        if numero_ac[:4] not in COMPETENCES_PAR_PREFIXE_AC:
            erreurs.append(
                "Préfixe d'AC inconnu : aucune compétence ni aucun niveau "
                "n'est défini pour " + numero_ac[:4]
            )

    auto_evaluation = fiche.get("auto_evaluation")
    if (
        auto_evaluation is not None
        and (
            not isinstance(auto_evaluation, int)
            # En Python, bool est une sous-classe de int ; True ne doit pas compter comme 1.
            or isinstance(auto_evaluation, bool)
            or not 1 <= auto_evaluation <= 4
        )
    ):
        erreurs.append("auto_evaluation doit être un entier entre 1 et 4")

    date_realisation = fiche.get("date_realisation")
    if date_realisation is not None:
        # L'expression régulière vérifie la forme ; strptime rejette aussi les dates impossibles.
        if not re.fullmatch(
            r"(0[1-9]|[12]\d|3[01])/(0[1-9]|1[0-2])/\d{4}",
            date_realisation,
        ):
            erreurs.append(
                "Format invalide pour date_realisation : attendu JJ/MM/AAAA"
            )
        else:
            try:
                datetime.strptime(date_realisation, "%d/%m/%Y")
            except ValueError:
                erreurs.append("date_realisation n'est pas une date valide")

    preuves = fiche.get("preuves")
    if not isinstance(preuves, list):
        erreurs.append("preuves doit être une liste")
        preuves = []

    # Les chemins sont relatifs à public ; resolve() aide à refuser les sorties du dossier.
    racine_projet = Path(__file__).resolve().parent.parent
    dossier_public = racine_projet / "public"

    for index, preuve in enumerate(preuves, start=1):
        if not isinstance(preuve, dict):
            erreurs.append(f"Preuve {index} : doit être une ligne de dictionnaire")
            continue

        clés_preuve = {"chemin", "texte_alternatif", "legende"}
        if set(preuve) != clés_preuve:
            erreurs.append(
                f"Preuve {index} : les clés doivent être chemin, "
                "texte_alternatif et legende"
            )

        chemin = preuve.get("chemin")
        texte_alternatif = preuve.get("texte_alternatif")
        legende = preuve.get("legende")

        if chemin is None:
            erreurs.append(f"Preuve {index} : chemin vide")
        else:
            # resolve() permet de détecter les chemins qui sortiraient de public via "..".
            fichier_preuve = (dossier_public / chemin).resolve()
            if (
                fichier_preuve == dossier_public.resolve()
                or dossier_public.resolve() not in fichier_preuve.parents
            ):
                erreurs.append(
                    f"Preuve {index} : chemin en dehors du dossier public"
                )
                continue

            if not fichier_preuve.is_file():
                erreurs.append(
                    f"Preuve {index} : fichier introuvable dans public/{chemin}"
                )
            elif fichier_preuve.suffix.lower() not in {
                ".avif",
                ".gif",
                ".jpeg",
                ".jpg",
                ".png",
                ".svg",
                ".webp",
            }:
                erreurs.append(
                    f"Preuve {index} : le fichier doit être une image "
                    "(AVIF, GIF, JPEG, PNG, SVG ou WebP)"
                )

        if texte_alternatif is None:
            erreurs.append(f"Preuve {index} : texte_alternatif vide")
        if legende is None:
            erreurs.append(f"Preuve {index} : legende vide")

    if not preuves and fiche.get("lien_externe") is None:
        erreurs.append(
            "Au moins une preuve locale ou un lien externe est obligatoire"
        )

    return erreurs


# =============================================================================
# PHASE 3/5 — PRÉPARER
# Échapper les textes et construire les blocs HTML/Twig à insérer.
# =============================================================================
def echapper_texte_html(texte):
    """Échappe un texte HTML et empêche son interprétation comme balise Twig."""
    texte_echappe = html.escape(texte, quote=True)
    # Twig analyse le template avant que le navigateur ne décode les entités HTML.
    texte_echappe = texte_echappe.replace("{", "&#123;").replace("}", "&#125;")
    return texte_echappe.replace("\n", "<br>\n")


def echapper_chaine_twig(texte):
    """Échappe un chemin pour l'insérer dans une chaîne littérale Twig."""
    # Le chemin est entre apostrophes dans asset() ; on échappe ses antislashs et apostrophes.
    return "'" + texte.replace("\\", "\\\\").replace("'", "\\'") + "'"


def preparer_bloc_preuves(preuves):
    """Construit la galerie Twig des preuves locales, ou une chaîne vide."""
    if not preuves:
        return ""

    figures = []
    for preuve in preuves:
        # Twig attend des séparateurs / dans le chemin transmis à asset().
        chemin = preuve["chemin"].replace("\\", "/")
        chemin_twig = echapper_chaine_twig(chemin)
        source_image = "{{ asset(" + chemin_twig + ") }}"
        texte_alternatif = echapper_texte_html(preuve["texte_alternatif"])
        legende = echapper_texte_html(preuve["legende"])

        figures.append(
            '                <figure class="portfolio-proof-figure">\n'
            '                    <img class="portfolio-proof-image" '
            f'src="{source_image}" alt="{texte_alternatif}" loading="lazy">\n'
            f"                    <figcaption>{legende}</figcaption>\n"
            "                </figure>"
        )

    contenu = "\n".join(figures)
    return (
        '<div class="portfolio-proof-area mb-3">\n'
        '    <h3 class="h5">Document de preuve</h3>\n'
        '    <div class="portfolio-proof-gallery">\n'
        f"{contenu}\n"
        "    </div>\n"
        "</div>"
    )


def preparer_bloc_lien(lien):
    """Construit le bloc du lien externe, ou une chaîne vide s'il est absent."""
    if lien is None:
        return ""

    lien_echappe = echapper_texte_html(lien)
    return (
        '<div class="col-md-6">\n'
        '    <div class="portfolio-field">\n'
        '        <h3 class="h6">Lien externe si le fichier est volumineux</h3>\n'
        '        <div class="portfolio-fill-area">'
        f'<a href="{lien_echappe}" target="_blank" '
        f'rel="noopener noreferrer">Ouvrir le document</a></div>\n'
        "    </div>\n"
        "</div>"
    )


def preparer_bloc_appreciation(appreciation):
    """Construit le bloc d'appréciation, ou une chaîne vide s'il est absent."""
    if appreciation is None:
        return ""

    texte_echappe = echapper_texte_html(appreciation)
    return (
        '<div class="portfolio-field mt-3">\n'
        '    <h3 class="h6">Appréciation du professeur</h3>\n'
        f'    <div class="portfolio-fill-area">{texte_echappe}</div>\n'
        "</div>"
    )


def preparer_paragraphes_reflexifs(fiche):
    """Construit les six paragraphes Gibbs sans afficher leurs titres."""
    champs_gibbs = (
        "gibbs_situation",
        "gibbs_ressenti",
        "gibbs_evaluation",
        "gibbs_analyse",
        "gibbs_conclusion",
        "gibbs_plan_progression",
    )

    paragraphes = []
    for index, clé in enumerate(champs_gibbs):
        # Tous les paragraphes sauf le dernier gardent une marge inférieure.
        classe_marge = "mb-0" if index == len(champs_gibbs) - 1 else "mb-3"
        texte = echapper_texte_html(fiche[clé])
        paragraphes.append(
            f'<p class="{classe_marge}">{texte}</p>'
        )

    return "\n                ".join(paragraphes)


def preparer_remplacements(fiche):
    """Associe chaque marqueur du gabarit à son contenu échappé ou généré."""
    # Les noms des marqueurs doivent correspondre à ceux du fichier .tpl.
    remplacements = {
        "@@AC_NUMBER@@": echapper_texte_html(fiche["numero_ac"]),
        "@@COMPETENCY@@": echapper_texte_html(fiche["competence"]),
        "@@COMPETENCY_LEVEL@@": echapper_texte_html(
            fiche["niveau_competence"]
        ),
        "@@AC_TITLE@@": echapper_texte_html(fiche["intitule_ac"]),
        "@@RESOURCE@@": echapper_texte_html(fiche["ressource_sae"]),
        "@@PROOF_TYPE@@": echapper_texte_html(fiche["type_preuve"]),
        "@@DOCUMENT_REFERENCE@@": echapper_texte_html(
            fiche["reference_document"]
        ),
        "@@DATE@@": echapper_texte_html(fiche["date_realisation"]),
        "@@CONTEXT@@": echapper_texte_html(fiche["contexte"]),
        "@@PROOF_DESCRIPTION@@": echapper_texte_html(
            fiche["description_preuve"]
        ),
        "@@SELF_ASSESSMENT@@": str(fiche["auto_evaluation"]),
    }

    remplacements.update({
        "@@EVIDENCE_BLOCK@@": preparer_bloc_preuves(fiche["preuves"]),
        "@@EXTERNAL_LINK_BLOCK@@": preparer_bloc_lien(fiche["lien_externe"]),
        "@@TEACHER_APPRECIATION_BLOCK@@": preparer_bloc_appreciation(
            fiche["appreciation_enseignant"]
        ),
        "@@REFLECTION_PARAGRAPHS@@": preparer_paragraphes_reflexifs(fiche),
    })

    return remplacements


# =============================================================================
# PHASE 4/5 — REMPLIR LE GABARIT
# Remplacer chaque marqueur du fichier .tpl par son contenu préparé.
# =============================================================================
def remplir_gabarit(remplacements):
    """Lit le gabarit, vérifie ses marqueurs et les remplace en une passe."""
    chemin_gabarit = (
        Path(__file__).resolve().parent
        / "templates"
        / "page_ac.twig.tpl"
    )
    gabarit = chemin_gabarit.read_text(encoding="utf-8")

    motif_marqueur = re.compile(r"@@[A-Z_]+@@")
    marqueurs_gabarit = set(motif_marqueur.findall(gabarit))
    marqueurs_connus = set(remplacements)

    marqueurs_inconnus = marqueurs_gabarit - marqueurs_connus
    marqueurs_absents = marqueurs_connus - marqueurs_gabarit
    if marqueurs_inconnus or marqueurs_absents:
        details = []
        if marqueurs_inconnus:
            details.append(
                "marqueurs sans valeur : "
                + ", ".join(sorted(marqueurs_inconnus))
            )
        if marqueurs_absents:
            details.append(
                "valeurs sans marqueur dans le gabarit : "
                + ", ".join(sorted(marqueurs_absents))
            )
        raise ValueError("Incohérence du gabarit : " + "; ".join(details))

    # re.sub parcourt le gabarit original : les valeurs insérées ne sont pas retraitées.
    return motif_marqueur.sub(
        lambda correspondance: remplacements[correspondance.group(0)],
        gabarit,
    )


# =============================================================================
# PHASE 5/5 — CRÉER LE FICHIER
# Demander confirmation et enregistrer la fiche sans écraser un fichier existant.
# =============================================================================
def chemin_fichier_destination(numero_ac):
    """Construit le chemin de la fiche Twig à partir de son numéro d'AC."""
    identifiant_ac = numero_ac.lower().replace(".", "-")
    racine_projet = Path(__file__).resolve().parent.parent
    return (
        racine_projet
        / "templates"
        / "portail"
        / "portfolio"
        / f"{identifiant_ac}.html.twig"
    )


def confirmer_creation(fiche, destination):
    """Affiche un résumé et demande l'accord avant la création du fichier."""
    print("\nRécapitulatif de la fiche à créer")
    print("AC :", fiche["numero_ac"])
    print("Compétence déduite :", fiche["competence"])
    print("Niveau déduit :", fiche["niveau_competence"])
    print("Intitulé :", fiche["intitule_ac"])
    print("Ressource / SAE :", fiche["ressource_sae"])
    print("Date :", fiche["date_realisation"])
    print("Images de preuve :", len(fiche["preuves"]))
    print("Lien externe :", "oui" if fiche["lien_externe"] else "non")
    appreciation_presente = (
        "oui" if fiche["appreciation_enseignant"] else "non"
    )
    print("Appréciation du professeur :", appreciation_presente)
    print("Fichier cible :", destination)

    while True:
        reponse = input("Confirmer la création ? (oui/non) : ").strip().lower()
        if reponse in {"o", "oui"}:
            return True
        if reponse in {"n", "non", ""}:
            return False
        print("Réponds par oui ou non.")


def ecrire_fichier_twig(destination, contenu_twig):
    """Crée le fichier sans jamais remplacer une fiche qui existe déjà."""
    # Le mode x échoue si le chemin existe déjà ; contrairement à w, il n'écrase rien.
    with destination.open("x", encoding="utf-8", newline="\n") as fichier:
        fichier.write(contenu_twig)


# #############################################################################
# PROGRAMME PRINCIPAL — ENCHAÎNEMENT DES PHASES
# #############################################################################

# -----------------------------------------------------------------------------
# 1/5 — RÉCOLTER
# -----------------------------------------------------------------------------
fiche = recueillir_fiche()

# -----------------------------------------------------------------------------
# 2/5 — VÉRIFIER
# En cas d'erreur, arrêter le processus sans préparer ni écrire la fiche.
# -----------------------------------------------------------------------------
erreurs = valider_fiche(fiche)

if erreurs:
    print("\nLa fiche contient les erreurs suivantes :")
    for erreur in erreurs:
        print("- " + erreur)
else:
    print("\nLa fiche est valide.")

    # -------------------------------------------------------------------------
    # 3/5 — PRÉPARER
    # -------------------------------------------------------------------------
    remplacements = preparer_remplacements(fiche)

    # -------------------------------------------------------------------------
    # 4/5 — REMPLIR LE GABARIT
    # Le résultat reste en mémoire ; aucun fichier n'est encore écrit.
    # -------------------------------------------------------------------------
    contenu_twig = remplir_gabarit(remplacements)
    destination = chemin_fichier_destination(fiche["numero_ac"])

    # -------------------------------------------------------------------------
    # 5/5 — CRÉER LE FICHIER
    # Demander confirmation et créer uniquement si la destination est libre.
    # -------------------------------------------------------------------------
    if destination.exists():
        print(
            "\nCréation annulée : le fichier existe déjà et ne sera pas écrasé :",
            destination,
        )
    elif not confirmer_creation(fiche, destination):
        print("\nCréation annulée ; aucun fichier n'a été écrit.")
    else:
        try:
            ecrire_fichier_twig(destination, contenu_twig)
        except FileExistsError:
            print(
                "\nCréation annulée : le fichier existe déjà et ne sera pas écrasé :",
                destination,
            )
        else:
            print("\nFiche créée :", destination)