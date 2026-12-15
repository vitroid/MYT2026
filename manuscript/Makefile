# LaTeX manuscript (REVTeX / JCP).
# Prefer pdflatex already on PATH; else fall back to TeX Live on this machine.
# Default `make pdf` builds both reprint (MYT2026.pdf) and preprint (MYT2026-preprint.pdf).

PYTHON ?= python3
POETRY ?= poetry -C ..
TEX_REPRINT := MYT2026.tex
TEX_PREPRINT := MYT2026-preprint.tex
MOTIF_FIG := ../docs/figures/Figure_motifs_paper.pdf
PAPER_FIGS := \
	../docs/figures/Figure_metrics_paper.pdf \
	../docs/figures/Figure_rahman_trends_paper.pdf \
	../docs/figures/Figure_polar_trends_paper.pdf \
	../docs/figures/Figure_size_trends_paper.pdf

# Resolve toolchain once (absolute paths). latexmk also spawns bibtex/kpsewhich,
# so recipes prepend TEXBIN to PATH — not only pdflatex/latexmk.
PDFLATEX := $(shell command -v pdflatex 2>/dev/null)
LATEXMK  := $(shell command -v latexmk 2>/dev/null)
BIBTEX   := $(shell command -v bibtex 2>/dev/null)
ifeq ($(PDFLATEX),)
  TEXBIN   := $(firstword $(wildcard \
    /Library/TeX/texbin \
    /usr/local/texlive/2024/bin/universal-darwin \
    /usr/local/texlive/2023/bin/universal-darwin \
    /usr/local/texlive/2015/bin/x86_64-darwin))
  PDFLATEX := $(TEXBIN)/pdflatex
  LATEXMK  := $(TEXBIN)/latexmk
  BIBTEX   := $(TEXBIN)/bibtex
endif
TEXBIN   ?= $(patsubst %/,%,$(dir $(PDFLATEX)))
ifeq ($(LATEXMK),)
  LATEXMK := $(TEXBIN)/latexmk
endif
ifeq ($(BIBTEX),)
  BIBTEX := $(TEXBIN)/bibtex
endif

LATEXMK_CMD = PATH="$(TEXBIN):$$PATH" "$(LATEXMK)" -pdf -interaction=nonstopmode -halt-on-error \
	-pdflatex="$(PDFLATEX) -interaction=nonstopmode -halt-on-error %O %S"

# Word-like (token-level) diff vs Git revision DIFF_OLD (default: HEAD).
# Deletes: red strikeout; inserts: blue underline. Output: MYT2026-diff.pdf
DIFF_OLD ?= HEAD
DIFF_PDF := MYT2026-diff.pdf

.PHONY: all pdf reprint preprint tables figures clean check-tex diff

all: pdf

check-tex:
	@test -n "$(TEXBIN)" && test -x "$(PDFLATEX)" || (echo "pdflatex not found: $(PDFLATEX)"; exit 1)
	@test -x "$(LATEXMK)" || (echo "latexmk not found: $(LATEXMK)"; exit 1)
	@test -x "$(BIBTEX)" || (echo "bibtex not found: $(BIBTEX)"; exit 1)
	@"$(PDFLATEX)" --version | head -1
	@echo "using TEXBIN=$(TEXBIN)"
	@echo "using LATEXMK=$(LATEXMK)"

tables:
	$(PYTHON) gen_tables.py

$(MOTIF_FIG): ../docs/figure_motifs.py
	$(POETRY) run python docs/figure_motifs.py -o docs/figures/Figure_motifs_paper

$(PAPER_FIGS): ../docs/replot_paper_figures.py ../docs/tables/Table_validation_paper.csv
	$(POETRY) run python docs/replot_paper_figures.py -t docs/tables -f docs/figures

figures: $(MOTIF_FIG) $(PAPER_FIGS)

pdf: reprint preprint

reprint: check-tex tables figures
	$(LATEXMK_CMD) $(TEX_REPRINT)

preprint: check-tex tables figures
	$(LATEXMK_CMD) $(TEX_PREPRINT)

# Token-level (Word-like) diff PDF vs DIFF_OLD (default HEAD / working tree).
diff: check-tex
	PATH="$(TEXBIN):$$PATH" ./latex-word-diff.sh $(DIFF_OLD)

clean:
	-PATH="$(TEXBIN):$$PATH" "$(LATEXMK)" -C $(TEX_REPRINT)
	-PATH="$(TEXBIN):$$PATH" "$(LATEXMK)" -C $(TEX_PREPRINT)
	rm -f MYT2026.bbl MYT2026.blg MYT2026.synctex.gz MYT2026Notes.bib
	rm -f MYT2026-preprint.bbl MYT2026-preprint.blg MYT2026-preprint.synctex.gz MYT2026-preprintNotes.bib
	rm -f $(DIFF_PDF) MYT2026-diff.tex MYT2026-diff.aux MYT2026-diff.log MYT2026-diff.out
	rm -f MYT2026-diff.fls MYT2026-diff.fdb_latexmk MYT2026-diff.bbl MYT2026-diff.blg MYT2026-diffNotes.bib
