# Bornes de Québec — Python

This project translates the `BornesQuebecQT6gui` application to Python. It
includes the fountain and parking-borne models, an in-memory registry, a
Tkinter desktop interface, CSV validation helpers, and a console interface.
The GUI uses Python's standard-library Tkinter module, so no third-party
packages are required.

Run the desktop application from the repository root:

```sh
python -m BornesQuebecPython.main
```

Run the console interface:

```sh
python -m BornesQuebecPython.cli
```

Run the tests:

```sh
python -m unittest discover -s BornesQuebecPython/tests -v
```

The registry is in memory, matching the C++ application; its contents are not
saved when the application closes.
