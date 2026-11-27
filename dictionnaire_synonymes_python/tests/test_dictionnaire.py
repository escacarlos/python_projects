from pathlib import Path
import unittest

from dictionnaireSynonymesPython import DicoSynonymes


DATA = Path(__file__).resolve().parents[1] / "PetitDico.txt"


class DictionnaireTests(unittest.TestCase):
    def test_avl_remains_balanced_after_ordered_insertions_and_deletions(self) -> None:
        dictionnaire = DicoSynonymes()
        for index in range(100):
            dictionnaire.ajouterRadical(f"mot{index:03}")
        self.assertTrue(dictionnaire.estArbreAVL())
        self.assertEqual(dictionnaire.nombreRadicaux(), 100)

        for index in range(0, 100, 2):
            dictionnaire.supprimerRadical(f"mot{index:03}")
        self.assertTrue(dictionnaire.estArbreAVL())
        self.assertEqual(dictionnaire.nombreRadicaux(), 50)

    def test_synonym_senses_track_membership_and_removal(self) -> None:
        dictionnaire = DicoSynonymes()
        dictionnaire.ajouterRadical("faire")
        groupe = dictionnaire.ajouterSynonyme("faire", "agir")
        self.assertEqual(dictionnaire.ajouterSynonyme("faire", "réaliser", groupe), groupe)
        self.assertEqual(dictionnaire.getSynonymes("faire", 0), ["agir", "réaliser"])
        self.assertEqual(dictionnaire.getNombreSens("agir"), 1)

        dictionnaire.supprimerSynonyme("faire", "agir", groupe)

        self.assertEqual(dictionnaire.getSynonymes("faire", 0), ["réaliser"])
        self.assertEqual(dictionnaire.getNombreSens("agir"), 0)
        with self.assertRaises(ValueError):
            dictionnaire.supprimerSynonyme("faire", "agir", groupe)

    def test_loads_dictionary_and_finds_inflection(self) -> None:
        dictionnaire = DicoSynonymes(DATA)

        self.assertTrue(dictionnaire.estArbreAVL())
        self.assertEqual(dictionnaire.rechercherRadical("poursuivrons"), "poursuivre")
        self.assertIn("continuent", dictionnaire.getFlexions("continuer"))
        self.assertGreater(dictionnaire.getNombreSens("poursuivre"), 1)

    def test_rejects_duplicate_radicals_and_unknown_inflections(self) -> None:
        dictionnaire = DicoSynonymes()
        dictionnaire.ajouterRadical("jouer")

        with self.assertRaises(ValueError):
            dictionnaire.ajouterRadical("jouer")
        with self.assertRaises(ValueError):
            dictionnaire.rechercherRadical("jouait")


if __name__ == "__main__":
    unittest.main()
