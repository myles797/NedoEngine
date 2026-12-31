
import pygame as py
import sys

from board import (
    position_initiale,
    coups_legaux,
    en_echec,
    jouer_coup,
    annuler_coup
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

def dessiner_message(fenetre, message):

    if message:

        texte = police.render(message, True, NOIR)

        fenetre.blit(
            texte,
            (DEPART_X, 30)
        )


def dessiner_interface(fenetre, case_selectionnee, coups_possibles, message):

    fenetre.fill(BLANC)

    dessiner_echiquier(fenetre)

    dessiner_surbrillance(
        fenetre,
        case_selectionnee,
        coups_possibles
    )

    dessiner_pieces(fenetre)

    dessiner_evaluation(fenetre)

    dessiner_message(fenetre, message)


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
        jouer_coup(board, info[0], info[1])
    )

    tour = changer_tour(tour)

    # Si l'IA doit jouer, on restaure aussi son ancien coup
    if COULEUR_IA is not None and tour == COULEUR_IA:

        if annules:

            info = annules.pop()

            historique.append(
                jouer_coup(board, info[0], info[1])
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
            # ANNULER UN COUP : FLECHE GAUCHE
            # --------------------------------------

            elif (
                event.type == py.KEYDOWN
                and event.key == py.K_LEFT
                and not fin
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
                and not fin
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
                and not fin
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
                and not fin
            ):

                while coups_annules:

                    info = coups_annules.pop()

                    historique_des_coups.append(
                        jouer_coup(board, info[0], info[1])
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
                    if case in coups_possibles:

                        historique_des_coups.append(
                            jouer_coup(
                                board,
                                case_selectionnee,
                                case
                            )
                        )

                        # Nouvelle branche de l'historique
                        coups_annules = []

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
            message
        )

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