# Homogeneity Diagnostics for Hydrogen-Disordered Ice

This repository accompanies the paper on **how to verify that a hydrogen-disordered
ice structure is not only ice-rule compliant but also statistically homogeneous
across multiple length scales**.

In simulations of ice, satisfying the Bernal-Fowler ice rules is necessary, but
it is not sufficient. A structure can obey the local rules and still retain
artificial polarization, medium-range orientational bias, or reciprocal-space
signatures of residual ordering. The purpose of this project is to distinguish
such incompletely randomized structures from genuinely disordered reference
states.

The paper therefore introduces three complementary diagnostics:

- local motif statistics against ideal ice-rule expectations,
- multipole fingerprints of molecular dipole arrangements,
- dipole structure-factor residuals that reveal periodic order invisible to
  real-space averages.

These criteria are meant to probe different physical length scales, so they are
**not interchangeable**. A structure that passes all of them is treated as a
rigorously validated disordered reference, against which ordered, polarized, or
partially relaxed configurations can be compared.

## What This Repository Contains

This repository provides the manuscript sources, analysis workflows, and
figure/table generation used in the paper. The GenIce3 exporters themselves are
treated as external dependencies and are not maintained here.

| Component | Role | Location |
|------|------|-----------|
| `multipole` | Dipole / quadrupole / octupole fingerprints relative to independent-orientation baselines | [docs/multipole](docs/multipole/) |
| `bernalstat` | Fragment orientation histograms against BernalAtlas ideal statistics | [docs/bernalstat](docs/bernalstat/) |
| `dipole_Sq` | Dipole structure factor and Bragg-residual diagnostics in reciprocal space | [docs/dipole_Sq](docs/dipole_Sq/) |

The validation exporters are installed from external repositories, and
`bernalstat` is provided through
[genice3-bernalstat](https://github.com/vitroid/genice3-bernalstat). Its
reference atlas data comes from
[BernalAtlas](https://github.com/vitroid/BernalAtlas).

Homodromic-cycle decomposition (`cycdecomp` / `cycvort`) is intentionally kept
separate in [genice3-cycdecomp](https://github.com/vitroid/genice3-cycdecomp).
Directed simple-cycle counts (`hcycle`) are also outside this repository and
should be taken from `genice3-bernalstat` directly when needed.

## Paper and Reproducibility

- Manuscript source: [`manuscript/paper.tex`](manuscript/paper.tex)
- Documentation index: [`docs/README.md`](docs/README.md)
- Shared test cases: [`docs/cases.yaml`](docs/cases.yaml)
- Cross-method summary: [`docs/tables/Table_validation_paper.md`](docs/tables/Table_validation_paper.md)

Paper tables and figures can be regenerated from the workflows under `docs/`,
including the `tables-smoke` and `tables-paper` targets.
The analyzer packages (`genice3-validate`, `genice3-bernalstat`, BernalAtlas)
are separate dependencies used by those workflows.

## External Dependencies

Keep the validation-exporter package as a separate sibling repository rather
than storing it inside this project, and add it to the local environment as a
Poetry path dependency from `../genice3-validate`.

To use `bernalstat`, prepare the companion repositories
`genice3-bernalstat` and `BernalAtlas` as sibling directories, together with
their required Python dependencies.

For work on this repository itself, set up the local Python environment with the
project's package manager before regenerating manuscript artifacts.

## License

MIT
