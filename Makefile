.PHONY: help clean build check deploy deploy-testpypi polars

DIST_DIR := dist

# Forced-Pz ice Ih (ported from genice3-bernalstat).
# z<Pz>: --target_polarization 0 0 <Pz>  (polarization index = Pz/2)
POLAR_SIZE ?= 16
POLAR_PZ := 0 32 64 96 128 160
POLAR_SEED ?= 1235
POLAR_LOOP2 ?= 2000
POLAR_MULTIPOLE := $(foreach pz,$(POLAR_PZ),z$(pz).1h.size$(POLAR_SIZE).multipole.tsv)
POLAR_SURFSCALE := $(foreach pz,$(POLAR_PZ),z$(pz).1h.size$(POLAR_SIZE).surfscale.tsv)

help:
	@echo "Targets:"
	@echo "  make build           Build wheel/sdist with Poetry"
	@echo "  make check           Build package and run poetry check"
	@echo "  make polars          Forced-Pz ice Ih → multipole / surfscale TSV"
	@echo "  make deploy          Publish to PyPI (requires POETRY_PYPI_TOKEN_PYPI)"
	@echo "  make deploy-testpypi Publish to TestPyPI (requires POETRY_PYPI_TOKEN_TESTPYPI)"
	@echo "  make clean           Remove build artifacts and polar TSV outputs"
	@echo ""
	@echo "Polarization sweep (override with e.g. POLAR_SIZE=8 POLAR_PZ='0 64 160'):"
	@echo "  POLAR_SIZE=$(POLAR_SIZE)  POLAR_PZ=$(POLAR_PZ)"
	@echo "  POLAR_SEED=$(POLAR_SEED)  POLAR_LOOP2=$(POLAR_LOOP2)"

clean:
	rm -rf "$(DIST_DIR)"
	rm -f $(POLAR_MULTIPOLE) $(POLAR_SURFSCALE)

build: clean
	poetry build

check: build
	poetry check

deploy: check
	poetry publish --username __token__ --password "$$POETRY_PYPI_TOKEN_PYPI"

deploy-testpypi: check
	poetry publish -r testpypi --username __token__ --password "$$POETRY_PYPI_TOKEN_TESTPYPI"

polars: $(POLAR_MULTIPOLE) $(POLAR_SURFSCALE)

# Pattern: z<Pz>.1h.size<N>.multipole.tsv  (stem before .1h is Pz)
z%.1h.size$(POLAR_SIZE).multipole.tsv: genice3_validate/exporter/multipole.py
	poetry run genice3 1h_unit -r $(POLAR_SIZE) $(POLAR_SIZE) $(POLAR_SIZE) \
		--target_polarization 0 0 $* --pol_loop_2 $(POLAR_LOOP2) -s $(POLAR_SEED) \
		-e multipole 2>/dev/null > $@

z%.1h.size$(POLAR_SIZE).surfscale.tsv: genice3_validate/exporter/surfscale.py
	poetry run genice3 1h_unit -r $(POLAR_SIZE) $(POLAR_SIZE) $(POLAR_SIZE) \
		--target_polarization 0 0 $* --pol_loop_2 $(POLAR_LOOP2) -s $(POLAR_SEED) \
		-e surfscale 2>/dev/null > $@
