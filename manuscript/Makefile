# LaTeX manuscript (REVTeX / JCP).
# Prefer pdflatex already on PATH; else fall back to TeX Live on this machine.
# Default `make pdf` builds both reprint (paper.pdf) and preprint (paper-preprint.pdf).

PYTHON ?= python3
POETRY ?= poetry -C ..
TEX_REPRINT := paper.tex
TEX_PREPRINT := paper-preprint.tex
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
# Deletes: red strikeout; inserts: blue underline. Output: paper-diff.pdf
DIFF_OLD ?= HEAD
DIFF_PDF := paper-diff.pdf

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
	rm -f paper.bbl paper.blg paper.synctex.gz paperNotes.bib
	rm -f paper-preprint.bbl paper-preprint.blg paper-preprint.synctex.gz paper-preprintNotes.bib
	rm -f $(DIFF_PDF) paper-diff.tex paper-diff.aux paper-diff.log paper-diff.out
	rm -f paper-diff.fls paper-diff.fdb_latexmk paper-diff.bbl paper-diff.blg paper-diffNotes.bib
