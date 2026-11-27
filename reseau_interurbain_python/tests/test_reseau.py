from pathlib import Path
import unittest

from reseauInterurbainPython import Graphe, ReseauInterurbain


DATA = Path(__file__).resolve().parents[1] / "ReseauInterurbain.txt"


class GrapheTests(unittest.TestCase):
    def test_constructor_add_remove_resize_and_validation(self) -> None:
        graphe = Graphe(3)
        graphe.nommer(0, "A")
        graphe.nommer(1, "B")
        graphe.ajouterArc(0, 1, 1.5, 2.5)

        self.assertTrue(graphe.arcExiste(0, 1))
        self.assertEqual(graphe.getNombreSommets(), 3)
        self.assertEqual(graphe.getNombreArcs(), 1)
        self.assertEqual(graphe.getPonderationsArc(0, 1).duree, 1.5)
        with self.assertRaises(ValueError):
            graphe.ajouterArc(0, 1, 2.0, 3.0)

        graphe.resize(2)
        graphe.enleverArc(0, 1)
        self.assertEqual(graphe.getNombreArcs(), 0)
        with self.assertRaises(ValueError):
            graphe.getNomSommet(2)


class ReseauTests(unittest.TestCase):
    def setUp(self) -> None:
        self.reseau = ReseauInterurbain("")
        self.reseau.chargerReseau(DATA)

    def test_dijkstra_uses_duration_or_cost_as_selected(self) -> None:
        origine = "Quebec-Centre-Ville"
        destination = "Montreal-Aeroport-Trudeau"
        par_duree = self.reseau.rechercheCheminDijkstra(origine, destination, True)
        par_cout = self.reseau.rechercheCheminDijkstra(origine, destination, False)

        self.assertTrue(par_duree.reussi)
        self.assertEqual(par_duree.listeVilles[0], origine)
        self.assertEqual(par_duree.listeVilles[-1], destination)
        self.assertAlmostEqual(par_duree.dureeTotale, 4.35)
        self.assertTrue(par_cout.reussi)
        self.assertAlmostEqual(par_cout.coutTotal, 105.2)

    def test_dijkstra_reports_no_route_and_unknown_city(self) -> None:
        unreachable = self.reseau.rechercheCheminDijkstra("Quebec-Centre-Ville", "Chicoutimi", True)

        self.assertFalse(unreachable.reussi)
        self.assertEqual(unreachable.listeVilles, [])
        with self.assertRaises(ValueError):
            self.reseau.rechercheCheminDijkstra("Ville absente", "Chicoutimi", True)

    def test_kosaraju_returns_strong_components(self) -> None:
        composants = self.reseau.algorithmeKosaraju()
        normalises = {frozenset(composante) for composante in composants}

        self.assertEqual(len(composants), 2)
        self.assertIn(frozenset({"Quebec-Centre-Ville", "Quebec-Ste-Foy", "Montreal-Centre-Ville",
                                 "Montreal-Aeroport-Trudeau", "Laval", "Repentigny", "Berthierville",
                                 "Louiseville", "Trois-Rivieres", "Rimouski"}), normalises)
        self.assertIn(frozenset({"Chicoutimi", "Sherbrooke", "Levis", "Gatineau", "Drummondville"}), normalises)

    def test_loads_from_an_open_text_stream(self) -> None:
        network = ReseauInterurbain("")
        with DATA.open(encoding="utf-8") as file:
            network.chargerReseau(file)
        self.assertEqual(network.unReseau.getNombreSommets(), 15)

    def test_graph_resize_removes_arcs_to_removed_vertices(self) -> None:
        graphe = Graphe(3)
        graphe.ajouterArc(0, 2, 1.0, 1.0)
        graphe.ajouterArc(2, 1, 1.0, 1.0)

        graphe.resize(2)

        self.assertEqual(graphe.getNombreArcs(), 0)
        self.assertEqual(graphe.getNombreSommets(), 2)


if __name__ == "__main__":
    unittest.main()
