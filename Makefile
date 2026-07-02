.PHONY: install run debug clean lint lint-strict

PYTHON = python3
VENV = .venv
PIP = $(VENV)/bin/pip

venv:
	$(PYTHON) -m venv $(VENV)

install:
	$(PIP) install --upgrade pip
	pip install -r requirements.txt
# 	pip install -U pydantic

run:
	$(PYTHON) fly_in.py config.txt

debug:
	$(PYTHON) -m pdb fly_in.py config.txt

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache
	rm -rf $(VENV)
# 	rm -rf dist
# 	rm -rf back_end/mazegen.egg-info

lint:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \

lint-strict:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . \
		--strict