import pygame as py
import sys

from board import position_initiale, coups_legaux, en_echec, jouer_coup,annuler_coup
from engine import meilleur_coup

# INITIALISATION
py.init()

# TAILLE
HAUTEUR = 1000
LARGEUR = 1400
TAILLE_CASE = 100
TAILLE_ECHIQUIER = TAILLE_CASE * 8

# POSITION DE L'ECHIQUIER (CENTRE)
DEPART_X = (LARGEUR - TAILLE_ECHIQUIER) // 2
DEPART_Y = (HAUTEUR - TAILLE_ECHIQUIER) // 2

# ORDINATEUR
COULEUR_IA = "b"      # l'ordinateur joue les noirs ("w" pour les blancs, None pour 2 joueurs)
PROFONDEUR_IA = 2     # 2 = rapide, 3 = plus fort mais plus lent

# IMAGE
ICON = py.image.load('ressources/icon.png')

# COULEURS
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)
MARRON = (139, 69, 19)
JAUNE = (255, 255, 0)

theme_BLEU_BANC = ((218, 223, 226), (139, 160, 171))
theme_MARRON_BEIGE = ((235, 213, 179), (179, 136, 100))

# FENETRE
scr = py.display.set_mode((LARGEUR, HAUTEUR))
py.display.set_caption("Chess Engine")
py.display.set_icon(ICON)

# POLICE (pour les messages : échec, mat, pat)
police = py.font.SysFont(None, 50)

# une image par pièce, chargée une seule fois
images = {}
for couleur in ["w", "b"]:
    for type_piece in ["P", "R", "N", "B", "Q", "K"]:
        nom = couleur + type_piece
        image = py.image.load(f"ressources/{nom}.png").convert_alpha()
        images[nom] = py.transform.smoothscale(image, (TAILLE_CASE, TAILLE_CASE))

board = position_initiale()


# DRAW CHESSBOARD
def dessiner_echiquier(fenetre):

    for ligne in range(8):
        for colonne in range(8):

            couleur = theme_BLEU_BANC[0] if (ligne + colonne) % 2 == 0 else theme_BLEU_BANC[1]

            x = DEPART_X + colonne * TAILLE_CASE
            y = DEPART_Y + ligne * TAILLE_CASE

            py.draw.rect(
                fenetre,
                couleur,
                (x, y, TAILLE_CASE, TAILLE_CASE)
            )


# DRAW PIECES
def dessiner_pieces(fenetre):

    for ligne in range(8):
        for colonne in range(8):

            piece = board[ligne][colonne]

            if piece is not None:

                x = DEPART_X + colonne * TAILLE_CASE
                y = DEPART_Y + ligne * TAILLE_CASE

                fenetre.blit(images[piece], (x, y))



def pixel_vers_case(x, y):
    """Convertit un clic (x, y) en (ligne, colonne), ou None hors plateau."""
    colonne = (x - DEPART_X) // TAILLE_CASE
    ligne = (y - DEPART_Y) // TAILLE_CASE
    if 0 <= ligne < 8 and 0 <= colonne < 8:
        return ligne, colonne
    return None



def dessiner_surbrillance(fenetre, case_selectionnee, coups_possibles):
    """Colore la case sélectionnée et marque les coups possibles."""
    if case_selectionnee is None:
        return

    # surface semi-transparente (le 4e nombre est la transparence)
    voile = py.Surface((TAILLE_CASE, TAILLE_CASE), py.SRCALPHA)
    voile.fill((255, 255, 0, 120))

    ligne, colonne = case_selectionnee
    fenetre.blit(voile, (DEPART_X + colonne * TAILLE_CASE,
                         DEPART_Y + ligne * TAILLE_CASE))

    for ligne, colonne in coups_possibles:
        centre = (DEPART_X + colonne * TAILLE_CASE + TAILLE_CASE // 2,
                  DEPART_Y + ligne * TAILLE_CASE + TAILLE_CASE // 2)
        py.draw.circle(fenetre, JAUNE, centre, 15)



def etat_partie(tour):
    """Renvoie (legaux, fin, message) pour le joueur dont c'est le tour."""
    legaux = coups_legaux(board, tour)
    if not legaux:
        if en_echec(board, tour):
            gagnant = "noirs" if tour == "w" else "blancs"
            return legaux, True, f"Echec et mat ! Les {gagnant} gagnent."
        return legaux, True, "Pat : match nul."
    if en_echec(board, tour):
        return legaux, False, "Echec !"
    return legaux, False, ""


# MAIN LOOP

def main():

    clock = py.time.Clock()
    jouer = True

    case_selectionnee = None
    coups_possibles = []
    historique_des_coups = []
    coups_annules = []
    tour = "w"
    legaux, fin, message = etat_partie(tour)

    while jouer:

        # EVENTS
        for event in py.event.get():

            if event.type == py.QUIT:
                jouer = False
            elif event.type == py.KEYDOWN and event.key == py.K_LEFT and historique_des_coups != []:
                coups_annules.append(historique_des_coups[-1])
                annuler_coup(board,historique_des_coups.pop())
                tour = "b" if tour == "w" else "w" 
                if tour == COULEUR_IA and historique_des_coups != []:
                    coups_annules.append(historique_des_coups[-1])
                    annuler_coup(board,historique_des_coups.pop())
                    tour = "b" if tour == "w" else "w"
                case_selectionnee = None
                coups_possibles = []
                legaux, fin, message = etat_partie(tour)
            elif event.type == py.KEYDOWN and event.key == py.K_RIGHT and coups_annules != []:
                info = coups_annules.pop()
                historique_des_coups.append(jouer_coup(board,info[0],info[1]))
                tour = "b" if tour == "w" else "w"
                if tour == COULEUR_IA and coups_annules != []:
                    info = coups_annules.pop()
                    historique_des_coups.append(jouer_coup(board,info[0],info[1]))
                    tour = "b" if tour == "w" else "w"
                case_selectionnee = None
                coups_possibles = []
                legaux, fin, message = etat_partie(tour)

            elif event.type == py.KEYDOWN and event.key == py.K_DOWN and historique_des_coups != []:
                while historique_des_coups != []:
                    coups_annules.append(historique_des_coups[-1])
                    annuler_coup(board,historique_des_coups.pop())
                    tour = "b" if tour == "w" else "w"
                case_selectionnee = None
                coups_possibles = []
                legaux, fin, message = etat_partie(tour)

            elif event.type == py.KEYDOWN and event.key == py.K_UP and coups_annules != []:
                while coups_annules != []:
                    info = coups_annules.pop()
                    historique_des_coups.append(jouer_coup(board,info[0],info[1]))
                    tour = "b" if tour == "w" else "w"
                case_selectionnee = None
                coups_possibles = []
                legaux, fin, message = etat_partie(tour)

            elif (event.type == py.MOUSEBUTTONDOWN and event.button == 1
                  and not fin and tour != COULEUR_IA):
                case = pixel_vers_case(*event.pos)

                if case is not None:
                    ligne, colonne = case

                    if case in coups_possibles:
                        historique_des_coups.append(jouer_coup(board,case_selectionnee,case))
                        coups_annules = []
                        tour = "b" if tour == "w" else "w"
                        case_selectionnee = None
                        coups_possibles = []
                        legaux, fin, message = etat_partie(tour)

                    elif board[ligne][colonne] is not None and board[ligne][colonne][0] == tour:
                        case_selectionnee = case
                        coups_possibles = [a for d, a in legaux if d == case]

                    else:
                        case_selectionnee = None
                        coups_possibles = []

        # DRAW
        scr.fill(BLANC)

        dessiner_echiquier(scr)
        dessiner_surbrillance(scr, case_selectionnee, coups_possibles)
        dessiner_pieces(scr)
        if message:
            scr.blit(police.render(message, True, NOIR), (DEPART_X, 30))

        # UPDATE DISPLAY
        py.display.flip()

        # TOUR DE L'ORDINATEUR (après l'affichage, pour voir le coup du joueur)
        if jouer and not fin and tour == COULEUR_IA:
            scr.blit(police.render("L'ordinateur réfléchit...", True, NOIR),
                     (DEPART_X, 950))
            py.display.flip()

            depart, arrivee = meilleur_coup(board, tour, PROFONDEUR_IA)
            historique_des_coups.append(jouer_coup(board, depart, arrivee))
            tour = "b" if tour == "w" else "w"
            legaux, fin, message = etat_partie(tour)

        # FPS
        clock.tick(60)

    py.quit()
    sys.exit()


if __name__ == "__main__":
    main()