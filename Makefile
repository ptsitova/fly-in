PYTHON = python3
VENV = .venv
CONFIG = "maps/test_map.txt"
PIP = $(VENV)/bin/pip
PYTHON_VENV = $(VENV)/bin/python

all: run

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install -U pydantic
	$(PIP) install rich

run:
	$(PYTHON_VENV) main.py $(CONFIG)

debug:
	$(PYTHON_VENV) -m pdb main.py $(CONFIG)

lint:
	@echo "Running flake8"
	$(PYTHON_VENV) -m flake8 . \
		--exclude=Makefile \
		--exclude=__pycache__ \
		--exclude=README.md \
		--exclude=requirements.txt \
		--exclude=maps/. \
		--exclude=$(VENV)

	@echo "Running mypy"
	$(PYTHON_VENV) -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \

lint-strict:
	@echo "Running flake8"
	$(PYTHON_VENV) -m flake8 . \
		--exclude=Makefile \
		--exclude=__pycache__ \
		--exclude=README.md \
		--exclude=requirements.txt \
		--exclude=maps/. \
		--exclude=$(VENV)
	@echo "Running mypy --strict"
	$(PYTHON_VENV) -m mypy . \
		--strict

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache
# 	rm -rf dist
# 	rm -rf back_end/mazegen.egg-info

fclean: clean
	@echo "Removing virtual environment..."
	rm -rf $(VENV)

re: fclean all

.PHONY: all venv install run debug lint lint-strict clean fclean re
