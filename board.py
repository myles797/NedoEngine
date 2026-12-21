def position_initiale():
    """Renvoie le plateau 8x8 de départ (ligne 0 = côté noir)."""
    # ordre des pièces de la colonne a à la colonne h
    pieces = ["R", "N", "B", "Q", "K", "B", "N", "R"]

    # plateau vide : None = case vide
    board = [[None for _ in range(8)] for _ in range(8)]

    for colonne in range(8):
        board[0][colonne] = "b" + pieces[colonne]  # pièces noires
        board[1][colonne] = "bP"                   # pions noirs
        board[6][colonne] = "wP"                   # pions blancs
        board[7][colonne] = "w" + pieces[colonne]  # pièces blanches

    return board

DEPLACEMENTS_CAVALIER = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                         (1, -2), (1, 2), (2, -1), (2, 1)]

def coups_cavalier(board,ligne,colonne):
    """Renvoie les cases où peut aller le cavalier placé en (ligne, colonne)."""
    couleur = board[ligne][colonne][0]  # "w" ou "b"
    coups = []
    
    for dl, dc in DEPLACEMENTS_CAVALIER:
        l, c = ligne + dl, colonne + dc

        if 0 <= l < 8 and 0 <= c < 8:  # la case est sur le plateau
            cible = board[l][c]
            if cible is None or cible[0] != couleur:  # vide ou adversaire
                coups.append((l, c))
    return coups

if __name__ == "__main__":
    for ligne in position_initiale():
        print(ligne)
        print(coups_cavalier(position_initiale(), 7, 1))