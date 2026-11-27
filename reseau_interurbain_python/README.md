# Réseau interurbain (Python)

Python port of the directed weighted graph and intercity route project. Includes Dijkstra route searches by duration or cost and Kosaraju strongly connected components.

Run from the repository root:

```powershell
python -m reseauInterurbainPython.main
```

Choose another route-data file with `--network PATH`. Run the tests with:

```powershell
python -m unittest discover -s reseauInterurbainPython/tests -v
```

The `Graphe`, `Ponderations`, `Chemin`, and `ReseauInterurbain` classes are exported from the package.
