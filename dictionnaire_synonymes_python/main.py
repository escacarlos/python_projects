import argparse
from pathlib import Path

from .dictionnaire import DicoSynonymes


def afficher_menu() -> None:
    print("\nDictionnaire de synonymes")
    print("1 - Ajouter un radical")
    print("2 - Ajouter une flexion")
    print("3 - Ajouter un synonyme")
    print("4 - Supprimer une flexion")
    print("5 - Supprimer un synonyme")
    print("6 - Supprimer un radical")
    print("7 - Recharger le dictionnaire")
    print("8 - Transformer une phrase")
    print("9 - Vérifier l'équilibre AVL")
    print("0 - Quitter")


def lire_position(message: str, limite: int) -> int:
    if limite <= 0:
        raise ValueError("Aucun choix n'est disponible")
    valeur = int(input(message))
    if valeur < 1 or valeur > limite:
        raise ValueError(f"Choisissez un nombre entre 1 et {limite}")
    return valeur - 1


def transformer_phrase(dictionnaire: DicoSynonymes) -> None:
    phrase = "Nous poursuivrons nos etudes plus lentement"
    resultat = []
    print(f"Phrase à transformer: {phrase}")
    for mot in phrase.split():
        try:
            radical = dictionnaire.rechercherRadical(mot)
        except ValueError:
            resultat.append(mot)
            continue
        print(f"Radical trouvé: {radical}")
        if input(f"Remplacer « {mot} »? (o/N): ").strip().lower() != "o":
            resultat.append(mot)
            continue

        nombre_sens = dictionnaire.getNombreSens(radical)
        if nombre_sens == 0:
            resultat.append(mot)
            continue
        if nombre_sens > 1:
            for position in range(nombre_sens):
                print(f"Sens {position + 1}: {dictionnaire.getSens(radical, position)}")
            position = lire_position("Choisissez un sens: ", nombre_sens)
        else:
            position = 0

        synonymes = dictionnaire.getSynonymes(radical, position)
        for numero, synonyme in enumerate(synonymes, start=1):
            print(f"Synonyme {numero}: {synonyme}")
        synonyme = synonymes[lire_position("Choisissez un synonyme: ", len(synonymes))]
        flexions = dictionnaire.getFlexions(synonyme) or [synonyme]
        for numero, flexion in enumerate(flexions, start=1):
            print(f"Flexion {numero}: {flexion}")
        resultat.append(flexions[lire_position("Choisissez une flexion: ", len(flexions))])
    print("Texte transformé:", " ".join(resultat))


def main() -> None:
    parser = argparse.ArgumentParser(description="Dictionnaire de radicaux et de synonymes.")
    parser.add_argument(
        "--dictionary",
        type=Path,
        default=Path(__file__).with_name("PetitDico.txt"),
        help="fichier de dictionnaire à charger",
    )
    args = parser.parse_args()
    dictionnaire = DicoSynonymes(args.dictionary)
    print(f"Dictionnaire chargé: {dictionnaire.nombreRadicaux()} radicaux")

    while True:
        afficher_menu()
        choix = input("Votre choix: ").strip()
        try:
            if choix == "0":
                return
            if choix == "1":
                dictionnaire.ajouterRadical(input("Radical: ").strip())
            elif choix == "2":
                radical = input("Radical: ").strip()
                dictionnaire.ajouterFlexion(radical, input("Flexion: ").strip())
            elif choix == "3":
                radical = input("Radical: ").strip()
                synonyme = input("Synonyme: ").strip()
                groupes = dictionnaire.getGroupes(radical)
                for position, groupe in enumerate(groupes, start=1):
                    print(f"{position} - groupe {groupe}: {', '.join(dictionnaire.getSynonymes(radical, position - 1))}")
                groupe_choisi = input("Numéro du groupe, ou -1 pour créer un sens: ").strip()
                if groupe_choisi == "-1":
                    dictionnaire.ajouterSynonyme(radical, synonyme)
                else:
                    position = int(groupe_choisi) - 1
                    if position < 0 or position >= len(groupes):
                        raise ValueError("Numéro de groupe invalide")
                    dictionnaire.ajouterSynonyme(radical, synonyme, groupes[position])
            elif choix == "4":
                radical = input("Radical: ").strip()
                dictionnaire.supprimerFlexion(radical, input("Flexion à supprimer: ").strip())
            elif choix == "5":
                radical = input("Radical: ").strip()
                groupes = dictionnaire.getGroupes(radical)
                for position, groupe in enumerate(groupes, start=1):
                    print(f"{position} - groupe {groupe}: {', '.join(dictionnaire.getSynonymes(radical, position - 1))}")
                groupe_position = lire_position("Choisissez un groupe: ", len(groupes))
                synonymes = dictionnaire.getSynonymes(radical, groupe_position)
                for numero, synonyme in enumerate(synonymes, start=1):
                    print(f"{numero} - {synonyme}")
                synonyme = synonymes[lire_position("Choisissez un synonyme: ", len(synonymes))]
                dictionnaire.supprimerSynonyme(radical, synonyme, groupes[groupe_position])
            elif choix == "6":
                dictionnaire.supprimerRadical(input("Radical à supprimer: ").strip())
            elif choix == "7":
                dictionnaire.chargerDicoSynonyme(args.dictionary)
                print(f"Dictionnaire rechargé: {dictionnaire.nombreRadicaux()} radicaux")
            elif choix == "8":
                transformer_phrase(dictionnaire)
            elif choix == "9":
                print("Arbre AVL équilibré" if dictionnaire.estArbreAVL() else "Arbre non équilibré")
            else:
                print("Option invalide.")
        except (OSError, ValueError) as erreur:
            print(f"Erreur: {erreur}")


if __name__ == "__main__":
    main()
