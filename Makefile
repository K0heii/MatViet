.PHONY: install run test lint format check

# Without make (Windows), CONTRIBUTING.md gives the command behind each target.

install:
	python -m pip install -r requirements.txt

run:
	uvicorn --factory src.main:create_app --reload --port 8000

test:
	pytest -q

lint:
	ruff check .
	ruff format --check .

format:
	ruff format .
	ruff check --fix .

check: lint test
