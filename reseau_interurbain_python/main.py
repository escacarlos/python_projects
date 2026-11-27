import argparse
from pathlib import Path
import time

from .reseau import ReseauInterurbain


def main() -> None:
    parser = argparse.ArgumentParser(description="Réseau interurbain et recherche d'itinéraires.")
    parser.add_argument(
        "--network",
        type=Path,
        default=Path(__file__).with_name("ReseauInterurbain.txt"),
        help="fichier du réseau à charger",
    )
    args = parser.parse_args()
    reseau = ReseauInterurbain("")
    reseau.chargerReseau(args.network)
    print(f"Réseau chargé: {reseau.nomReseau}")

    while True:
        print("\n1 - Rechercher le plus court chemin")
        print("2 - Afficher les composantes fortement connexes")
        print("3 - Mesurer les algorithmes")
        print("0 - Quitter")
        choix = input("Votre choix: ").strip()
        try:
            if choix == "0":
                return
            if choix == "1":
                origine = input("Ville de départ: ").strip()
                destination = input("Ville d'arrivée: ").strip()
                for duree in (True, False):
                    chemin = reseau.rechercheCheminDijkstra(origine, destination, duree)
                    critere = "durée" if duree else "coût"
                    if chemin.reussi:
                        total = chemin.dureeTotale if duree else chemin.coutTotal
                        unite = "heures" if duree else "$"
                        print(f"Plus court chemin par {critere}: {' -> '.join(chemin.listeVilles)}")
                        print(f"Total: {total:.2f} {unite}")
                    else:
                        print(f"Aucun chemin trouvé par {critere}.")
            elif choix == "2":
                for index, composante in enumerate(reseau.algorithmeKosaraju(), start=1):
                    print(f"Composante {index}: {', '.join(composante)}")
            elif choix == "3":
                debut = time.perf_counter()
                for _ in range(100):
                    reseau.rechercheCheminDijkstra("Quebec-Centre-Ville", "Montreal-Aeroport-Trudeau", True)
                dijkstra = time.perf_counter() - debut
                debut = time.perf_counter()
                for _ in range(100):
                    reseau.algorithmeKosaraju()
                kosaraju = time.perf_counter() - debut
                print(f"Dijkstra: {dijkstra:.6f} s / 100 recherches")
                print(f"Kosaraju: {kosaraju:.6f} s / 100 recherches")
            else:
                print("Option invalide.")
        except (OSError, ValueError) as erreur:
            print(f"Erreur: {erreur}")


if __name__ == "__main__":
    main()
