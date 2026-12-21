<<<<<<< HEAD
import pygame as py 
import sys


#IMAGE
ICON = py.image.load('ressources/icon.svg')

#COULEURS
BLANC = (255,255,255)
NOIR = (0,0,0)
MARRON = (139,69,19)
JAUNE = (255,255,0)
theme_BLEU_BANC = ((218,223,226),(139,160,171))
theme_MARRON_BEIGE = ((235,213,179),(179,136,100))


#TAILLE
HAUTEUR = 1000
LARGEUR = 1400
TAILLE_CASE = 100 

screen = py.display.set_mode((LARGEUR,HAUTEUR))
py.display.set_icon((ICON))
screen.fill(BLANC)

def dessiner_echiquier(screen):
    for ligne in range(1,9):
        for colonne in range(1,9):
            py.draw.rect(screen, 
            theme_MARRON_BEIGE[0] if (ligne + colonne) % 2 == 0 else theme_MARRON_BEIGE[1], (100*colonne, 100*ligne, TAILLE_CASE, TAILLE_CASE))
            
    py.display.flip()
jouer = True

while jouer:
    for event in py.event.get():
        if event.type == py.QUIT:
            py.quit()
            sys.exit()
    dessiner_echiquier(screen)

  

    py.display.update()

=======
import pygame as py 
import sys


#IMAGE
ICON = py.image.load('ressources/icon.svg')

#COULEURS
BLANC = (255,255,255)
NOIR = (0,0,0)
MARRON = (139,69,19)
JAUNE = (255,255,0)
theme_BLEU_BANC = ((218,223,226),(139,160,171))
theme_MARRON_BEIGE = ((235,213,179),(179,136,100))


#TAILLE
HAUTEUR = 1000
LARGEUR = 1400
TAILLE_CASE = 100 

screen = py.display.set_mode((LARGEUR,HAUTEUR))
py.display.set_icon((ICON))
screen.fill(BLANC)

def dessiner_echiquier(screen):
    for ligne in range(1,9):
        for colonne in range(1,9):
            py.draw.rect(screen, 
            theme_MARRON_BEIGE[0] if (ligne + colonne) % 2 == 0 else theme_MARRON_BEIGE[1], (100*colonne, 100*ligne, TAILLE_CASE, TAILLE_CASE))
            
    py.display.flip()
jouer = True

while jouer:
    for event in py.event.get():
        if event.type == py.QUIT:
            py.quit()
            sys.exit()
    dessiner_echiquier(screen)

  

    py.display.update()

>>>>>>> 4692d40 (test)
