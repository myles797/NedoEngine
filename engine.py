import time

from board import (position_initiale, coups_legaux, en_echec,
                   jouer_coup, annuler_coup)

# Valeur des pièces en "centipions" (100 = un pion)
VALEURS = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 0}

MAT = 100000        # score d'un mat (très supérieur à tout avantage matériel)
INFINI = 10 ** 9


<<<<<<< HEAD
# Source : Claude (IA), 21/12/2026
def evaluer(board, couleur):
    """Score de la position du point de vue de `couleur` (positif = avantage)."""
    score = 0
    for ligne in range(8):
        for colonne in range(8):
            piece = board[ligne][colonne]
            if piece is None:
                continue

=======

def evaluer(board, couleur):
    """Score de la position du point de vue de `couleur` (positif = avantage)."""
    score = 0
    for ligne in range(8):
        for colonne in range(8):
            piece = board[ligne][colonne]
            if piece is None:
                continue

>>>>>>> ebec120e1f27b4b941424281c51ebae534fcd58d
            valeur = VALEURS[piece[1]]

            # petit bonus pour les pions avancés et les pièces centralisées
            if piece[1] == "P":
                avance = (6 - ligne) if piece[0] == "w" else (ligne - 1)
                valeur += avance * 5
            elif piece[1] in ("N", "B"):
                distance_centre = max(abs(ligne - 3.5), abs(colonne - 3.5))
                valeur += int((3.5 - distance_centre) * 8)

            score += valeur if piece[0] == couleur else -valeur
    return score


<<<<<<< HEAD
# Source : Claude (IA), 21/12/2026
def trier_coups(board, coups):
    """Met les captures en premier (plus on capture gros, mieux c'est).
    Un bon ordre fait couper beaucoup plus de branches à l'alpha-bêta."""
    def priorite(coup):
        cible = board[coup[1][0]][coup[1][1]]
        return VALEURS[cible[1]] if cible is not None else 0
    return sorted(coups, key=priorite, reverse=True)


# Source : Claude (IA), 21/12/2026
def negamax(board, couleur, profondeur, alpha, beta):
    """Meilleur score que `couleur` peut garantir, avec élagage alpha-bêta.

    Idée du negamax : le score d'un joueur est l'opposé de celui de l'autre,
    donc une seule fonction suffit pour les blancs et les noirs.
    """
    legaux = coups_legaux(board, couleur)

    if not legaux:
        if en_echec(board, couleur):
            # mat ; "+ profondeur" : un mat rapide vaut plus qu'un mat lointain
            return -(MAT + profondeur)
        return 0                      # pat : nulle

    if profondeur == 0:
        return evaluer(board, couleur)

=======

def trier_coups(board, coups):
    """Met les captures en premier (plus on capture gros, mieux c'est).
    Un bon ordre fait couper beaucoup plus de branches à l'alpha-bêta."""
    def priorite(coup):
        cible = board[coup[1][0]][coup[1][1]]
        return VALEURS[cible[1]] if cible is not None else 0
    return sorted(coups, key=priorite, reverse=True)



def negamax(board, couleur, profondeur, alpha, beta):
    """Meilleur score que `couleur` peut garantir, avec élagage alpha-bêta.

    Idée du negamax : le score d'un joueur est l'opposé de celui de l'autre,
    donc une seule fonction suffit pour les blancs et les noirs.
    """
    legaux = coups_legaux(board, couleur)

    if not legaux:
        if en_echec(board, couleur):
            # mat ; "+ profondeur" : un mat rapide vaut plus qu'un mat lointain
            return -(MAT + profondeur)
        return 0                      # pat : nulle

    if profondeur == 0:
        return evaluer(board, couleur)

>>>>>>> ebec120e1f27b4b941424281c51ebae534fcd58d
    adversaire = "b" if couleur == "w" else "w"
    meilleur = -INFINI

    for depart, arrivee in trier_coups(board, legaux):
        info = jouer_coup(board, depart, arrivee)
        score = -negamax(board, adversaire, profondeur - 1, -beta, -alpha)
        annuler_coup(board, info)

        if score > meilleur:
            meilleur = score
        if meilleur > alpha:
            alpha = meilleur
        if alpha >= beta:             # coupure : l'adversaire évitera cette branche
            break

    return meilleur


<<<<<<< HEAD
# Source : Claude (IA), 21/12/2026
=======

>>>>>>> ebec120e1f27b4b941424281c51ebae534fcd58d
def meilleur_coup(board, couleur, profondeur):
    """Renvoie le meilleur coup (depart, arrivee) pour `couleur`, ou None."""
    adversaire = "b" if couleur == "w" else "w"
    meilleur = None
    meilleur_score = -INFINI
    alpha = -INFINI

    for depart, arrivee in trier_coups(board, coups_legaux(board, couleur)):
        info = jouer_coup(board, depart, arrivee)
        score = -negamax(board, adversaire, profondeur - 1, -INFINI, -alpha)
        annuler_coup(board, info)

        if score > meilleur_score:
            meilleur_score = score
            meilleur = (depart, arrivee)
        alpha = max(alpha, score)

    return meilleur


if __name__ == "__main__":
    for profondeur in (1, 2, 3):
        debut = time.time()
        coup = meilleur_coup(position_initiale(), "w", profondeur)
        print(f"profondeur {profondeur} : {coup} en {time.time() - debut:.1f} s")