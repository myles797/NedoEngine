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


if __name__ == "__main__":
    for ligne in position_initiale():
        print(ligne)