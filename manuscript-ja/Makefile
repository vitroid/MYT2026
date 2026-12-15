# Japanese reading copy (LuaLaTeX / luatexja).
# Not for journal submission — nuance check against manuscript/MYT2026.tex.
# Page geometry mirrors AIP/JCP REVTeX preprint (see MYT2026_ja.tex).

TEX := MYT2026_ja.tex
PDF := MYT2026_ja.pdf
POETRY ?= poetry -C ..
MOTIF_FIG := ../docs/figures/Figure_motifs_paper.pdf
PAPER_FIGS := \
	../docs/figures/Figure_metrics_paper.pdf \
	../docs/figures/Figure_rahman_trends_paper.pdf \
	../docs/figures/Figure_polar_trends_paper.pdf \
	../docs/figures/Figure_size_trends_paper.pdf

PDFLATEX := $(shell command -v lualatex 2>/dev/null)
LATEXMK  := $(shell command -v latexmk 2>/dev/null)
BIBTEX   := $(shell command -v bibtex 2>/dev/null)
ifeq ($(PDFLATEX),)
  TEXBIN   := $(firstword $(wildcard \
    /Library/TeX/texbin \
    /usr/local/texlive/2024/bin/universal-darwin \
    /usr/local/texlive/2023/bin/universal-darwin))
  PDFLATEX := $(TEXBIN)/lualatex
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

.PHONY: all pdf figures clean check-tex

all: pdf

check-tex:
	@test -n "$(TEXBIN)" && test -x "$(PDFLATEX)" || (echo "lualatex not found: $(PDFLATEX)"; exit 1)
	@test -x "$(LATEXMK)" || (echo "latexmk not found: $(LATEXMK)"; exit 1)
	@test -x "$(BIBTEX)" || (echo "bibtex not found: $(BIBTEX)"; exit 1)
	@"$(PDFLATEX)" --version | head -1
	@echo "using TEXBIN=$(TEXBIN)"
	@echo "using LATEXMK=$(LATEXMK)"

# HaranoAji OTFs live in ./fonts (project-local; needed by luatexja defaults).
$(MOTIF_FIG): ../docs/figure_motifs.py
	$(POETRY) run python docs/figure_motifs.py -o docs/figures/Figure_motifs_paper

$(PAPER_FIGS): ../docs/replot_paper_figures.py ../docs/tables/Table_validation_paper.csv
	$(POETRY) run python docs/replot_paper_figures.py -t docs/tables -f docs/figures

figures: $(MOTIF_FIG) $(PAPER_FIGS)

pdf: check-tex figures
	@test -f fonts/HaranoAjiMincho-Regular.otf || (echo "Missing fonts/: run scripts/fetch_fonts.sh"; exit 1)
	PATH="$(TEXBIN):$$PATH" OSFONTDIR="$(CURDIR)/fonts:$$OSFONTDIR" \
	  "$(LATEXMK)" -lualatex -interaction=nonstopmode -halt-on-error \
	  -pdflatex="$(PDFLATEX) -interaction=nonstopmode -halt-on-error %O %S" $(TEX)

clean:
	-PATH="$(TEXBIN):$$PATH" "$(LATEXMK)" -C $(TEX)
	rm -f MYT2026_ja.bbl MYT2026_ja.blg MYT2026_ja.synctex.gz
