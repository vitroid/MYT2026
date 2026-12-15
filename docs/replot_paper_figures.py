#!/usr/bin/env python3
"""Recreate manuscript paper figures from tracked CSV tables."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any

from summarize_results import (
    plot_metric_bars,
    plot_polar_trends,
    plot_rahman_trends,
    plot_size_trends,
)

DOCS = Path(__file__).resolve().parent

PAPER_TO_CASE = {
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


def _parse_float(text: str) -> float:
    return float(text.replace(",", "").strip())


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def build_table(tables_dir: Path) -> dict[str, dict[str, dict[str, Any]]]:
    table: dict[str, dict[str, dict[str, Any]]] = {}

    def ensure(case_id: str) -> dict[str, dict[str, Any]]:
        return table.setdefault(case_id, {})

    for row in _rows(tables_dir / "Table_multipole_paper.csv"):
        case_id = PAPER_TO_CASE[row["id"]]
        ensure(case_id)["multipole"] = {
            "z_p": _parse_float(row["z_p"]),
            "z_Q": _parse_float(row["z_Q"]),
            "z_O": _parse_float(row["z_O"]),
            "verdict": row["verdict"],
        }

    for row in _rows(tables_dir / "Table_dipole_Sq_paper.csv"):
        case_id = PAPER_TO_CASE[row["id"]]
        ensure(case_id)["dipole_Sq"] = {
            "R": _parse_float(row["R"]),
            "max_hkl": row["max_hkl"],
            "verdict": row["verdict"],
        }

    # Several fragments share one case id (hexagon and wurtzitane on H and on the
    # R* stages). The figures report the cage native to the crystal, so wurtzitane
    # wins wherever it is present and later rows never overwrite it.
    for row in _rows(tables_dir / "Table_bernalstat_paper.csv"):
        paper_id = row["id"]
        fragment = row["fragment"]
        case_id = PAPER_TO_CASE.get(paper_id)
        if case_id is None:
            continue
        stored = ensure(case_id).get("bernalstat")
        if stored is not None and stored["fragment"] == "wurtzitane":
            continue
        ensure(case_id)["bernalstat"] = {
            "fragment": fragment,
            "dkl_bits": _parse_float(row["dKL_bits"]),
            "verdict": row["verdict"],
        }

    return table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-t", "--tables", type=Path, default=DOCS / "tables")
    parser.add_argument("-f", "--figures", type=Path, default=DOCS / "figures")
    args = parser.parse_args()

    table = build_table(args.tables)
    args.figures.mkdir(parents=True, exist_ok=True)
    for plotter in (
        plot_metric_bars,
        plot_rahman_trends,
        plot_polar_trends,
        plot_size_trends,
    ):
        out = plotter(table, args.figures, "paper")
        if out is not None:
            print(f"wrote {out}")


if __name__ == "__main__":
    main()
