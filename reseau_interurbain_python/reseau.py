from __future__ import annotations

from dataclasses import dataclass, field
import heapq
import math
from pathlib import Path
from typing import TextIO

from .graphe import Graphe


@dataclass
class Chemin:
    listeVilles: list[str] = field(default_factory=list)
    dureeTotale: float = 0.0
    coutTotal: float = 0.0
    reussi: bool = False


class ReseauInterurbain:
    def __init__(self, nom_reseau: str, nbVilles: int = 10):
        self.nomReseau = nom_reseau
        self.unReseau = Graphe(nbVilles)

    def resize(self, nouvelleTaille: int) -> None:
        self.unReseau.resize(nouvelleTaille)

    def chargerReseau(self, fichierEntree: str | Path | TextIO) -> None:
        if hasattr(fichierEntree, "read"):
            if getattr(fichierEntree, "closed", False):
                raise ValueError("Le fichier d'entrée n'est pas ouvert")
            lignes = fichierEntree.read().splitlines()
        else:
            lignes = Path(fichierEntree).read_text(encoding="utf-8").splitlines()
        lignes = [ligne.strip() for ligne in lignes]
        if len(lignes) < 3 or not lignes[0].startswith("Reseau Interurbain:"):
            raise ValueError("Format invalide: en-tête du réseau manquant")
        try:
            nombre_villes = int(lignes[1].split()[0])
            index_villes = lignes.index("Liste des villes:")
            index_trajets = lignes.index("Liste des trajets:", index_villes + 1)
        except (ValueError, IndexError) as exc:
            raise ValueError("Format invalide: nombre de villes ou sections manquants") from exc
        noms = [ligne for ligne in lignes[index_villes + 1:index_trajets] if ligne]
        if nombre_villes != len(noms):
            raise ValueError(f"Le fichier déclare {nombre_villes} villes, mais en contient {len(noms)}")

        graphe = Graphe(nombre_villes)
        for numero, nom in enumerate(noms):
            graphe.nommer(numero, nom)
        trajets = [ligne for ligne in lignes[index_trajets + 1:] if ligne]
        if len(trajets) % 3:
            raise ValueError("Chaque trajet doit contenir une source, une destination et deux pondérations")
        for index in range(0, len(trajets), 3):
            source, destination = trajets[index:index + 2]
            poids = trajets[index + 2].split()
            if len(poids) != 2:
                raise ValueError(f"Pondérations invalides pour le trajet {source} -> {destination}")
            try:
                duree, cout = map(float, poids)
                graphe.ajouterArc(
                    graphe.getNumeroSommet(source),
                    graphe.getNumeroSommet(destination),
                    duree,
                    cout,
                )
            except ValueError as exc:
                raise ValueError(f"Trajet invalide: {source} -> {destination}: {exc}") from exc

        self.nomReseau = lignes[0].split(":", 1)[1].strip()
        self.unReseau = graphe

    def rechercheCheminDijkstra(self, origine: str, destination: str, dureeCout: bool) -> Chemin:
        depart = self.unReseau.getNumeroSommet(origine)
        arrivee = self.unReseau.getNumeroSommet(destination)
        nombre = self.unReseau.getNombreSommets()
        distances = [math.inf] * nombre
        predecesseurs: list[int | None] = [None] * nombre
        distances[depart] = 0.0
        file_priorite = [(0.0, depart)]

        while file_priorite:
            distance, courant = heapq.heappop(file_priorite)
            if distance != distances[courant]:
                continue
            if courant == arrivee:
                break
            for voisin in self.unReseau.listerSommetsAdjacents(courant):
                ponderations = self.unReseau.getPonderationsArc(courant, voisin)
                poids = ponderations.duree if dureeCout else ponderations.cout
                nouvelle_distance = distance + poids
                if nouvelle_distance < distances[voisin]:
                    distances[voisin] = nouvelle_distance
                    predecesseurs[voisin] = courant
                    heapq.heappush(file_priorite, (nouvelle_distance, voisin))

        if not math.isfinite(distances[arrivee]):
            return Chemin()

        chemin_indices = []
        courant: int | None = arrivee
        while courant is not None:
            chemin_indices.append(courant)
            if courant == depart:
                break
            courant = predecesseurs[courant]
        if not chemin_indices or chemin_indices[-1] != depart:
            return Chemin()
        chemin_indices.reverse()
        villes = [self.unReseau.getNomSommet(numero) for numero in chemin_indices]
        return Chemin(
            listeVilles=villes,
            dureeTotale=distances[arrivee] if dureeCout else 0.0,
            coutTotal=0.0 if dureeCout else distances[arrivee],
            reussi=True,
        )

    def algorithmeKosaraju(self) -> list[list[str]]:
        nombre = self.unReseau.getNombreSommets()
        adjacence = [self.unReseau.listerSommetsAdjacents(i) for i in range(nombre)]
        inverse: list[list[int]] = [[] for _ in range(nombre)]
        for source, voisins in enumerate(adjacence):
            for destination in voisins:
                inverse[destination].append(source)

        visites = [False] * nombre
        ordre_fin: list[int] = []
        for depart in range(nombre):
            if visites[depart]:
                continue
            visites[depart] = True
            pile: list[tuple[int, object]] = [(depart, iter(adjacence[depart]))]
            while pile:
                sommet, voisins = pile[-1]
                try:
                    voisin = next(voisins)  # type: ignore[arg-type]
                except StopIteration:
                    ordre_fin.append(sommet)
                    pile.pop()
                    continue
                if not visites[voisin]:
                    visites[voisin] = True
                    pile.append((voisin, iter(adjacence[voisin])))

        visites = [False] * nombre
        composantes: list[list[str]] = []
        for depart in reversed(ordre_fin):
            if visites[depart]:
                continue
            visites[depart] = True
            composante = []
            pile = [depart]
            while pile:
                sommet = pile.pop()
                composante.append(sommet)
                for voisin in inverse[sommet]:
                    if not visites[voisin]:
                        visites[voisin] = True
                        pile.append(voisin)
            composantes.append([
                self.unReseau.getNomSommet(numero)
                for numero in sorted(composante)
            ])
        return composantes

    def __str__(self) -> str:
        return self.nomReseau
