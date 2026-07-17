.PHONY: test setup clean

ROOT_DIR := .
GRADING_DIR ?= .grading
GRADE_FILE ?= $(GRADING_DIR)/grade.txt

PYTHON_CMD := uv run
PRECOMMIT_CMD := uvx pre-commit@4.1.0

# Default target
.DEFAULT_GOAL := help

# Absolute paths so the plugin always writes to a known location.
# If Vocareum pre-sets these in the shell, the Makefile values take
# precedence for all child processes (pytest / plugin).
export vocareumGradeFile := $(PWD)/$(GRADE_FILE)
export vocareumReportFile := $(PWD)/$(GRADING_DIR)/report.txt

# Help command
help:
	@echo "Lab Makefile"
	@echo ""
	@echo "Usage:"
	@echo "  make test         Run all tests"
	@echo "  make lint         Run all linters"
	@echo "  make clean        Clean cache files"
	@echo "  make setup        Setup development environment"


# Setup development environment
install-uv:
	@command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
	@if [ -f "${HOME}/.local/bin/env" ]; then . "${HOME}/.local/bin/env"; fi
	uv venv

setup: clean install-uv
	uv python install 3.12
	uv sync --group grading --group lint
	@echo "Environment setup complete."

# Target to remove the score and report files before a fresh run
clean-score-file:
	@rm -f $(GRADE_FILE)
	@rm -f $(GRADING_DIR)/report.txt
	@echo "Removed existing grade and report files if they existed."

# Run all tests
# || true: a pytest non-zero exit (failed tests) must not abort grading —
# the plugin handles per-test scoring regardless of overall suite outcome.
test: clean-score-file
	@echo "--- GRADING ENABLED: Creating grade file at $(GRADE_FILE) ---"
	@mkdir -p $(GRADING_DIR)
	@echo "Running all tests ..."
	$(PYTHON_CMD) pytest tests/ -vv || true
	@echo "--- START OF CONSOLIDATED GRADE FILE CONTENT ---"
	@cat $(GRADE_FILE)
	@echo "--- END OF CONSOLIDATED GRADE FILE CONTENT ---"
	@echo "Tests execution completed."

# Run formatting and type checking
lint:
	@echo "Running linters ..."
	$(PYTHON_CMD) ruff format .
	$(PYTHON_CMD) ruff check . --fix
	$(PYTHON_CMD) mypy src/ tests/

# Clean cache files and virtual environment
clean:
	@echo "Cleaning up the workspace"
	rm -rf .venv/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -rf .ruff_cache/
	rm -rf .mypy_cache/
