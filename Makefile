# Developer shortcuts. Everything here runs offline.
PY ?= .venv/bin/python

.PHONY: install install-all test lint format check clean

install:            ## editable install with the test and lint tools
	$(PY) -m pip install -e ".[dev]"

install-all:        ## everything, including the original study's collection stack
	$(PY) -m pip install -e ".[all]"

test:               ## offline test-suite
	$(PY) -m pytest -q

lint:               ## ruff on the package and tests
	$(PY) -m ruff check .
	$(PY) -m ruff format --check hidden_influence tests

format:             ## apply ruff formatting to the linted files only
	$(PY) -m ruff format hidden_influence tests
	$(PY) -m ruff check --fix .

check: lint test    ## what CI runs

clean:
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache
	find . -name __pycache__ -type d -prune -not -path "./.venv*" -exec rm -rf {} +
