# ---------------------------------------------------------------------------
# board.py : plateau, génération des coups, échec, roque, prise en passant
# Le plateau est une liste de 8 listes de 8 cases : None ou "wP", "bN", etc.
# Ligne 0 = côté noir (en haut), ligne 7 = côté blanc (en bas).
# ---------------------------------------------------------------------------

# Ce qui ne se voit pas sur le plateau : droits de roque et case de prise en passant.
# "droits" contient "wK" (petit roque blanc), "wQ" (grand roque blanc), "bK", "bQ".
# "passant" est la case (ligne, colonne) où un pion peut être pris en passant, ou None.
ETAT = {"droits": frozenset(), "passant": None}

# Si la tour d'un coin bouge (ou est prise), le droit de roque correspondant disparaît
COINS = {(7, 0): "wQ", (7, 7): "wK", (0, 0): "bQ", (0, 7): "bK"}

DEPLACEMENTS_CAVALIER = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                         (1, -2), (1, 2), (2, -1), (2, 1)]
DEPLACEMENTS_ROI = [(-1, -1), (-1, 0), (-1, 1), (0, -1),
                    (0, 1), (1, -1), (1, 0), (1, 1)]
DIRECTIONS_TOUR = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIRECTIONS_FOU = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
DIRECTIONS_DAME = DIRECTIONS_TOUR + DIRECTIONS_FOU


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

    ETAT["droits"] = frozenset({"wK", "wQ", "bK", "bQ"})
    ETAT["passant"] = None
    return board


# Source : Claude (IA), 21/12/2026
def charger_fen(fen):
    """Construit une position à partir d'une notation FEN.
    Renvoie (board, couleur_qui_joue). Utile pour tester des positions précises."""
    champs = fen.split()
    board = [[None for _ in range(8)] for _ in range(8)]

    for ligne, rangee in enumerate(champs[0].split("/")):
        colonne = 0
        for caractere in rangee:
            if caractere.isdigit():
                colonne += int(caractere)          # des cases vides
            else:
                couleur = "w" if caractere.isupper() else "b"
                board[ligne][colonne] = couleur + caractere.upper()
                colonne += 1

    correspondance = {"K": "wK", "Q": "wQ", "k": "bK", "q": "bQ"}
    ETAT["droits"] = frozenset(correspondance[c] for c in champs[2] if c in correspondance)

    ETAT["passant"] = None
    if champs[3] != "-":
        colonne = "abcdefgh".index(champs[3][0])
        ligne = 8 - int(champs[3][1])
        ETAT["passant"] = (ligne, colonne)

    return board, champs[1]


# ---------------------------------------------------------------------------
# Jouer / annuler un coup
# ---------------------------------------------------------------------------

# Source : Claude (IA), 21/12/2026
def jouer_coup(board, depart, arrivee, promotion="Q"):
    """Joue le coup (modifie le plateau) et renvoie de quoi l'annuler."""
    l0, c0 = depart
    l1, c1 = arrivee

    piece = board[l0][c0]
    capturee = board[l1][c1]                       # None si la case était vide
    anciens = (ETAT["droits"], ETAT["passant"])    # pour restaurer l'état
    special = None

    board[l1][c1] = piece
    board[l0][c0] = None

    # prise en passant : un pion se déplace en diagonale sur une case vide
    if piece[1] == "P" and c0 != c1 and capturee is None and arrivee == ETAT["passant"]:
        capturee = board[l0][c1]                   # le pion pris est à côté du départ
        board[l0][c1] = None
        special = ("passant", (l0, c1))

    # roque : le roi se déplace de 2 colonnes, la tour saute de l'autre côté
    if piece[1] == "K" and abs(c1 - c0) == 2:
        if c1 > c0:
            tour_dep, tour_arr = (l0, 7), (l0, 5)  # petit roque
        else:
            tour_dep, tour_arr = (l0, 0), (l0, 3)  # grand roque
        board[tour_arr[0]][tour_arr[1]] = board[tour_dep[0]][tour_dep[1]]
        board[tour_dep[0]][tour_dep[1]] = None
        special = ("roque", tour_dep, tour_arr)

    # promotion : un pion qui atteint la dernière rangée devient la pièce choisie
    # (une dame par défaut)
    if piece[1] == "P" and l1 in (0, 7):
        board[l1][c1] = piece[0] + promotion
        special = ("promotion", promotion)

    # nouvelle case de prise en passant (après une avance de 2 cases)
    if piece[1] == "P" and abs(l1 - l0) == 2:
        ETAT["passant"] = ((l0 + l1) // 2, c0)
    else:
        ETAT["passant"] = None

    # droits de roque perdus
    retires = set()
    if piece[1] == "K":
        retires |= {piece[0] + "K", piece[0] + "Q"}
    for case in (depart, arrivee):                 # tour qui bouge ou tour prise
        if case in COINS:
            retires.add(COINS[case])
    ETAT["droits"] = ETAT["droits"] - retires

    return (depart, arrivee, piece, capturee, special, anciens)


# Source : Claude (IA), 21/12/2026
def annuler_coup(board, info):
    """Remet le plateau et l'état comme avant le coup décrit par info."""
    depart, arrivee, piece, capturee, special, anciens = info
    l0, c0 = depart
    l1, c1 = arrivee

    board[l0][c0] = piece                          # la pièce d'origine (un pion si promotion)

    if special is not None and special[0] == "passant":
        board[l1][c1] = None
        board[special[1][0]][special[1][1]] = capturee   # on remet le pion pris
    else:
        board[l1][c1] = capturee

    if special is not None and special[0] == "roque":
        tour_dep, tour_arr = special[1], special[2]
        board[tour_dep[0]][tour_dep[1]] = board[tour_arr[0]][tour_arr[1]]
        board[tour_arr[0]][tour_arr[1]] = None

    ETAT["droits"], ETAT["passant"] = anciens


def rejouer_coup(board, info):
    """Rejoue un coup annulé. Pour une promotion, on remet la pièce qui avait été choisie."""
    depart, arrivee = info[0], info[1]
    special = info[4]

    promotion = "Q"
    if special is not None and special[0] == "promotion":
        promotion = special[1]

    return jouer_coup(board, depart, arrivee, promotion)


# ---------------------------------------------------------------------------
# Coups de chaque pièce (sans vérifier l'échec)
# ---------------------------------------------------------------------------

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
    """Avance de 1 (ou 2 au départ) si libre, capture en diagonale, prise en passant."""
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
        for dc in (-1, 1):
            c = colonne + dc
            if 0 <= c < 8:
                cible = board[l][c]
                if cible is not None and cible[0] != couleur:
                    coups.append((l, c))      # capture normale
                elif cible is None and (l, c) == ETAT["passant"]:
                    coups.append((l, c))      # prise en passant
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


# ---------------------------------------------------------------------------
# Échec, roque et coups légaux
# ---------------------------------------------------------------------------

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


# Source : Claude (IA), 21/12/2026
def coups_roque(board, couleur):
    """Cases d'arrivée du roi pour les roques possibles (déjà vérifiés légaux)."""
    ligne = 7 if couleur == "w" else 0
    adversaire = "b" if couleur == "w" else "w"

    if board[ligne][4] != couleur + "K" or en_echec(board, couleur):
        return []                             # pas de roque si le roi a bougé ou est en échec

    coups = []

    # petit roque : f et g libres, le roi ne traverse pas de case attaquée
    if (couleur + "K" in ETAT["droits"]
            and board[ligne][7] == couleur + "R"
            and board[ligne][5] is None and board[ligne][6] is None
            and not case_attaquee(board, ligne, 5, adversaire)
            and not case_attaquee(board, ligne, 6, adversaire)):
        coups.append((ligne, 6))

    # grand roque : b, c et d libres (b peut être attaquée), le roi passe par d et c
    if (couleur + "Q" in ETAT["droits"]
            and board[ligne][0] == couleur + "R"
            and board[ligne][1] is None and board[ligne][2] is None and board[ligne][3] is None
            and not case_attaquee(board, ligne, 3, adversaire)
            and not case_attaquee(board, ligne, 2, adversaire)):
        coups.append((ligne, 2))

    return coups


def coups_legaux(board, couleur):
    """Liste de (depart, arrivee) qui ne laissent pas son roi en échec."""
    legaux = []
    for ligne in range(8):
        for colonne in range(8):
            piece = board[ligne][colonne]
            if piece is not None and piece[0] == couleur:
                arrivees = coups_piece(board, ligne, colonne)
                if piece[1] == "K":
                    arrivees = arrivees + coups_roque(board, couleur)
                for arrivee in arrivees:
                    info = jouer_coup(board, (ligne, colonne), arrivee)
                    if not en_echec(board, couleur):
                        legaux.append(((ligne, colonne), arrivee))
                    annuler_coup(board, info)
    return legaux


if __name__ == "__main__":
    b = position_initiale()
    for ligne in b:
        print(ligne)
    print(len(coups_legaux(b, "w")))   # 20