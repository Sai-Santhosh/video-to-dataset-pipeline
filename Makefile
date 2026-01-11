# vtod Makefile
# ======================
# Run `make help` to see available commands

.PHONY: install install-dev lint black test build-pex help

# Installation
# ------------

install: ## Install package in development mode
	python -m pip install -U pip
	python -m pip install -e .

install-dev: ## Install development and test dependencies
	python -m pip install -r requirements-dev.txt

# Code Quality
# ------------

lint: ## Run linters (mypy, pylint, black check)
	python -m mypy vtod
	python -m pylint vtod
	python -m black --check -l 120 .

black: ## Auto-format code using black
	python -m black -l 120 .

# Testing
# -------

TEST_ARGS = tests

test: ## Run tests (use TEST_ARGS to specify specific tests)
	python -m pytest -x -s -v $(TEST_ARGS)

# Example: make test TEST_ARGS="tests/test_subsamplers.py::test_audio_rate_subsampler"

# Build
# -----

build-pex: ## Build a PEX executable
	python3 -m venv .pexing
	. .pexing/bin/activate && python -m pip install -U pip && python -m pip install pex
	. .pexing/bin/activate && python -m pex setuptools . -o vtod.pex -v
	rm -rf .pexing

# Help
# ----

help: ## Show this help message
	@grep -E '^[0-9a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
