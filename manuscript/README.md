# Manuscript (LaTeX / REVTeX)

Build driver: **[`MYT2026.tex`](MYT2026.tex)** (AIP `revtex4-1`, JCP options).
Body text is split by section under **[`sections/`](sections/)** and pulled in with `\input` (not `\include`, so no forced page breaks).

LaTeX manuscript in this directory is the source of truth for the paper text.

## Layout

| Path | Role |
|------|------|
| `MYT2026.tex` | Preamble, front matter (title/abstract), `\input` of sections, bibliography (default: reprint) |
| `MYT2026-preprint.tex` | Thin driver that sets `\PaperFormat{preprint}` and `\input`s `MYT2026.tex` |
| `sections/introduction.tex` | Introduction |
| `sections/methods.tex` | Computational Methods |
| `sections/results.tex` | Results and Discussion |
| `sections/conclusions.tex` | Conclusions |
| `sections/acknowledgments.tex` | Acknowledgments |
| `sections/data_availability.tex` | Data Availability |
| `sections/appendix_bernalstat.tex` | Appendix (local HB patterns) |
| `../refs.bib` | Paperpile BibTeX sync target at repo root (**do not hand-edit**) |
| `../refs-extra.bib` | Manual / one-off entries safe from Paperpile overwrite |
| `gen_tables.py` | Builds `tables/*.tex` from `../docs/tables/*_paper.csv` |
| `tables/` | Generated table fragments (`make tables`) |

Figures are not copied here; `\includegraphics` points at `../docs/figures/`. Regenerate figures/CSV with:

```bash
cd ../docs && make tables-paper
```

## Build

```bash
cd manuscript
make pdf          # reprint + preprint (MYT2026.pdf, MYT2026-preprint.pdf)
make reprint      # two-column journal-like → MYT2026.pdf
make preprint     # single-column AIP preprint → MYT2026-preprint.pdf
make tables       # CSV → tables/*.tex only
make clean
```

Needs a TeX Live / MacTeX with `revtex4-1`, `natbib`, `graphicx`. If `pdflatex` is not on `PATH`, the Makefile searches `/Library/TeX/texbin` and common TeX Live install paths, then prepends that `bin` directory to `PATH` so `latexmk` can run `bibtex` and `kpsewhich` as well.

## Paperpile

1. Workflows → BibTeX Export → sync to `refs.bib` at the **repository root** (GitHub or Drive). Prefer a manuscript-only **label** filter (not the whole library).
2. Fix cite keys in Paperpile Settings → LaTeX and BibTeX.
3. Cite in the text with `\cite{key}` using **exact** keys from `../refs.bib` / `../refs-extra.bib` (e.g. `Hashimoto1989-db`). Put non-synced entries in `../refs-extra.bib`.
4. Agents editing this manuscript must read those `.bib` files before inventing or changing cite keys (see `.cursor/rules/manuscript-citations.mdc`).

## Coauthor workflow

1. Edit the relevant file under `sections/` in Cursor / PR (use `MYT2026.tex` only for front matter / wiring).
2. `make pdf` for review.
3. Merge comments back into the section files.
4. Final journal upload is this PDF / source zip—not a second live Word Doc.
