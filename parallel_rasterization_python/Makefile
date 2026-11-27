PYTHON := py

.PHONY: build run clean test

build:
	$(PYTHON) -m compileall -q src

run:
	$(PYTHON) src/main.py

test:
	$(PYTHON) -m unittest discover -s tests -v

clean:
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('__pycache__')]"
