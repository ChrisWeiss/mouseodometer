# Makefile for Mouse Odometer

.PHONY: help setup run clean test lint format install-dev

help: ## Show this help message
	@echo "Mouse Odometer - Available commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Set up virtual environment and install dependencies
	@echo "Setting up virtual environment..."
	python3 -m venv venv
	@echo "Activating virtual environment and installing dependencies..."
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r requirements.txt
	@echo "Setup complete! Run 'make run' to start the mouse odometer."

run: ## Run the mouse odometer (requires virtual environment)
	@if [ ! -d "venv" ]; then \
		echo "Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	. venv/bin/activate && python mouse_odometer.py

install-dev: ## Install development dependencies
	@if [ ! -d "venv" ]; then \
		echo "Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	. venv/bin/activate && pip install -r requirements-dev.txt

test: ## Run tests
	@if [ ! -d "venv" ]; then \
		echo "Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	. venv/bin/activate && python -m pytest

lint: ## Run linting
	@if [ ! -d "venv" ]; then \
		echo "Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	. venv/bin/activate && flake8 *.py
	. venv/bin/activate && isort --check-only *.py

format: ## Format code
	@if [ ! -d "venv" ]; then \
		echo "Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	. venv/bin/activate && black *.py
	. venv/bin/activate && isort *.py

clean: ## Clean up virtual environment and cache files
	rm -rf venv/
	rm -rf __pycache__/
	rm -rf *.pyc
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	@echo "Cleanup complete!"

# Windows equivalents (if using make on Windows)
setup-win: ## Set up virtual environment on Windows
	python -m venv venv
	venv\Scripts\activate && python -m pip install --upgrade pip
	venv\Scripts\activate && pip install -r requirements.txt

run-win: ## Run on Windows
	venv\Scripts\activate && python mouse_odometer.py

# Raspberry Pi specific commands
setup-pi: ## Set up for Raspberry Pi (requires Makefile.pi)
	@if [ -f "Makefile.pi" ]; then \
		make -f Makefile.pi setup-pi; \
	else \
		echo "Makefile.pi not found. Use setup_pi.sh instead."; \
		exit 1; \
	fi

run-pi: ## Run on Raspberry Pi (requires Makefile.pi)
	@if [ -f "Makefile.pi" ]; then \
		make -f Makefile.pi run-pi; \
	else \
		echo "Makefile.pi not found. Use run_pi.sh instead."; \
		exit 1; \
	fi
