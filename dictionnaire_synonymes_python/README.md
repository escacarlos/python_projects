# Dictionnaire de synonymes (Python)

Python port of the C++ AVL synonym dictionary. It retains the French method names for the original operations and adds Pythonic error handling.

Run the interactive application from the repository root:

```powershell
python -m dictionnaireSynonymesPython.main
```

Choose another dictionary file with `--dictionary PATH`. Run the tests with:

```powershell
python -m unittest discover -s dictionnaireSynonymesPython/tests -v
```

The `DicoSynonymes` class is available from `dictionnaireSynonymesPython`.
