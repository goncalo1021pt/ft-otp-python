.PHONY: help setup install clean run web dev lint test

# Variables
PYTHON := python3
VENV := venv
PIP := $(VENV)/bin/pip
PYTHON_VENV := $(VENV)/bin/python3

help:
	@echo "ft_otp - Makefile Commands"
	@echo "=================================="
	@echo "make setup       - Create venv and install dependencies"
	@echo "make install     - Install dependencies in venv"
	@echo "make web         - Start Flask web server"
	@echo "make dev         - Start Flask dev server (with debug)"
	@echo "make cli         - Start CLI mode"
	@echo "make test        - Run unit tests"
	@echo "make clean       - Remove venv and cache files"
	@echo "make venv        - Create virtual environment only"
	@echo "make lint        - Check code style (requires flake8)"
	@echo ""
	@echo "Quick start:"
	@echo "  make setup    # First time setup"
	@echo "  make web      # Start the server"

# ============================================================================
# Setup and Environment
# ============================================================================

setup: venv install
	@echo "✓ Setup complete!"
	@echo "To activate venv, run: source $(VENV)/bin/activate"

venv:
	@echo "Creating virtual environment..."
	$(PYTHON) -m venv $(VENV)
	@echo "✓ Virtual environment created"

install: venv
	@echo "Installing dependencies..."
	$(PIP) install -q --upgrade pip
	$(PIP) install -q -r config/requirements.txt
	@echo "✓ Dependencies installed"

# ============================================================================
# Run Modes
# ============================================================================

web: check-venv
	@echo "Starting Flask web server..."
	@echo "Opening http://localhost:5000"
	cd backend && ../$(PYTHON_VENV) main.py --web

dev: check-venv
	@echo "Starting Flask dev server (debug mode)..."
	@echo "Opening http://localhost:5000"
	cd backend && FLASK_ENV=development FLASK_DEBUG=True ../$(PYTHON_VENV) main.py --web

cli: check-venv
	@echo "Usage: make cli -- -g <hex_file>  # Generate key"
	@echo "       make cli -- -k ft_otp.key   # Generate OTP"
	$(PYTHON_VENV) backend/cli.py

test: check-venv
	@echo "Running tests..."
	$(PYTHON_VENV) backend/test_otp.py

lint: check-venv
	@echo "Checking code style..."
	$(PYTHON_VENV) -m flake8 backend/*.py --max-line-length=100 2>/dev/null || \
	$(PYTHON_VENV) -m py_compile backend/*.py && echo "✓ Code check passed"

# ============================================================================
# Utility Targets
# ============================================================================

check-venv:
	@if [ ! -d "$(VENV)" ]; then \
		echo "Error: Virtual environment not found!"; \
		echo "Run 'make setup' first"; \
		exit 1; \
	fi

clean:
	@echo "Cleaning up..."
	rm -rf $(VENV)
	rm -rf __pycache__ .pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "✓ Cleanup complete"

.env: .env.example
	@if [ ! -f .env ]; then \
		echo "Creating .env from .env.example..."; \
		cp .env.example .env; \
		echo "✓ .env created - edit with: nano .env"; \
	fi

# ============================================================================
# Info Targets
# ============================================================================

info:
	@echo "ft_otp Project Information"
	@echo "============================="
	@if [ -d "$(VENV)" ]; then \
		echo "✓ Virtual environment: Found"; \
		echo "  Location: $(VENV)"; \
		echo "  Python: $$($(PYTHON_VENV) --version)"; \
		echo "  Packages: $$($(PIP) list --quiet | wc -l)"; \
	else \
		echo "✗ Virtual environment: Not found"; \
		echo "  Run: make setup"; \
	fi
	@echo ""
	@echo "Project structure:"; \
	ls -1 -d */ *.py *.md .env* 2>/dev/null | sed 's/^/  /'

# ============================================================================
# Alias Targets
# ============================================================================

start: web
production: dev
init: setup
requirements: install
