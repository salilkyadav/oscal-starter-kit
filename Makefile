.PHONY: help setup validate validate-oscal-cli resolve-profile-oscal-cli resolve-profile new-id fetch-schemas clean

OSCAL_VERSION ?= v1.2.3
PYTHON ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Create a local Python virtual environment and install pinned validation dependencies
	@if command -v uv >/dev/null 2>&1; then \
		uv venv .venv && uv pip install --python .venv/bin/python --require-hashes -r requirements.txt; \
	else \
		python3 -m venv .venv && .venv/bin/pip install --require-hashes -r requirements.txt; \
	fi

validate: ## Validate all examples and templates against pinned OSCAL $(OSCAL_VERSION) JSON schemas
	$(PYTHON) scripts/validate.py --strict-version --schema-dir schemas/$(OSCAL_VERSION) examples templates

validate-oscal-cli: ## Validate all JSON and YAML examples and templates with oscal-cli
	$(PYTHON) scripts/oscal_cli.py validate

resolve-profile-oscal-cli: ## Resolve every example profile with oscal-cli and validate the results
	$(PYTHON) scripts/oscal_cli.py resolve
	$(PYTHON) scripts/validate.py --schema-dir schemas/$(OSCAL_VERSION) resolved/custom-profile.oscal-cli.json resolved/pulsenote-profile.oscal-cli.json

resolve-profile: ## Resolve examples/02-profile/custom-profile.json and validate the resolved catalog
	$(PYTHON) scripts/resolve_profile.py examples/02-profile/custom-profile.json -o resolved/custom-resolved-catalog.json
	$(PYTHON) scripts/validate.py --strict-version --schema-dir schemas/$(OSCAL_VERSION) resolved/custom-resolved-catalog.json

new-id: ## Generate a fresh UUIDv4 and RFC 3339 UTC timestamp
	$(PYTHON) scripts/new_id.py

fetch-schemas: ## Download official OSCAL JSON schemas for $(OSCAL_VERSION)
	./scripts/fetch_schemas.sh $(OSCAL_VERSION)

clean: ## Remove generated artifacts
	rm -rf resolved/
