# AGENTS.md Standard — dependency-free build.
#
#   make build    regenerate docs/ and variants/modular/
#   make check    verify generated files, links, checksums, and metadata
#   make test     run the unit tests
#   make serve    preview docs/ at http://127.0.0.1:8000/
#   make publish  create the GitHub repo, Pages site, tag, and release
#
# Only Python 3 (standard library) and a POSIX shell are required.

PYTHON ?= python3
PORT ?= 8000

.PHONY: all build site modular check test lint markdown secrets smoke gate serve publish release clean

all: build gate

build: site modular

site:
	$(PYTHON) scripts/build_site.py

modular:
	$(PYTHON) scripts/build_modular.py

check:
	$(PYTHON) scripts/build_site.py --check
	$(PYTHON) scripts/build_modular.py --check
	$(PYTHON) scripts/check_site.py
	$(PYTHON) scripts/check_integrity.py

test:
	$(PYTHON) -m unittest discover -s tests -v

lint:
	$(PYTHON) -m py_compile scripts/*.py tests/*.py
	@for f in scripts/*.sh .githooks/*; do \
		if [ -f "$$f" ]; then bash -n "$$f" || exit 1; fi; \
	done
	$(PYTHON) scripts/check_markdown.py
	$(PYTHON) scripts/check_secrets.py
	@echo "lint passed"

markdown:
	$(PYTHON) scripts/check_markdown.py

secrets:
	$(PYTHON) scripts/check_secrets.py

smoke:
	$(PYTHON) scripts/smoke_site.py

gate: lint test check smoke

serve:
	@echo "Serving docs/ at http://127.0.0.1:$(PORT)/"
	$(PYTHON) -m http.server $(PORT) --bind 127.0.0.1 --directory docs

publish: gate
	./scripts/publish.sh

release: build gate
	./scripts/publish.sh

clean:
	rm -rf dist
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	find . -name '*.pyc' -delete
