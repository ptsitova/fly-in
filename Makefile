
PYTHON = python3
VENV = .venv
MAP = "maps/test_map"
PIP = $(VENV)/bin/pip

all: run

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install --upgrade pip
	pip install -r requirements.txt
# 	pip install -U pydantic

run: install
	$(PYTHON) main.py config.txt

debug: install
	$(PYTHON) -m pdb main.py config.txt

lint:
	@echo "Running flake8"
	$(PYTHON) -m flake8 .
	@echo "Running mypy"
	$(PYTHON) -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \

lint-strict:
	@echo "Running flake8"
	$(PYTHON) -m flake8 .
	@echo "Running mypy --strict"
	$(PYTHON) -m mypy . \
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
