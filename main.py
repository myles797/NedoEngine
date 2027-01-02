
import pygame as py
import sys

from board import (
    position_initiale,
    coups_legaux,
    en_echec,
    jouer_coup,
    annuler_coup,
    rejouer_coup
)
from engine import meilleur_coup, evaluer


# ==================================================
# INITIALISATION
# ==================================================

py.init()

# TAILLE
HAUTEUR = 1000
LARGEUR = 1400
TAILLE_CASE = 100
TAILLE_ECHIQUIER = TAILLE_CASE * 8

# POSITION DE L'ECHIQUIER
DEPART_X = (LARGEUR - TAILLE_ECHIQUIER) // 2
DEPART_Y = (HAUTEUR - TAILLE_ECHIQUIER) // 2

# ORDINATEUR
COULEUR_IA = "b"       # "w" pour blancs, "b" pour noirs, None pour 2 joueurs
PROFONDEUR_IA = 2

# COULEURS
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)

# Couleurs de sélection et de déplacement
BLEU_SELECTION = (56, 189, 248, 105)
BLEU_DEPLACEMENT = (15, 118, 110)

theme_BLEU_BANC = ((218, 223, 226), (139, 160, 171))
theme_MARRON_BEIGE = ((235, 213, 179), (179, 136, 100))

# FENETRE
scr = py.display.set_mode((LARGEUR, HAUTEUR))
py.display.set_caption("Chess Engine")

# IMAGE
ICON = py.image.load("ressources/icon.png").convert_alpha()
py.display.set_icon(ICON)

# POLICE
police = py.font.SysFont(None, 50)
petite_police = py.font.SysFont(None, 30)

# ==================================================
# PANNEAU LATERAL
# ==================================================

COULEUR_PANNEAU = (30, 41, 59)
COULEUR_BOUTON = (51, 65, 85)
COULEUR_BOUTON_SURVOL = (56, 189, 248)
COULEUR_TEXTE = (241, 245, 249)

# Position des boutons
BOUTON_ANNULER = py.Rect(1175, 850, 90, 45)
BOUTON_REFAIRE = py.Rect(1275, 850, 90, 45)
BOUTON_NOUVELLE_PARTIE = py.Rect(1175, 910, 190, 45)

police_historique = py.font.SysFont("arial", 22)
police_panneau = py.font.SysFont("arial", 30, bold=True)

# ==================================================
# CHARGEMENT DES PIECES
# ==================================================

images = {}

for couleur in ["w", "b"]:
    for type_piece in ["P", "R", "N", "B", "Q", "K"]:

        nom = couleur + type_piece

        image = py.image.load(
            f"ressources/{nom}.png"
        ).convert_alpha()

        images[nom] = py.transform.smoothscale(
            image,
            (TAILLE_CASE, TAILLE_CASE)
        )


# ==================================================
# PLATEAU ET VARIABLES
# ==================================================

board = position_initiale()


# ==================================================
# FONCTIONS GRAPHIQUES
# ==================================================

def dessiner_echiquier(fenetre):

    for ligne in range(8):
        for colonne in range(8):

            couleur = (
                theme_BLEU_BANC[0]
                if (ligne + colonne) % 2 == 0
                else theme_BLEU_BANC[1]
            )

            x = DEPART_X + colonne * TAILLE_CASE
            y = DEPART_Y + ligne * TAILLE_CASE

            py.draw.rect(
                fenetre,
                couleur,
                (x, y, TAILLE_CASE, TAILLE_CASE)
            )


def dessiner_pieces(fenetre):

    for ligne in range(8):
        for colonne in range(8):

            piece = board[ligne][colonne]

            if piece is not None:

                x = DEPART_X + colonne * TAILLE_CASE
                y = DEPART_Y + ligne * TAILLE_CASE

                fenetre.blit(images[piece], (x, y))


def pixel_vers_case(x, y):
    """Convertit un clic en coordonnées de case."""

    if not (
        DEPART_X <= x < DEPART_X + TAILLE_ECHIQUIER
        and DEPART_Y <= y < DEPART_Y + TAILLE_ECHIQUIER
    ):
        return None

    colonne = (x - DEPART_X) // TAILLE_CASE
    ligne = (y - DEPART_Y) // TAILLE_CASE

    return ligne, colonne


def dessiner_surbrillance(fenetre, case_selectionnee, coups_possibles):
    """Affiche la case sélectionnée et les coups possibles."""

    if case_selectionnee is None:
        return

    voile = py.Surface(
        (TAILLE_CASE, TAILLE_CASE),
        py.SRCALPHA
    )

    voile.fill(BLEU_SELECTION)

    ligne, colonne = case_selectionnee

    fenetre.blit(
        voile,
        (
            DEPART_X + colonne * TAILLE_CASE,
            DEPART_Y + ligne * TAILLE_CASE
        )
    )

    # Affichage des destinations possibles
    for ligne, colonne in coups_possibles:

        centre = (
            DEPART_X + colonne * TAILLE_CASE + TAILLE_CASE // 2,
            DEPART_Y + ligne * TAILLE_CASE + TAILLE_CASE // 2
        )

        py.draw.circle(
            fenetre,
            BLEU_DEPLACEMENT,
            centre,
            13
        )


def dessiner_evaluation(fenetre):
    """Affiche l'évaluation de la position sous forme de barre verticale."""

    # Evaluation du point de vue des blancs
    score = evaluer(board, "w")

    # Conversion des centipions en pions
    score_pions = score / 100

    # Transformation du score en proportion de blanc
    proportion_blancs = 0.5 + score / 4000

    # Limitation pour éviter une barre complètement vide
    proportion_blancs = max(0.05, min(0.95, proportion_blancs))

    # Dimensions de la barre
    largeur = 30
    hauteur = TAILLE_ECHIQUIER

    x = DEPART_X + TAILLE_ECHIQUIER + 35
    y = DEPART_Y

    # Fond noir
    py.draw.rect(
        fenetre,
        (30, 41, 59),
        (x, y, largeur, hauteur)
    )

    # Partie blanche de la barre
    hauteur_blancs = int(hauteur * proportion_blancs)

    py.draw.rect(
        fenetre,
        (235, 235, 235),
        (
            x,
            y + hauteur - hauteur_blancs,
            largeur,
            hauteur_blancs
        )
    )

    # Contour de la barre
    py.draw.rect(
        fenetre,
        (30, 41, 59),
        (x, y, largeur, hauteur),
        2
    )

    # Affichage du score
    texte_score = petite_police.render(
        f"{score_pions:+.1f}",
        True,
        (30, 41, 59)
    )

    fenetre.blit(
        texte_score,
        texte_score.get_rect(
            center=(x + largeur // 2, y - 25)
        )
    )

PIECES_PROMOTION = ["Q", "R", "B", "N"]



def cases_promotion(arrivee):
    """Renvoie les 4 cases (rectangle, lettre) proposées pour la promotion.
    Elles partent de la case d'arrivée et descendent (blancs) ou montent (noirs)."""

    ligne, colonne = arrivee
    sens = 1 if ligne == 0 else -1

    x = DEPART_X + colonne * TAILLE_CASE
    y = DEPART_Y + ligne * TAILLE_CASE

    return [
        (py.Rect(x, y + i * sens * TAILLE_CASE, TAILLE_CASE, TAILLE_CASE), lettre)
        for i, lettre in enumerate(PIECES_PROMOTION)
    ]



def dessiner_promotion(fenetre, arrivee, couleur):
    """Affiche les 4 pièces de promotion, par-dessus le plateau."""

    for rectangle, lettre in cases_promotion(arrivee):

        py.draw.rect(fenetre, BLANC, rectangle)
        py.draw.rect(fenetre, COULEUR_BOUTON_SURVOL, rectangle, 3)

        fenetre.blit(images[couleur + lettre], rectangle)


def dessiner_message(fenetre, message):

    if message:

        texte = police.render(message, True, NOIR)

        fenetre.blit(
            texte,
            (DEPART_X, 30)
        )


def dessiner_panneau(fenetre, historique, annules, tour, fin):
    """Dessine le panneau latéral et l'historique des coups."""

    # Fond du panneau
    panneau = py.Rect(1160, 70, 230, 900)

    py.draw.rect(
        fenetre,
        COULEUR_PANNEAU,
        panneau,
        border_radius=14
    )

    # Titre
    titre = police_panneau.render(
        "NyxEngine",
        True,
        COULEUR_TEXTE
    )

    fenetre.blit(titre, (1180, 100))

    # Ligne de séparation
    py.draw.line(
        fenetre,
        (71, 85, 105),
        (1180, 150),
        (1370, 150),
        2
    )

    # Etat de la partie
    if fin:
        texte_tour = "Partie terminee"
    elif tour == "w":
        texte_tour = "Aux blancs de jouer"
    else:
        texte_tour = "Aux noirs de jouer"

    texte = police_historique.render(
        texte_tour,
        True,
        (56, 189, 248)
    )

    fenetre.blit(texte, (1180, 175))

    # Historique
    texte = police_historique.render(
        "HISTORIQUE",
        True,
        COULEUR_TEXTE
    )

    fenetre.blit(texte, (1180, 235))

    # Notation des coups
    colonnes = "abcdefgh"

    lettres = {
        "N": "C",
        "B": "F",
        "R": "T",
        "Q": "D",
        "K": "R"
    }

    def notation_coup(info):

        depart = info[0]
        arrivee = info[1]
        piece = info[2]
        capturee = info[3]

        # Coordonnées de départ et d'arrivée
        debut = colonnes[depart[1]] + str(8 - depart[0])
        fin_coup = colonnes[arrivee[1]] + str(8 - arrivee[0])

        # Les pions n'ont pas de lettre
        symbole = "" if piece[1] == "P" else lettres[piece[1]]

        # Capture ou déplacement simple
        separateur = "x" if capturee is not None else ""

        texte = symbole + debut + separateur + fin_coup

        # Promotion : on écrit la pièce choisie (ex. e8=C)
        if info[4] is not None and info[4][0] == "promotion":
            texte += "=" + lettres[info[4][1]]

        return texte

    # Affichage des coups
    hauteur_ligne = 38
    premier = max(0, ((len(historique) - 1) // 2 - 13) * 2)

    for i in range(premier, len(historique), 2):

        numero = i // 2 + 1
        y = 280 + ((i - premier) // 2) * hauteur_ligne

        # Fond alterné
        if numero % 2 == 0:
            py.draw.rect(
                fenetre,
                (41, 54, 72),
                (1175, y - 3, 200, hauteur_ligne),
                border_radius=5
            )

        # Numéro du tour
        numero_texte = police_historique.render(
            str(numero) + ".",
            True,
            (148, 163, 184)
        )

        fenetre.blit(numero_texte, (1182, y))

        # Coup des blancs
        coup_blanc = police_historique.render(
            notation_coup(historique[i]),
            True,
            (245, 245, 245)
        )

        fenetre.blit(coup_blanc, (1220, y))

        # Coup des noirs
        if i + 1 < len(historique):

            coup_noir = police_historique.render(
                notation_coup(historique[i + 1]),
                True,
                (148, 163, 184)
            )

            fenetre.blit(coup_noir, (1300, y))

    # Boutons
    souris = py.mouse.get_pos()

    boutons = [
        (BOUTON_ANNULER, "Annuler", bool(historique)),
        (BOUTON_REFAIRE, "Refaire", bool(annules)),
        (BOUTON_NOUVELLE_PARTIE, "Nouvelle partie", True)
    ]

    for rectangle, texte, actif in boutons:

        if not actif:
            couleur = (45, 55, 70)
        elif rectangle.collidepoint(souris):
            couleur = COULEUR_BOUTON_SURVOL
        else:
            couleur = COULEUR_BOUTON

        py.draw.rect(
            fenetre,
            couleur,
            rectangle,
            border_radius=8
        )

        couleur_texte = (
            (30, 41, 59)
            if actif and rectangle.collidepoint(souris)
            else (120, 135, 150)
            if not actif
            else COULEUR_TEXTE
        )

        rendu = police_historique.render(
            texte,
            True,
            couleur_texte
        )

        fenetre.blit(
            rendu,
            rendu.get_rect(center=rectangle.center)
        )


def dessiner_interface(
    fenetre,
    case_selectionnee,
    coups_possibles,
    message,
    historique,
    annules,
    tour,
    fin
):

    fenetre.fill(BLANC)

    dessiner_echiquier(fenetre)

    dessiner_surbrillance(
        fenetre,
        case_selectionnee,
        coups_possibles
    )

    dessiner_pieces(fenetre)

    # Garde ici ton appel à la barre d'évaluation
    dessiner_evaluation(fenetre)

    dessiner_message(fenetre, message)

    dessiner_panneau(
        fenetre,
        historique,
        annules,
        tour,
        fin
    )


# ==================================================
# GESTION DE LA PARTIE
# ==================================================

def etat_partie(tour):
    """Renvoie les coups légaux, la fin de partie et le message."""

    legaux = coups_legaux(board, tour)

    if not legaux:

        if en_echec(board, tour):

            gagnant = "noirs" if tour == "w" else "blancs"

            return (
                legaux,
                True,
                f"Echec et mat ! Les {gagnant} gagnent."
            )

        return legaux, True, "Pat : match nul."

    if en_echec(board, tour):

        return legaux, False, "Echec !"

    return legaux, False, ""



def est_promotion(depart, arrivee):
    """Vrai si le coup fait arriver un pion sur la dernière rangée."""

    piece = board[depart[0]][depart[1]]

    return piece[1] == "P" and arrivee[0] in (0, 7)


def changer_tour(tour):
    """Passe au joueur suivant."""

    return "b" if tour == "w" else "w"


def jouer_coup_ia(tour, historique):
    """Calcule et joue le coup de l'ordinateur."""

    coup = meilleur_coup(
        board,
        tour,
        PROFONDEUR_IA
    )

    # Aucun coup disponible
    if coup is None:
        return tour

    depart, arrivee = coup

    historique.append(
        jouer_coup(board, depart, arrivee)
    )

    return changer_tour(tour)


# ==================================================
# ANNULATION ET RETABLISSEMENT
# ==================================================

def annuler_dernier_coup(historique, annules, tour):

    if not historique:
        return tour

    # Annule le dernier coup
    info = historique.pop()

    annules.append(info)

    annuler_coup(board, info)

    tour = changer_tour(tour)

    # Si c'est maintenant le tour de l'IA,
    # on annule également le coup précédent du joueur.
    if COULEUR_IA is not None and tour == COULEUR_IA:

        if historique:

            info = historique.pop()

            annules.append(info)

            annuler_coup(board, info)

            tour = changer_tour(tour)

    return tour


def retablir_dernier_coup(historique, annules, tour):

    if not annules:
        return tour

    # Rejoue le coup annulé le plus récent
    info = annules.pop()

    historique.append(
        rejouer_coup(board, info)
    )

    tour = changer_tour(tour)

    # Si l'IA doit jouer, on restaure aussi son ancien coup
    if COULEUR_IA is not None and tour == COULEUR_IA:

        if annules:

            info = annules.pop()

            historique.append(
                rejouer_coup(board, info)
            )

            tour = changer_tour(tour)

    return tour


# ==================================================
# PROGRAMME PRINCIPAL
# ==================================================


def main():

    clock = py.time.Clock()

    jouer = True

    # SELECTION
    case_selectionnee = None
    coups_possibles = []

    # HISTORIQUE
    historique_des_coups = []
    coups_annules = []

    # PROMOTION : coup dont la pièce reste à choisir
    promotion_en_attente = None

    # TOUR
    tour = "w"

    legaux, fin, message = etat_partie(tour)

    while jouer:

        # ==========================================
        # EVENEMENTS
        # ==========================================

        for event in py.event.get():

            if event.type == py.QUIT:
                jouer = False

            # --------------------------------------
            # CHOIX DE LA PIECE DE PROMOTION
            # --------------------------------------

            elif promotion_en_attente is not None:

                if event.type == py.MOUSEBUTTONDOWN and event.button == 1:

                    depart, arrivee = promotion_en_attente

                    # Pièce cliquée (None si le clic est hors des choix : annulation)
                    choix = None

                    for rectangle, lettre in cases_promotion(arrivee):
                        if rectangle.collidepoint(event.pos):
                            choix = lettre

                    promotion_en_attente = None

                    if choix is not None:

                        historique_des_coups.append(
                            jouer_coup(board, depart, arrivee, choix)
                        )

                        # Nouvelle branche de l'historique
                        coups_annules.clear()

                        tour = changer_tour(tour)

                    legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # BOUTON ANNULER
            # --------------------------------------

            elif (
                event.type == py.MOUSEBUTTONDOWN
                and event.button == 1
                and BOUTON_ANNULER.collidepoint(event.pos)
            ):

                if historique_des_coups:

                    tour = annuler_dernier_coup(
                        historique_des_coups,
                        coups_annules,
                        tour
                    )

                    case_selectionnee = None
                    coups_possibles = []

                    legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # BOUTON REFAIRE
            # --------------------------------------

            elif (
                event.type == py.MOUSEBUTTONDOWN
                and event.button == 1
                and BOUTON_REFAIRE.collidepoint(event.pos)
            ):

                if coups_annules:

                    tour = retablir_dernier_coup(
                        historique_des_coups,
                        coups_annules,
                        tour
                    )

                    case_selectionnee = None
                    coups_possibles = []

                    legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # NOUVELLE PARTIE
            # --------------------------------------

            elif (
                event.type == py.MOUSEBUTTONDOWN
                and event.button == 1
                and BOUTON_NOUVELLE_PARTIE.collidepoint(event.pos)
            ):

                board[:] = position_initiale()

                historique_des_coups.clear()
                coups_annules.clear()

                tour = "w"

                case_selectionnee = None
                coups_possibles = []

                legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # ANNULER UN COUP : FLECHE GAUCHE
            # --------------------------------------

            elif (
                event.type == py.KEYDOWN
                and event.key == py.K_LEFT
                and historique_des_coups
            ):

                tour = annuler_dernier_coup(
                    historique_des_coups,
                    coups_annules,
                    tour
                )

                case_selectionnee = None
                coups_possibles = []

                legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # RETABLIR UN COUP : FLECHE DROITE
            # --------------------------------------

            elif (
                event.type == py.KEYDOWN
                and event.key == py.K_RIGHT
                and coups_annules
            ):

                tour = retablir_dernier_coup(
                    historique_des_coups,
                    coups_annules,
                    tour
                )

                case_selectionnee = None
                coups_possibles = []

                legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # ANNULER TOUT : FLECHE BAS
            # --------------------------------------

            elif (
                event.type == py.KEYDOWN
                and event.key == py.K_DOWN
            ):

                while historique_des_coups:

                    info = historique_des_coups.pop()

                    coups_annules.append(info)

                    annuler_coup(board, info)

                    tour = changer_tour(tour)

                case_selectionnee = None
                coups_possibles = []

                legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # RETABLIR TOUT : FLECHE HAUT
            # --------------------------------------

            elif (
                event.type == py.KEYDOWN
                and event.key == py.K_UP
            ):

                while coups_annules:

                    info = coups_annules.pop()

                    historique_des_coups.append(
                        rejouer_coup(board, info)
                    )

                    tour = changer_tour(tour)

                case_selectionnee = None
                coups_possibles = []

                legaux, fin, message = etat_partie(tour)

            # --------------------------------------
            # CLIC SUR L'ECHIQUIER
            # --------------------------------------

            elif (
                event.type == py.MOUSEBUTTONDOWN
                and event.button == 1
                and not fin
                and tour != COULEUR_IA
            ):

                case = pixel_vers_case(*event.pos)

                if case is not None:

                    ligne, colonne = case

                    # JOUER UN COUP
                    if case in coups_possibles and est_promotion(case_selectionnee, case):

                        # Le joueur choisira la pièce au tour de boucle suivant
                        promotion_en_attente = (case_selectionnee, case)
                        message = "Choisis la pièce de promotion"

                        case_selectionnee = None
                        coups_possibles = []

                    elif case in coups_possibles:

                        historique_des_coups.append(
                            jouer_coup(
                                board,
                                case_selectionnee,
                                case
                            )
                        )

                        # Nouvelle branche de l'historique
                        coups_annules.clear()

                        tour = changer_tour(tour)

                        case_selectionnee = None
                        coups_possibles = []

                        legaux, fin, message = etat_partie(tour)

                    # SELECTIONNER UNE PIECE
                    elif (
                        board[ligne][colonne] is not None
                        and board[ligne][colonne][0] == tour
                    ):

                        case_selectionnee = case

                        coups_possibles = [
                            arrivee
                            for depart, arrivee in legaux
                            if depart == case
                        ]

                    # DESELECTIONNER
                    else:

                        case_selectionnee = None
                        coups_possibles = []

        # ==========================================
        # AFFICHAGE
        # ==========================================

        dessiner_interface(
            scr,
            case_selectionnee,
            coups_possibles,
            message,
            historique_des_coups,
            coups_annules,
            tour,
            fin
        )

        # Choix de la pièce de promotion
        if promotion_en_attente is not None:
            dessiner_promotion(scr, promotion_en_attente[1], tour)

        # Affichage du message de réflexion
        if not fin and tour == COULEUR_IA:

            texte = petite_police.render(
                "L'ordinateur reflechit...",
                True,
                NOIR
            )

            scr.blit(
                texte,
                (DEPART_X, 950)
            )

        py.display.flip()

        # ==========================================
        # TOUR DE L'IA
        # ==========================================

        if jouer and not fin and tour == COULEUR_IA:

            tour = jouer_coup_ia(
                tour,
                historique_des_coups
            )

            legaux, fin, message = etat_partie(tour)

        # ==========================================
        # FPS
        # ==========================================

        clock.tick(60)

    py.quit()
    sys.exit()



# ==================================================
# LANCEMENT
# ==================================================

if __name__ == "__main__":
    main()