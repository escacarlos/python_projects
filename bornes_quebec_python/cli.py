"""Console interface for the Bornes Quebec model."""

from __future__ import annotations

from .bornes import (
    Borne,
    BorneAbsenteError,
    BorneDejaPresenteError,
    BorneFontaine,
    BorneStationnement,
    RegistreBorne,
    valider_point_cardinal,
)


def _demander_texte(prompt: str, *, non_vide: bool = False) -> str:
    while True:
        valeur = input(prompt)
        if not non_vide or valeur:
            return valeur
        print("Cette valeur ne doit pas être vide.")


def _demander_entier(prompt: str, *, minimum: int | None = None, maximum: int | None = None) -> int:
    while True:
        try:
            valeur = int(input(prompt))
        except ValueError:
            print("Veuillez entrer un entier valide.")
            continue
        if minimum is not None and valeur < minimum:
            print(f"La valeur doit être au moins {minimum}.")
            continue
        if maximum is not None and valeur > maximum:
            print(f"La valeur ne peut pas dépasser {maximum}.")
            continue
        return valeur


def _demander_reel(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Veuillez entrer un nombre valide.")


def _demander_borne_base() -> tuple[int, str, str, float, float]:
    while True:
        identifiant = _demander_entier("Entrez l'identifiant de la borne : ", minimum=1)
        voie = _demander_texte("Entrez l'identifiant de la voie publique (facultatif) : ")
        nom = _demander_texte("Entrez le nom topographique : ", non_vide=True)
        longitude = _demander_reel("Entrez la longitude : ")
        latitude = _demander_reel("Entrez la latitude : ")
        try:
            Borne(identifiant, voie, nom, longitude, latitude)
        except ValueError as error:
            print(error)
            continue
        return identifiant, voie, nom, longitude, latitude


def main() -> None:
    registre = RegistreBorne("bornes de l'agglomération de la ville de Québec")
    print("__TP3__")

    while True:
        print(
            "\n0 - Finir l'enregistrement\n"
            "1 - Borne Fontaine\n"
            "2 - Borne Stationnement\n"
            "3 - Supprimer une borne du registre\n"
            "4 - Visualiser le registre"
        )
        choix = input("Votre choix : ").strip()
        if choix == "0":
            print("Au revoir!")
            return
        if choix == "4":
            print(registre.req_registre_borne_formate())
            continue
        if choix == "3":
            identifiant = _demander_entier("Entrez l'identifiant de la borne à supprimer : ")
            try:
                registre.supprime_borne(identifiant)
                print("Borne supprimée avec succès.")
            except BorneAbsenteError as error:
                print(error)
            continue
        if choix not in {"1", "2"}:
            print("Choix invalide.")
            continue

        identifiant, voie, nom, longitude, latitude = _demander_borne_base()
        try:
            if choix == "1":
                ville = _demander_texte("Entrez le nom de la ville : ")
                arrondissement = _demander_texte("Entrez le nom de l'arrondissement : ")
                borne: Borne = BorneFontaine(
                    identifiant, voie, nom, longitude, latitude, ville, arrondissement
                )
            else:
                numero = _demander_entier("Entrez le numéro de la borne : ", maximum=9999)
                cote = _demander_texte("Entrez le côté de la rue (N, S, E, O ou vide) : ")
                if not valider_point_cardinal(cote):
                    print("Côté de rue invalide : choisissez N, S, E, O ou vide.")
                    continue
                borne = BorneStationnement(
                    identifiant, voie, nom, longitude, latitude, numero, cote
                )
            registre.ajoute_borne(borne)
        except (BorneDejaPresenteError, ValueError) as error:
            print(error)


if __name__ == "__main__":
    main()
