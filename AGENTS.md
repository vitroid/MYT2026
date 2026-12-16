# AGENTS.md — AI-Agent Entry Point for MYT2026

This repository is structured as an **Agent-Native Research Artifact** for:

> **Masakazu Matsumoto, Takuma Yagasaki, and Hideki Tanaka**, *Homogeneity Tests for Hydrogen-Disordered Ice* (2026).  
> Repository: https://github.com/vitroid/MYT2026

## 1. Source-of-Truth Hierarchy

Treat files in the following authority order when inspecting, auditing, or extending this work:

1. **Executable logic, tracked data tables, & automated assertions**:
   - Tracked paper CSVs (`docs/tables/*_paper.csv`), case registry (`docs/cases.yaml`), aggregation & plotting scripts (`docs/summarize_results.py`, `docs/replot_paper_figures.py`, `docs/plot_Sq_ranked.py`, `docs/figure_motifs.py`, `docs/hexagon_ideal.py`, `docs/rahman_ladder.py`), LaTeX table generator (`manuscript/gen_tables.py`), and the automated verification suite (`tests/test_claims.py`).
   - External sibling dependencies (pinned):
     - `GenIce3` tag `3.0b6` (`acce24310dcef9b4c56ab2b59a6c89d4c59965e4`, with `genice-core` 1.6.1)
     - `genice3-validate` (`d1859f00762aa1036a9f281db5e4f09cbb828811`)
     - `genice3-bernalstat` (`0fa6a447c2d70ab168b0b6686ccaaddc226cb68e`)
     - `BernalAtlas` (`4627f033c21ed9f258908587f12a81be8ac4dcee`)
2. **Machine-readable scientific specification**: `claims.yaml` (assumptions `A1`–`A5`, model provenance `M1`–`M3`, quantitative claims `C1`–`C7`, explicit `non_claims` `NC1`–`NC5`).
3. **Exploration & review record**: `EXPLORATION.md` (dead ends including retired FRT/Hashimoto baseline, numerical pitfalls, parameter boundaries, co-author & evidence-locked audit logs).
4. **Human-readable manuscript renderings**:
   - English canonical submission manuscript: `manuscript/MYT2026.tex`, `manuscript/MYT2026-preprint.tex`, `manuscript/sections/*.tex`, `manuscript/tables/*.tex`.
   - Synchronized Japanese reading copy: `manuscript-ja/MYT2026_ja.tex`, `manuscript-ja/sections/*.tex`, `manuscript-ja/tables/*.tex`.

If any discrepancy is detected between a manuscript (EN or JA) and the code/CSVs/`claims.yaml`, **treat it as a bug** and open a `peer-review` Issue or PR.

## 2. Environment & Verification Commands

- **Claim verification (stdlib only, zero third-party dependencies, `< 2 s`)**: runs cleanly on any fresh clone with Python 3.10+ using tracked `docs/tables/*_paper.csv` and exact pure-Python fragment combinatorics (plus additional raw TSV/CSV assertions whenever local `docs/*/results/` files are present).
- **Figure & table regeneration**: requires Python 3.13 with `numpy` and `matplotlib` (and sibling `GenIce3` / `genice3-validate` / `genice3-bernalstat` / `BernalAtlas` only if re-running structure generation from scratch).
- **Manuscript compilation**: TeX Live (`pdflatex` + `revtex4-1` for EN; `lualatex` + `luatexja` + HaranoAji OTFs for JA).

```bash
# 1. Verify all scientific claims C1..C7, fragment combinatorics, and EN/JA manuscript sync
python3 -m unittest discover -s tests -v

# 2. Regenerate LaTeX tables from tracked CSVs
python3 manuscript/gen_tables.py

# 3. Regenerate paper figures from tracked CSVs (no GenIce re-run needed)
python3 docs/replot_paper_figures.py -t docs/tables -f docs/figures

# 4. Compile English (reprint + preprint) and Japanese PDFs
make -C manuscript pdf
make -C manuscript-ja pdf
```

## 3. Core Assumptions & Explicit Non-Claims

Read `claims.yaml` (`assumptions` and `non_claims`) before extrapolating or citing:

- **Core assumptions**: Defect-free Bernal–Fowler ice rules (`A1`); Bethe-tree independent boundary weights with pure spatial automorphisms (`A2`); independent isotropic unit dipoles in $[-1/2, 1/2)$ for multipole RMS scales (`A3`); non-negative octant $S(\mathbf{q})$ scan excluding $(0,0,0)$ with $hkl_{\max}=\max(6,\lfloor 3r/2\rfloor)$ (`A4`); single-realization empirical cutoffs ($D_{\mathrm{KL}}\le 0.05$\,bit for large-cell wurtzitane, $z\le 4$, $R\le 20$) (`A5`).
- **Parameter / data provenance**: Structures were generated with `GenIce3 3.0b6` (`genice-core 1.6.1`, retained intentionally for bit-exact numerical reproducibility even after stable release). Disordered H/C/S2–S8 used default depolarization (`seed=1`); ordered F/A disabled depolarization (`--pol_loop_1 0 --pol_loop_2 0`); P16–P80 used `1h_unit` with `--target_polarization` and `seed=1235`; Rahman checkpoints R0–R159k were produced from A via `docs/rahman_ladder.py`.
- **Explicit non-claims (do NOT over-extrapolate)**:
  - `NC1`: Empirical cutoffs $z\le 4$ and $R\le 20$ are not multi-seed calibrated $p$-values.
  - `NC2`: R5k hexagon ($0.0461$\,bit) does **not** reproduce the ideal distribution; it is $121\times$ H's hexagon baseline ($3.81\times 10^{-4}$\,bit).
  - `NC3`: The exact $R=20$ crossover between R20k and R159k was not sampled, and R159k has $131{,}071/131{,}072$ bonds flipped ($>99.999\%$, 1 edge unreversed).
  - `NC4`–`NC5`: Bethe-tree weights omit external 3D loop correlations; defect-containing networks (Bjerrum defects) and experimental ice XI domain structures are outside scope.

## 4. Open Extension Hooks (For Forking Agents & Researchers)

1. **Multi-seed ensemble calibration**: Run $M \ge 50$ independent random seeds for disordered Ih/Ic at each system size to derive formal empirical quantiles (e.g., 99th / 99.9th percentiles) for $z_P, z_Q, z_O$, $R$, and fragment-specific $D_{\mathrm{KL}}$.
2. **Finer Rahman–Stillinger sampling & counterexample construction**: Sample intermediate checkpoints between R20k and R159k (e.g., 25k–50k) to locate the exact $R \le 20$ crossover, or construct an explicit synthetic hydrogen-bond network that matches hexagon statistics within sampling noise while exhibiting bias on wurtzitane.
3. **Defect-bearing networks & other ice polymorphs**: Extend the three tests to networks containing Bjerrum L/D defects or additional proton-disordered polymorphs (ice III, V, VI, VII, XII, clathrate hydrates) using `BernalAtlas` cages.
4. **Open peer review**: Submit structured verification reports, counterexamples, or critiques using `.github/ISSUE_TEMPLATE/peer-review.yml`.
