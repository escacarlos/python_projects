from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Ponderations:
    duree: float
    cout: float


class Graphe:
    """Directed weighted graph with adjacency lists."""

    def __init__(self, nbSommets: int = 10):
        if nbSommets < 0:
            raise ValueError("Le nombre de sommets doit être positif ou nul")
        self._noms = [""] * nbSommets
        self._adjacence: list[list[tuple[int, Ponderations]]] = [[] for _ in range(nbSommets)]
        self._nb_arcs = 0

    def resize(self, nouvelleTaille: int) -> None:
        if nouvelleTaille < 0:
            raise ValueError("La taille du graphe doit être positive ou nulle")
        if nouvelleTaille < len(self._noms):
            self._nb_arcs -= sum(
                1 for arcs in self._adjacence[nouvelleTaille:]
                for destination, _ in arcs
            )
            for arcs in self._adjacence[:nouvelleTaille]:
                retained = [arc for arc in arcs if arc[0] < nouvelleTaille]
                self._nb_arcs -= len(arcs) - len(retained)
                arcs[:] = retained
        self._noms = (self._noms + [""] * nouvelleTaille)[:nouvelleTaille]
        self._adjacence = (self._adjacence + [[] for _ in range(nouvelleTaille)])[:nouvelleTaille]

    def _verifier_sommet(self, sommet: int) -> None:
        if not isinstance(sommet, int) or sommet < 0 or sommet >= len(self._noms):
            raise ValueError(f"Numéro de sommet invalide: {sommet}")

    def nommer(self, sommet: int, nom: str) -> None:
        self._verifier_sommet(sommet)
        self._noms[sommet] = nom

    def ajouterArc(self, source: int, destination: int, duree: float, cout: float) -> None:
        self._verifier_sommet(source)
        self._verifier_sommet(destination)
        if self.arcExiste(source, destination):
            raise ValueError(f"L'arc {source} -> {destination} existe déjà")
        if not math.isfinite(duree) or not math.isfinite(cout) or duree < 0 or cout < 0:
            raise ValueError("La durée et le coût doivent être finis et non négatifs")
        self._adjacence[source].append((destination, Ponderations(float(duree), float(cout))))
        self._nb_arcs += 1

    def enleverArc(self, source: int, destination: int) -> None:
        self._verifier_sommet(source)
        self._verifier_sommet(destination)
        for index, (voisin, _) in enumerate(self._adjacence[source]):
            if voisin == destination:
                del self._adjacence[source][index]
                self._nb_arcs -= 1
                return
        raise ValueError(f"L'arc {source} -> {destination} n'existe pas")

    def arcExiste(self, source: int, destination: int) -> bool:
        self._verifier_sommet(source)
        self._verifier_sommet(destination)
        return any(voisin == destination for voisin, _ in self._adjacence[source])

    def listerSommetsAdjacents(self, sommet: int) -> list[int]:
        self._verifier_sommet(sommet)
        return [destination for destination, _ in self._adjacence[sommet]]

    def getNomSommet(self, sommet: int) -> str:
        self._verifier_sommet(sommet)
        return self._noms[sommet]

    def getNumeroSommet(self, nom: str) -> int:
        try:
            return self._noms.index(nom)
        except ValueError as exc:
            raise ValueError(f"Le nom de sommet n'existe pas: {nom}") from exc

    def getNombreSommets(self) -> int:
        return len(self._noms)

    def getNombreArcs(self) -> int:
        return self._nb_arcs

    def getPonderationsArc(self, source: int, destination: int) -> Ponderations:
        self._verifier_sommet(source)
        self._verifier_sommet(destination)
        for voisin, ponderations in self._adjacence[source]:
            if voisin == destination:
                return ponderations
        raise ValueError(f"L'arc {source} -> {destination} n'existe pas")

    def __str__(self) -> str:
        lignes = [
            f"Le graphe contient {self.getNombreSommets()} sommet(s) et {self._nb_arcs} arc(s)",
            "",
        ]
        for sommet, arcs in enumerate(self._adjacence):
            lignes.extend((f"Sommet {self._noms[sommet]}: ", "Voisins: "))
            lignes.append(", ".join(self._noms[destination] for destination, _ in arcs) or "Rien")
            lignes.append("")
        return "\n".join(lignes)
