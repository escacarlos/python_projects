import io
import unittest

from BornesQuebecPython.bornes import (
    Borne,
    BorneAbsenteError,
    BorneDejaPresenteError,
    BorneError,
    BorneFontaine,
    BorneStationnement,
    RegistreBorne,
)
from BornesQuebecPython.validation import (
    ENTETE_BORNES_STATIONNEMENT,
    lire_fichier_bornes_stationnement,
    valide_ligne_csv_borne_stationnement,
    valide_fichier_bornes_stationnement,
)


class BorneTests(unittest.TestCase):
    def test_base_validation_and_empty_public_road_id(self):
        borne = Borne(100001, "", "1re Avenue", -71.236270576, 46.828998002)
        self.assertEqual("", borne.identifiant_voie_publique)
        self.assertTrue(Borne(1, "123", "Rue", 0.0, 0.0) == Borne(1, "123", "Rue", 0.0, 0.0))
        with self.assertRaises(BorneError):
            Borne(-1, "123", "Rue", 0.0, 0.0)
        with self.assertRaises(BorneError):
            Borne(1, "12A", "Rue", 0.0, 0.0)
        with self.assertRaises(BorneError):
            Borne(1, "", "Rue", float("nan"), 0.0)
        with self.assertRaises(AttributeError):
            borne.nom_topographique = "Changed"

    def test_subtype_constraints_and_coordinate_labels(self):
        fountain = BorneFontaine(5, "12", "Rue", -71.3694255, 46.8486332, "Québec", "Charlesbourg")
        self.assertIn("Longitude : -71.3694\nLatitude : 46.8486\n", fountain.req_borne_formatee())
        with self.assertRaises(BorneError):
            BorneFontaine(5, "", "Rue", 0, 0, "Québec", "")
        with self.assertRaises(BorneError):
            BorneStationnement(5, "", "Rue", 0, 0, 10000, "E")
        with self.assertRaises(BorneError):
            BorneStationnement(5, "", "Rue", 0, 0, 100, "H")

    def test_registry_clones_rejects_equal_bases_and_removes_by_id(self):
        registre = RegistreBorne("Québec")
        fountain = BorneFontaine(7, "8", "Rue", -71.0, 46.0, "Québec", "Beauport")
        registre.ajoute_borne(fountain)
        fountain.asg_nom_topographique("Modified")
        self.assertEqual("Rue", registre.bornes[0].nom_topographique)

        same_base_different_subtype = BorneStationnement(
            7, "8", "Rue", -71.0, 46.0, 3, "N"
        )
        with self.assertRaises(BorneDejaPresenteError):
            registre.ajoute_borne(same_base_different_subtype)

        registre.ajoute_borne(BorneStationnement(7, "9", "Rue", -71.0, 46.0, 3, "N"))
        self.assertEqual(2, registre.nombre_bornes)
        registre.supprime_borne(7)
        self.assertEqual(0, registre.nombre_bornes)
        with self.assertRaises(BorneAbsenteError):
            registre.supprime_borne(7)

    def test_formatted_registry(self):
        registre = RegistreBorne("Québec")
        registre.ajoute_borne(BorneStationnement(2, "", "Rue", -71, 46, 99, "O"))
        rendered = registre.req_registre_borne_formate()
        self.assertIn("Registre : Québec", rendered)
        self.assertIn("Numero de la borne : 99", rendered)
        self.assertIn("Longitude : -71\nLatitude : 46", rendered)


class CsvValidationTests(unittest.TestCase):
    def test_parking_row_and_file_validation(self):
        row = "100001,4005,E,,1re Avenue,-71.2363,46.829"
        self.assertTrue(valide_ligne_csv_borne_stationnement(row))
        contents = f"{ENTETE_BORNES_STATIONNEMENT}\n{row}\n\n"
        self.assertTrue(valide_fichier_bornes_stationnement(contents))
        self.assertTrue(lire_fichier_bornes_stationnement(io.StringIO(contents)))

    def test_rejects_invalid_rows_header_and_missing_terminating_blank_line(self):
        self.assertFalse(valide_ligne_csv_borne_stationnement("1,2,H,,Rue,-71,46"))
        self.assertFalse(valide_ligne_csv_borne_stationnement("1,2,N,,Rue,nan,46"))
        self.assertFalse(
            valide_fichier_bornes_stationnement(
                f"{ENTETE_BORNES_STATIONNEMENT}\n1,2,N,,Rue,-70,46\n\n"
            )
        )
        self.assertFalse(
            valide_fichier_bornes_stationnement(
                f"{ENTETE_BORNES_STATIONNEMENT}\n1,2,N,,Rue,-71,46\n"
            )
        )


if __name__ == "__main__":
    unittest.main()
