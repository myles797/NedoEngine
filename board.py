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

DEPLACEMENTS_CAVALIER = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                         (1, -2), (1, 2), (2, -1), (2, 1)]
DEPLACEMENTS_ROI = [(-1, -1), (-1, 0), (-1, 1), (0, -1),
                    (0, 1), (1, -1), (1, 0), (1, 1)]
DIRECTIONS_TOUR = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIRECTIONS_FOU = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
DIRECTIONS_DAME = DIRECTIONS_TOUR + DIRECTIONS_FOU


def coups_sauteurs(board, ligne, colonne, deplacements):
    """Cavalier et roi : on teste chaque case d'arrivée une seule fois."""
    couleur = board[ligne][colonne][0]
    coups = []
    for dl, dc in deplacements:
        l, c = ligne + dl, colonne + dc
        if 0 <= l < 8 and 0 <= c < 8:
            cible = board[l][c]
            if cible is None or cible[0] != couleur:
                coups.append((l, c))
    return coups


def coups_glissants(board, ligne, colonne, directions):
    """Tour, fou, dame : on avance dans chaque direction jusqu'à un obstacle."""
    couleur = board[ligne][colonne][0]
    coups = []
    for dl, dc in directions:
        l, c = ligne + dl, colonne + dc
        while 0 <= l < 8 and 0 <= c < 8:
            cible = board[l][c]
            if cible is None:
                coups.append((l, c))          # case vide : on continue
            else:
                if cible[0] != couleur:
                    coups.append((l, c))      # on peut capturer l'adversaire
                break                         # dans tous les cas on s'arrête
            l, c = l + dl, c + dc
    return coups


def coups_pion(board, ligne, colonne):
    """Avance de 1 (ou 2 au départ) si libre, capture en diagonale."""
    couleur = board[ligne][colonne][0]
    sens = -1 if couleur == "w" else 1        # les blancs montent (ligne -1)
    ligne_depart = 6 if couleur == "w" else 1
    coups = []

    l = ligne + sens
    if 0 <= l < 8:
        if board[l][colonne] is None:         # avancer : la case doit être vide
            coups.append((l, colonne))
            l2 = ligne + 2 * sens
            if ligne == ligne_depart and board[l2][colonne] is None:
                coups.append((l2, colonne))
        for dc in (-1, 1):                    # captures : adversaire obligatoire
            c = colonne + dc
            if 0 <= c < 8:
                cible = board[l][c]
                if cible is not None and cible[0] != couleur:
                    coups.append((l, c))
    return coups


def coups_piece(board, ligne, colonne):
    """Choisit la bonne fonction selon le type de la pièce."""
    type_piece = board[ligne][colonne][1]
    if type_piece == "P":
        return coups_pion(board, ligne, colonne)
    if type_piece == "N":
        return coups_sauteurs(board, ligne, colonne, DEPLACEMENTS_CAVALIER)
    if type_piece == "K":
        return coups_sauteurs(board, ligne, colonne, DEPLACEMENTS_ROI)
    if type_piece == "R":
        return coups_glissants(board, ligne, colonne, DIRECTIONS_TOUR)
    if type_piece == "B":
        return coups_glissants(board, ligne, colonne, DIRECTIONS_FOU)
    return coups_glissants(board, ligne, colonne, DIRECTIONS_DAME)  # "Q"

# Source : Claude (IA), 21/12/2026
def jouer_coup(board, depart, arrivee):
    """Joue le coup et renvoie de quoi l'annuler."""
    l0, c0 = depart
    l1, c1 = arrivee

    piece = board[l0][c0]
    capturee = board[l1][c1]          # None si la case était vide

    board[l1][c1] = piece
    board[l0][c0] = None

    # promotion : un pion qui atteint la dernière rangée devient une dame
    if piece[1] == "P" and l1 in (0, 7):
        board[l1][c1] = piece[0] + "Q"

    return (depart, arrivee, piece, capturee)


def annuler_coup(board, info):
    """Remet le plateau comme avant le coup décrit par info."""
    depart, arrivee, piece, capturee = info
    l0, c0 = depart
    l1, c1 = arrivee

    board[l0][c0] = piece             # la pièce d'origine (un pion si promotion)
    board[l1][c1] = capturee          # la pièce capturée, ou None

def dans_plateau(l, c):
    return 0 <= l < 8 and 0 <= c < 8


def case_attaquee(board, ligne, colonne, par):
    """True si la case est attaquée par une pièce de la couleur `par`."""
    # pions : on cherche un pion ennemi "derrière" la case
    sens = 1 if par == "w" else -1
    for dc in (-1, 1):
        l, c = ligne + sens, colonne + dc
        if dans_plateau(l, c) and board[l][c] == par + "P":
            return True

    # cavaliers et roi
    for dl, dc in DEPLACEMENTS_CAVALIER:
        l, c = ligne + dl, colonne + dc
        if dans_plateau(l, c) and board[l][c] == par + "N":
            return True
    for dl, dc in DEPLACEMENTS_ROI:
        l, c = ligne + dl, colonne + dc
        if dans_plateau(l, c) and board[l][c] == par + "K":
            return True

    # tour/dame (lignes) puis fou/dame (diagonales)
    for directions, glisseur in ((DIRECTIONS_TOUR, "R"), (DIRECTIONS_FOU, "B")):
        for dl, dc in directions:
            l, c = ligne + dl, colonne + dc
            while dans_plateau(l, c):
                if board[l][c] is not None:
                    if board[l][c] in (par + glisseur, par + "Q"):
                        return True
                    break                     # une pièce bloque la ligne
                l, c = l + dl, c + dc
    return False


def trouver_roi(board, couleur):
    for ligne in range(8):
        for colonne in range(8):
            if board[ligne][colonne] == couleur + "K":
                return ligne, colonne
    return None


def en_echec(board, couleur):
    roi = trouver_roi(board, couleur)
    if roi is None:
        return False
    adversaire = "b" if couleur == "w" else "w"
    return case_attaquee(board, roi[0], roi[1], adversaire)


def coups_legaux(board, couleur):
    """Liste de (depart, arrivee) qui ne laissent pas son roi en échec."""
    legaux = []
    for ligne in range(8):
        for colonne in range(8):
            piece = board[ligne][colonne]
            if piece is not None and piece[0] == couleur:
                for arrivee in coups_piece(board, ligne, colonne):
                    info = jouer_coup(board, (ligne, colonne), arrivee)
                    if not en_echec(board, couleur):
                        legaux.append(((ligne, colonne), arrivee))
                    annuler_coup(board, info)
    return legaux

if __name__ == "__main__":
    for ligne in position_initiale():
        print(ligne)
        print(coups_cavalier(position_initiale(), 7, 1))
        b = position_initiale()
        print(coups_piece(b, 6, 4))  # pion e2 -> [(5, 4), (4, 4)]
        print(coups_piece(b, 7, 1))  # cavalier -> [(5, 0), (5, 2)]
        print(coups_piece(b, 7, 0))  # tour -> []
        print(coups_piece(b, 7, 4))  # roi -> []
        import copy
        b = position_initiale()
        avant = copy.deepcopy(b)
        info = jouer_coup(b, (6, 4), (4, 4))   # e2-e4
        print(b == avant)                      # False : le plateau a changé
        annuler_coup(b, info)
        print(b == avant)                      # True : retour à l'identique
        b = position_initiale()
        print(len(coups_legaux(b, "w")))      # 20

        # mat du berger inversé : le « mat du fou »
        for dep, arr in [((6, 5), (5, 5)), ((1, 4), (3, 4)),
                        ((6, 6), (4, 6)), ((0, 3), (4, 7))]:
            jouer_coup(b, dep, arr)
        print(coups_legaux(b, "w"))           # []
        print(en_echec(b, "w"))               # True