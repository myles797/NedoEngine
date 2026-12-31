import sys
import time

from board import (position_initiale, charger_fen, coups_legaux,
                   jouer_coup, annuler_coup)


<<<<<<< HEAD
# Source : Claude (IA), 21/12/2026
=======

>>>>>>> ebec120e1f27b4b941424281c51ebae534fcd58d
def perft(board, couleur, profondeur):
    """Compte les positions atteignables en `profondeur` demi-coups."""
    if profondeur == 0:
        return 1

    legaux = coups_legaux(board, couleur)
    if profondeur == 1:
        return len(legaux)            # raccourci : inutile de jouer le dernier coup

    adversaire = "b" if couleur == "w" else "w"
    total = 0
    for depart, arrivee in legaux:
        info = jouer_coup(board, depart, arrivee)
        total += perft(board, adversaire, profondeur - 1)
        annuler_coup(board, info)
    return total


<<<<<<< HEAD
# Source : Claude (IA), 21/12/2026
=======

>>>>>>> ebec120e1f27b4b941424281c51ebae534fcd58d
def perft_divide(board, couleur, profondeur):
    """Affiche le nombre de positions pour chaque coup de départ (aide au débogage)."""
    adversaire = "b" if couleur == "w" else "w"
    total = 0
    for depart, arrivee in coups_legaux(board, couleur):
        info = jouer_coup(board, depart, arrivee)
        n = perft(board, adversaire, profondeur - 1)
        annuler_coup(board, info)
        print(nom_case(depart) + nom_case(arrivee), n)
        total += n
    print("Total :", total)


def nom_case(case):
    """(7, 4) -> 'e1' (ligne 7 = rangée 1, colonne 4 = e)."""
    ligne, colonne = case
    return "abcdefgh"[colonne] + str(8 - ligne)


# Positions de référence : (nom, FEN, {profondeur: nombre attendu})
# Les valeurs viennent des tables de perft publiées (chessprogramming.org).
# Limites : promotion toujours en dame, donc on reste à des profondeurs
# où aucune sous-promotion n'intervient.
POSITIONS = [
    ("Position initiale",
     "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
     {1: 20, 2: 400, 3: 8902, 4: 197281}),
    ("Kiwipete (roques, prises en passant, clouages)",
     "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
     {1: 48, 2: 2039, 3: 97862}),
    ("Finale de tours et pions (prise en passant, clouages)",
     "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
     {1: 14, 2: 191, 3: 2812, 4: 43238}),
]


if __name__ == "__main__":
    # profondeur maximale testée, modifiable : python test.py 3
    profondeur_max = int(sys.argv[1]) if len(sys.argv) > 1 else 3

    for nom, fen, attendus in POSITIONS:
        print(nom)
        for profondeur, valeur in attendus.items():
            if profondeur > profondeur_max:
                continue
            board, couleur = charger_fen(fen)
            debut = time.time()
            resultat = perft(board, couleur, profondeur)
            duree = time.time() - debut
            etat = "OK" if resultat == valeur else "ERREUR"
            print(f"  profondeur {profondeur} : {resultat} (attendu {valeur}) "
                  f"{etat} - {duree:.1f} s")