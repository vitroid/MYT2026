# bernalstat validation runs (Bernalstat-paper Table 1 fragment rows).
#   make smoke | make core | make scaling | make polars | make clean
#
# Polarization sweep (P*): wurtzitane on forced-polarization Ih (same as paper P rows).

SHELL := /bin/bash
.DELETE_ON_ERROR:

HERE := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
include $(HERE)/../Makefile.common

export PYTHONPATH := $(BERNALSTAT_SRC):$(PYTHONPATH)

BERNAL_ROWS := A1 A2 A3 A5 B1
SMOKE_BERNAL := A1 A2 B1
SCALING_BERNAL := S2 S4 S8

.PHONY: all smoke core scaling polars dirs help clean check-atlas

help:
	@echo "docs/bernalstat — fragment orientation vs BernalAtlas"
	@echo "  make smoke | make core | make scaling | make polars | make clean"
	@echo "Requires: poetry run pip install -e ../BernalAtlas igraph pyyaml"
	@echo "          sibling ../genice3-bernalstat on PYTHONPATH"

all: core

check-atlas:
	@test -f "$(ATLAS)/graphs/wurtzitane.yaml" || { \
		echo "missing BernalAtlas at $(ATLAS)"; exit 1; }
	@test -d "$(BERNALSTAT_SRC)/genice3_bernalstat" || { \
		echo "missing genice3-bernalstat at $(BERNALSTAT_SRC)"; exit 1; }
	@$(POETRY) run python -c "import bernalatlas, igraph" 2>/dev/null || { \
		echo "  poetry -C $(REPO) run pip install -e $(ATLAS) igraph pyyaml"; \
		exit 1; }

core: check-atlas dirs $(addprefix $(OUT)/,$(addsuffix .csv,$(BERNAL_ROWS)))
smoke: check-atlas dirs $(addprefix $(OUT)/smoke/,$(addsuffix .csv,$(SMOKE_BERNAL)))
scaling: check-atlas dirs $(addprefix $(OUT)/,$(addsuffix .csv,$(SCALING_BERNAL)))
polars: check-atlas dirs $(addprefix $(OUT)/,$(addsuffix .csv,$(POLARS)))

$(OUT)/A1.csv:
	@mkdir -p "$(dir $@)"
	$(run_A1) -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$@"
$(OUT)/A2.csv:
	@mkdir -p "$(dir $@)"
	$(run_A2) -e bernalstat \
		:graph "$(ATLAS)/graphs/adamantane.yaml" \
		:atlas "$(ATLAS)/data/adamantane.json" :mc 0 > "$@"
$(OUT)/A3.csv:
	@mkdir -p "$(dir $@)"
	$(run_A1) -e bernalstat \
		:graph "$(ATLAS)/graphs/hexagon.yaml" \
		:atlas "$(ATLAS)/data/hexagon.json" :mc 0 > "$@"
$(OUT)/A5.csv:
	@mkdir -p "$(dir $@)"
	$(run_A1) -e bernalstat \
		:graph "$(ATLAS)/graphs/small_barrelan.yaml" \
		:atlas "$(ATLAS)/data/small_barrelan.json" :mc 0 > "$@"
$(OUT)/B1.csv:
	@mkdir -p "$(dir $@)"
	$(run_B1) -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$@"
$(OUT)/S2.csv:
	@mkdir -p "$(dir $@)"
	$(run_S2) -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$@"
$(OUT)/S4.csv:
	@mkdir -p "$(dir $@)"
	$(run_S4) -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$@"
$(OUT)/S8.csv:
	@mkdir -p "$(dir $@)"
	$(run_S8) -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$@"

$(OUT)/smoke/A1.csv:
	@mkdir -p "$(dir $@)"
	$(run_A1_smoke) -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$@"
$(OUT)/smoke/A2.csv:
	@mkdir -p "$(dir $@)"
	$(run_A2_smoke) -e bernalstat \
		:graph "$(ATLAS)/graphs/adamantane.yaml" \
		:atlas "$(ATLAS)/data/adamantane.json" :mc 0 > "$@"
$(OUT)/smoke/B1.csv:
	@mkdir -p "$(dir $@)"
	$(run_B1_smoke) -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$@"

define BS_POLAR
$(OUT)/$(1).csv:
	@mkdir -p "$$(dir $$@)"
	$(GENICE) 1h_unit -r 16 16 16 -s $(POLAR_SEED) \
		--target_polarization 0 0 $($(1)_PZ) --pol_loop_2 2000 -e bernalstat \
		:graph "$(ATLAS)/graphs/wurtzitane.yaml" \
		:atlas "$(ATLAS)/data/wurtzitane.json" :mc 0 > "$$@"
endef
$(foreach p,$(POLARS),$(eval $(call BS_POLAR,$(p))))

clean: clean-results
