<<<<<<< HEAD

import pygame as py
import sys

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


# CHESS PIECE CLASS
class Chesspieces:
    def __init__(self, color, categorie, image):
        self.color = color
        self.categorie = categorie
        self.image = py.image.load(image).convert_alpha()
        self.image = py.transform.scale(
            self.image, (TAILLE_CASE, TAILLE_CASE)
        )
        self.has_moved = False


# BOARD
board = [[None for _ in range(8)] for _ in range(8)]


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

                fenetre.blit(piece.image, (x, y))


# MAIN LOOP
def main():

    clock = py.time.Clock()
    jouer = True

    while jouer:

        # EVENTS
        for event in py.event.get():

            if event.type == py.QUIT:
                jouer = False

        # DRAW
        scr.fill(BLANC)

        dessiner_echiquier(scr)
        dessiner_pieces(scr)

        # UPDATE DISPLAY
        py.display.flip()

        # FPS
        clock.tick(60)

    py.quit()
    sys.exit()


if __name__ == "__main__":
    main()
=======

import pygame as py
import sys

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


# CHESS PIECE CLASS
class Chesspieces:
    def __init__(self, color, categorie, image):
        self.color = color
        self.categorie = categorie
        self.image = py.image.load(image).convert_alpha()
        self.image = py.transform.scale(
            self.image, (TAILLE_CASE, TAILLE_CASE)
        )
        self.has_moved = False


# BOARD
board = [[None for _ in range(8)] for _ in range(8)]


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

                fenetre.blit(piece.image, (x, y))


# MAIN LOOP
def main():

    clock = py.time.Clock()
    jouer = True

    while jouer:

        # EVENTS
        for event in py.event.get():

            if event.type == py.QUIT:
                jouer = False

        # DRAW
        scr.fill(BLANC)

        dessiner_echiquier(scr)
        dessiner_pieces(scr)

        # UPDATE DISPLAY
        py.display.flip()

        # FPS
        clock.tick(60)

    py.quit()
    sys.exit()


if __name__ == "__main__":
    main()
>>>>>>> 4692d40 (test)
