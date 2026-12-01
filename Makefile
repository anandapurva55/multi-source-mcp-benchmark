.PHONY: install test test-docker lint up down check-scenario

install:
	pip install -e ".[dev]"

test:
	pytest -v

test-docker:
	pytest -v -m docker

lint:
	ruff check tools tests

# usage: make up SCENARIO=ledger-drift
# Always starts from a clean container, so one run never sees another run's files.
check-scenario:
	@test -n "$(SCENARIO)" || { echo "usage: make up SCENARIO=<name>, where <name> is a folder in scenarios/"; exit 1; }
	@test -d "scenarios/$(SCENARIO)" || { echo "unknown scenario '$(SCENARIO)': no folder scenarios/$(SCENARIO)"; exit 1; }

up: check-scenario
	cd scenarios/$(SCENARIO)/environment && docker compose down -v && docker compose up -d --build --wait

down: check-scenario
	cd scenarios/$(SCENARIO)/environment && docker compose down -v
