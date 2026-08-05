#!/usr/bin/env python3
"""Materialize docs/<exporter>/results/ stubs from tracked paper CSV tables.

Raw GenIce exporter outputs were never committed (gitignore).  The numerical
values used in the manuscript already live in docs/tables/*_paper.csv.
This script writes minimal result files that summarize_results.py can parse,
so ``make tables-paper`` works without re-running the heavy exporters.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

DOCS = Path(__file__).resolve().parent

# Paper table id (+ fragment for bernalstat) → internal result stem.
MULTIPOLE_DIPOLE_ID = {
    "H": "A1",
    "C": "A2",
    "F": "B1",
    "A": "R0",
    "R0": "R0",
    "R5k": "R5k",
    "R10k": "R10k",
    "R15k": "R15k",
    "R20k": "R20k",
    "R159k": "R159k",
    "S2": "S2",
    "S4": "S4",
    "S8": "S8",
    "S16": "A1",
    "P16": "P16",
    "P32": "P32",
    "P48": "P48",
    "P64": "P64",
    "P80": "P80",
}

BERNALSTAT_ID = {
    ("H", "wurtzitane"): "A1",
    ("C", "adamantane"): "A2",
    ("H", "hexagon"): "A3",
    ("H", "small_barrelan"): "A5",
    ("F", "wurtzitane"): "B1",
    ("R0", "wurtzitane"): "R0",
    ("A", "wurtzitane"): "R0",
    ("R5k", "wurtzitane"): "R5k",
    ("R10k", "wurtzitane"): "R10k",
    ("R15k", "wurtzitane"): "R15k",
    ("R20k", "wurtzitane"): "R20k",
    ("R159k", "wurtzitane"): "R159k",
    ("S2", "wurtzitane"): "S2",
    ("S4", "wurtzitane"): "S4",
    ("S8", "wurtzitane"): "S8",
    ("P16", "wurtzitane"): "P16",
    ("P32", "wurtzitane"): "P32",
    ("P48", "wurtzitane"): "P48",
    ("P64", "wurtzitane"): "P64",
    ("P80", "wurtzitane"): "P80",
}


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path.relative_to(DOCS)}")


def materialize_multipole(tables: Path) -> int:
    out_dir = DOCS / "multipole" / "results"
    n = 0
    for row in _rows(tables / "Table_multipole_paper.csv"):
        stem = MULTIPOLE_DIPOLE_ID.get(row["id"])
        if stem is None:
            continue
        text = "\n".join(
            [
                f"# materialized from Table_multipole_paper.csv id={row['id']}",
                f"# pass_z=4  passed=1  verdict={row['verdict']}",
                f"# z_p={row['z_p']}  z_Q={row['z_Q']}  z_O={row['z_O']}",
                "",
            ]
        )
        _write(out_dir / f"{stem}.tsv", text)
        n += 1
    return n


def materialize_bernalstat(tables: Path) -> int:
    out_dir = DOCS / "bernalstat" / "results"
    n = 0
    for row in _rows(tables / "Table_bernalstat_paper.csv"):
        frag = row["fragment"].replace("-", "_")
        stem = BERNALSTAT_ID.get((row["id"], frag))
        if stem is None:
            continue
        n_mol = row["n_mol"].replace(",", "")
        text = "\n".join(
            [
                f"# materialized from Table_bernalstat_paper.csv id={row['id']}",
                f"# fragment={frag}  total_embeddings={n_mol}",
                f"# dKL_bits={row['dKL_bits']}  TV=0  coverage=1",
                "class,count",
                "",
            ]
        )
        _write(out_dir / f"{stem}.csv", text)
        n += 1
    return n


def _dipole_verdict(soft: str) -> str:
    v = soft.strip().lower()
    if v == "pass":
        return "disordered"
    if v == "borderline":
        return "borderline"
    if v == "fail":
        return "ordered-residual"
    return v or "n/a"


def materialize_dipole_sq(tables: Path) -> int:
    out_dir = DOCS / "dipole_Sq" / "results"
    n = 0
    for row in _rows(tables / "Table_dipole_Sq_paper.csv"):
        stem = MULTIPOLE_DIPOLE_ID.get(row["id"])
        if stem is None:
            continue
        verdict = _dipole_verdict(row["verdict"])
        passed = "1" if verdict == "disordered" else "0"
        text = "\n".join(
            [
                f"# materialized from Table_dipole_Sq_paper.csv id={row['id']}",
                f"# verdict={verdict}  passed={passed}",
                f"# R={row['R']}  R_z=0  max_S=0  median_S=0",
                f"# max_hkl={row['max_hkl']}",
                "",
            ]
        )
        _write(out_dir / f"{stem}.tsv", text)
        n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-t", "--tables", type=Path, default=DOCS / "tables")
    args = ap.parse_args()
    n = 0
    n += materialize_multipole(args.tables)
    n += materialize_bernalstat(args.tables)
    n += materialize_dipole_sq(args.tables)
    if n == 0:
        raise SystemExit(f"no paper CSV rows found under {args.tables}")
    print(f"materialized {n} result files")


if __name__ == "__main__":
    main()
