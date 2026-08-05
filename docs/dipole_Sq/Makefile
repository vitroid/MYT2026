# dipole_Sq validation runs (Bragg residual via dipole S(q)).
#   make smoke | make core | make scaling | make polars | make clean

SHELL := /bin/bash
.DELETE_ON_ERROR:

HERE := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
include $(HERE)/../Makefile.common

.PHONY: all smoke core scaling polars dirs help clean

help:
	@echo "docs/dipole_Sq — dipole S(q) Bragg residual"
	@echo "  make smoke | make core | make scaling | make polars | make clean"

all: core

core: dirs $(addprefix $(OUT)/,$(addsuffix .tsv,$(CORE)))
smoke: dirs $(addprefix $(OUT)/smoke/,$(addsuffix .tsv,$(SMOKE_CORE)))
scaling: dirs $(addprefix $(OUT)/,$(addsuffix .tsv,$(SCALING)))
polars: dirs $(addprefix $(OUT)/,$(addsuffix .tsv,$(POLARS)))

$(OUT)/A1.tsv:
	@mkdir -p "$(dir $@)"
	$(run_A1) -e dipole_Sq > "$@"
$(OUT)/A2.tsv:
	@mkdir -p "$(dir $@)"
	$(run_A2) -e dipole_Sq > "$@"
$(OUT)/B1.tsv:
	@mkdir -p "$(dir $@)"
	$(run_B1) -e dipole_Sq > "$@"
$(OUT)/R0.tsv:
	@mkdir -p "$(dir $@)"
	$(run_R0) -e dipole_Sq > "$@"
$(OUT)/S2.tsv:
	@mkdir -p "$(dir $@)"
	$(run_S2) -e dipole_Sq > "$@"
$(OUT)/S4.tsv:
	@mkdir -p "$(dir $@)"
	$(run_S4) -e dipole_Sq > "$@"
$(OUT)/S8.tsv:
	@mkdir -p "$(dir $@)"
	$(run_S8) -e dipole_Sq > "$@"

$(OUT)/smoke/A1.tsv:
	@mkdir -p "$(dir $@)"
	$(run_A1_smoke) -e dipole_Sq > "$@"
$(OUT)/smoke/A2.tsv:
	@mkdir -p "$(dir $@)"
	$(run_A2_smoke) -e dipole_Sq > "$@"
$(OUT)/smoke/B1.tsv:
	@mkdir -p "$(dir $@)"
	$(run_B1_smoke) -e dipole_Sq > "$@"

define SQ_POLAR
$(OUT)/$(1).tsv:
	@mkdir -p "$$(dir $$@)"
	$(GENICE) 1h_unit -r 16 16 16 -s $(POLAR_SEED) \
		--target_polarization 0 0 $($(1)_PZ) --pol_loop_2 2000 -e dipole_Sq > "$$@"
endef
$(foreach p,$(POLARS),$(eval $(call SQ_POLAR,$(p))))

clean: clean-results
