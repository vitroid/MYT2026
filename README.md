# Homogeneity Tests for Hydrogen-Disordered Ice (MYT2026)

[![SWH](https://archive.softwareheritage.org/badge/swh:1:rel:cbea3487162c42d44e53171c11922039b9bf20c7/)](https://archive.softwareheritage.org/swh:1:rel:cbea3487162c42d44e53171c11922039b9bf20c7;origin=https://github.com/vitroid/MYT2026;visit=swh:1:snp:d69c3bd248ee00950c9c85b8a3da51234e750052)

This repository is packaged as an **Agent-Native Research Artifact** accompanying:

> **Masakazu Matsumoto, Takuma Yagasaki, and Hideki Tanaka**,
> *Homogeneity Tests for Hydrogen-Disordered Ice* (2026).

In simulations of ice, satisfying the Bernal–Fowler ice rules is necessary, but
it is not sufficient. A structure can obey the local rules and still retain
artificial polarization, medium-range orientational bias, or reciprocal-space
signatures of residual ordering. This project introduces three complementary
homogeneity tests spanning distinct length scales:

- **Local hydrogen-bond patterns** (`bernalstat`): fragment orientation
  histograms compared via Kullback–Leibler divergence $D_{\mathrm{KL}}$ against
  Bethe-tree ideal distributions (extending the six-membered-ring test to
  wurtzitane, adamantane, and small-barrelan cages).
- **Hierarchical multipole scores** (`multipole`): dimensionless dipole,
  quadrupole, and octupole norms ($z_P \to z_Q \to z_O$) relative to an
  independent isotropic orientation baseline.
- **Dipole structure factor** (`dipole_Sq`): reciprocal-space Bragg prominence
  $R = \max_{\mathbf{q}} S(\mathbf{q}) / \mathrm{median}_{\mathbf{q}} S(\mathbf{q})$
  revealing periodic residual order invisible to real-space averages.

## Agent-Native Research Artifact Structure

| File | Role |
|---|---|
| [`AGENTS.md`](AGENTS.md) | AI-agent entry point, Source-of-Truth Hierarchy, commands, extension hooks |
| [`claims.yaml`](claims.yaml) | Machine-readable assumptions (`A1`–`A5`), model provenance, claims (`C1`–`C7`), and explicit `non_claims` |
| [`tests/test_claims.py`](tests/test_claims.py) | Stdlib-only automated verification of `C1`–`C7`, fragment combinatorics, and EN/JA manuscript sync |
| [`EXPLORATION.md`](EXPLORATION.md) | Dead ends (retired FRT baseline, two-tier thresholds), numerical pitfalls, and peer-review audit log |
| [`CITATION.cff`](CITATION.cff) | CFF 1.2.0 citation metadata (including Software Heritage SWHID once archived) |
| [`LICENSE`](LICENSE) | Dual license: **MIT** (code/scripts/tests/metadata) + **CC BY 4.0** (manuscripts/figures/prose) |
| [`.github/ISSUE_TEMPLATE/peer-review.yml`](.github/ISSUE_TEMPLATE/peer-review.yml) | Open peer-review Issue template for human and AI reviewers |

## Quick Verification

```bash
# Run all claim, combinatorial, and manuscript-sync assertions (stdlib only, < 2 s)
python3 -m unittest discover -s tests -v

# Regenerate LaTeX tables from tracked paper CSVs
python3 manuscript/gen_tables.py

# Regenerate paper figures from tracked paper CSVs
python3 docs/replot_paper_figures.py -t docs/tables -f docs/figures
```

## What This Repository Contains

| Component | Role | Location |
|---|---|---|
| `multipole` | Dipole / quadrupole / octupole scores relative to independent-orientation baselines | [`docs/multipole`](docs/multipole/) |
| `bernalstat` | Fragment orientation histograms against `BernalAtlas` ideal distributions | [`docs/bernalstat`](docs/bernalstat/) |
| `dipole_Sq` | Dipole structure factor and Bragg prominence in reciprocal space | [`docs/dipole_Sq`](docs/dipole_Sq/) |
| English manuscript | Canonical AIP/JCP LaTeX source (`MYT2026.tex`, `MYT2026-preprint.tex`) | [`manuscript/`](manuscript/) |
| Japanese reading copy | Synchronized LuaLaTeX reading copy (`MYT2026_ja.tex`) | [`manuscript-ja/`](manuscript-ja/) |
| Tracked tables & cases | Paper benchmark CSV/MD tables and case registry | [`docs/tables/`](docs/tables/), [`docs/cases.yaml`](docs/cases.yaml) |

## External Dependencies

Structure generation and raw exporter runs rely on external repositories kept
separate from this paper artifact:

- [GenIce3](https://github.com/genice-dev/GenIce3) (tag `3.0b6`, commit `acce2431`, `genice-core` 1.6.1)
- [genice3-validate](https://github.com/vitroid/genice3-validate) (commit `d1859f00`, `multipole`, `dipole_Sq`)
- [genice3-bernalstat](https://github.com/vitroid/genice3-bernalstat) (commit `0fa6a447`, `bernalstat`)
- [BernalAtlas](https://github.com/vitroid/BernalAtlas) (commit `4627f033`, ideal fragment distributions)

All tracked paper numbers reside in `docs/tables/*_paper.csv` so tables,
figures, and automated claim verification (`tests/test_claims.py`) run cleanly
without re-executing GenIce3.

## Permanent Archival (Software Heritage)

Release `v1.0` of this repository is permanently archived on **Software Heritage**
under ISO/IEC 18670 persistent identifiers (SWHIDs):

- **Release (`v1.0`)**: [`swh:1:rel:cbea3487162c42d44e53171c11922039b9bf20c7`](https://archive.softwareheritage.org/swh:1:rel:cbea3487162c42d44e53171c11922039b9bf20c7;origin=https://github.com/vitroid/MYT2026;visit=swh:1:snp:d69c3bd248ee00950c9c85b8a3da51234e750052)
- **Commit (`3f1bc7c`)**: [`swh:1:rev:3f1bc7c237d2046483bb7f6ff9319fb82954026d`](https://archive.softwareheritage.org/swh:1:rev:3f1bc7c237d2046483bb7f6ff9319fb82954026d;origin=https://github.com/vitroid/MYT2026;visit=swh:1:snp:d69c3bd248ee00950c9c85b8a3da51234e750052)
- **Snapshot**: [`swh:1:snp:d69c3bd248ee00950c9c85b8a3da51234e750052`](https://archive.softwareheritage.org/swh:1:snp:d69c3bd248ee00950c9c85b8a3da51234e750052)

## License

Dual-licensed under **MIT** (code, scripts, tests, and structured metadata) and
**CC BY 4.0** (manuscripts, figures, and prose documentation). See
[`LICENSE`](LICENSE) for full text.
