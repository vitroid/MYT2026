# Paper tables & figures from per-exporter results.
#
#   make -j8 core-all      # paper-size TSV/CSV (A1 A2 B1 R0, + bernalstat rows)
#   make -j8 scaling-all   # size ladder S2 S4 S8 (S16≡H from core)
#   make -j8 polars-all    # P16…P80 (multipole / bernalstat / dipole_Sq)
#   make -j8 smoke-all     # small-cell smoke
#   make rahman-all        # Rahman R0…R159k on all exporters (alias: rahmans-all)
#   make tables-paper      # summarize → per-method tables/ + figures/
#
# Needs GNU Make. macOS /usr/bin/make is 3.81 — prefer Homebrew gmake if available:
#   gmake -j8 core-all

SHELL := /bin/bash
.DELETE_ON_ERROR:

HERE := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
include $(HERE)/Makefile.common

REPO := $(abspath $(HERE)/..)
POETRY := poetry -C "$(REPO)"
PY := $(POETRY) run python
EXPORTERS := multipole bernalstat dipole_Sq
POLAR_EXPORTERS := multipole bernalstat dipole_Sq
# Override: make rahman-all RAHMAN_EXPORTERS=multipole
RAHMAN_EXPORTERS ?= multipole,bernalstat,dipole_Sq
RAHMAN_CKPT := $(HERE)/rahman/checkpoints

# Explicit targets (Make 3.81: phony + pattern rules can remake with empty recipes)
CORE_RUNS := $(addprefix run-core-,$(EXPORTERS))
SMOKE_RUNS := $(addprefix run-smoke-,$(EXPORTERS))
SCALING_RUNS := $(addprefix run-scaling-,$(EXPORTERS))
POLAR_RUNS := $(addprefix run-polars-,$(POLAR_EXPORTERS))

.PHONY: help smoke-all core-all scaling-all polars-all tables-smoke tables-paper \
	figures-paper materialize-results clean-summary clean-materialized \
	rahman-all rahmans-all rahman-digraphs rahman-bernalstat-import \
	rahman-multipole rahman-bernalstat rahman-dipole_Sq \
	$(CORE_RUNS) $(SMOKE_RUNS) $(SCALING_RUNS) $(POLAR_RUNS)

help:
	@echo "docs/ — cross-exporter paper tables"
	@echo "  make -j8 core-all     — paper-size A1 A2 B1 R0 (+ bernalstat A1–A3 A5 B1)"
	@echo "  make -j8 scaling-all  — size ladder S2 S4 S8 (S16≡H from core)"
	@echo "  make -j8 polars-all   — P16…P80 for multipole / bernalstat / dipole_Sq"
	@echo "  make rahman-digraphs — dump R0…R159k digraphs if missing (seed=1)"
	@echo "  make rahman-bernalstat-import — copy R* bernalstat CSVs from sibling work dir"
	@echo "  make rahman-all      — eval R* digraphs (alias: rahmans-all)"
	@echo "  make rahman-multipole / rahman-bernalstat / rahman-dipole_Sq"
	@echo "  make -j8 smoke-all   — small-cell smoke"
	@echo "  make tables-paper    — Table_<exporter>_paper.md + Table_validation_paper.md + figures/"
	@echo "  make figures-paper   — rebuild figures from tracked CSVs only"
	@echo "  make materialize-results — CSV → docs/*/results stubs (no GenIce runs)"
	@echo "  make tables-smoke    — same for smoke/"
	@echo "  make clean-materialized — remove result TSV/CSV (keep smoke/)"
	@echo "Jobserver: use -jN here; recursive makes share the pool (do not nest -j)."
	@echo "Outputs: <exporter>/results/  then  tables/  figures/"
	@echo "Manuscript draft: ../manuscript/draft.md"
	@echo "RAHMAN_EXPORTERS=$(RAHMAN_EXPORTERS)"
	@echo "Note: live exporter TSV/CSV under results/ are gitignored; paper numbers"
	@echo "      are tracked in tables/*_paper.csv and can be rematerialized."

# Dump only when any paper checkpoint edge list is missing (shuffle ~30s).
rahman-digraphs:
	@missing=0; \
	for c in $(RAHMAN); do \
	  if [ ! -f "$(RAHMAN_CKPT)/$$c.edges" ]; then missing=1; break; fi; \
	done; \
	if [ $$missing -eq 1 ]; then \
	  $(PY) "$(HERE)/rahman_ladder.py" dump-digraphs; \
	else \
	  echo "rahman digraphs already present under $(RAHMAN_CKPT)"; \
	fi

rahman-bernalstat-import:
	$(PY) "$(HERE)/rahman_ladder.py" import-bernalstat

rahman-multipole: rahman-digraphs
	$(PY) "$(HERE)/rahman_ladder.py" eval --exporters multipole

rahman-bernalstat: rahman-digraphs
	$(PY) "$(HERE)/rahman_ladder.py" eval --exporters bernalstat

rahman-dipole_Sq: rahman-digraphs
	$(PY) "$(HERE)/rahman_ladder.py" eval --exporters dipole_Sq

# Full Rahman ladder evaluation (or RAHMAN_EXPORTERS=multipole).
rahman-all: rahman-digraphs
	$(PY) "$(HERE)/rahman_ladder.py" eval --exporters $(RAHMAN_EXPORTERS)

rahmans-all: rahman-all

run-core-multipole:
	$(MAKE) -C "$(HERE)/multipole" core
run-core-bernalstat:
	$(MAKE) -C "$(HERE)/bernalstat" core
run-core-dipole_Sq:
	$(MAKE) -C "$(HERE)/dipole_Sq" core

run-smoke-multipole:
	$(MAKE) -C "$(HERE)/multipole" smoke
run-smoke-bernalstat:
	$(MAKE) -C "$(HERE)/bernalstat" smoke
run-smoke-dipole_Sq:
	$(MAKE) -C "$(HERE)/dipole_Sq" smoke

run-scaling-multipole:
	$(MAKE) -C "$(HERE)/multipole" scaling
run-scaling-bernalstat:
	$(MAKE) -C "$(HERE)/bernalstat" scaling
run-scaling-dipole_Sq:
	$(MAKE) -C "$(HERE)/dipole_Sq" scaling

run-polars-multipole:
	$(MAKE) -C "$(HERE)/multipole" polars
run-polars-bernalstat:
	$(MAKE) -C "$(HERE)/bernalstat" polars
run-polars-dipole_Sq:
	$(MAKE) -C "$(HERE)/dipole_Sq" polars

core-all: $(CORE_RUNS)

smoke-all: $(SMOKE_RUNS)

scaling-all: $(SCALING_RUNS)

polars-all: $(POLAR_RUNS)

tables-smoke:
	$(PY) "$(HERE)/summarize_results.py" --suite smoke \
		-o "$(HERE)/tables" -f "$(HERE)/figures"

# Prefer live exporter results; if missing, materialize stubs from tracked CSVs.
tables-paper:
	@if ! ls "$(HERE)"/multipole/results/*.tsv >/dev/null 2>&1; then \
	  echo "no live results; materializing from docs/tables/*_paper.csv"; \
	  $(PY) "$(HERE)/materialize_results_from_tables.py"; \
	fi
	$(PY) "$(HERE)/summarize_results.py" --suite paper \
		-o "$(HERE)/tables" -f "$(HERE)/figures"

# Rebuild figures only from tracked CSVs (no result stubs required).
figures-paper:
	$(PY) "$(HERE)/replot_paper_figures.py" \
		-t "$(HERE)/tables" -f "$(HERE)/figures"

materialize-results:
	$(PY) "$(HERE)/materialize_results_from_tables.py"

clean-summary:
	rm -rf "$(HERE)/tables" "$(HERE)/figures"

clean-materialized:
	rm -f "$(HERE)"/multipole/results/*.tsv \
		"$(HERE)"/bernalstat/results/*.csv \
		"$(HERE)"/dipole_Sq/results/*.tsv
