#!/usr/bin/env python3
"""Export the hexagon ideal class distribution to docs/tables/Table_hexagon_ideal_paper.csv.

Source is the BernalAtlas catalog (sibling checkout, ../BernalAtlas by default).
The CSV is tracked, so manuscript/gen_tables.py can build the appendix table
without the sibling repository being present.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_ATLAS = HERE.parents[1] / "BernalAtlas" / "data" / "hexagon.json"
DEFAULT_OUT = HERE / "tables" / "Table_hexagon_ideal_paper.csv"


def rows_from_atlas(path: Path) -> tuple[list[dict[str, object]], int]:
    stats = json.loads(path.read_text(encoding="utf-8"))["statistics"]
    total = int(stats["total_weight"])
    rows = []
    for pat in stats["patterns"]:
        rows.append(
            {
                "class": pat["canonical_id"],
                "bit_string": pat["bit_string"],
                "multiplicity": pat["multiplicity"],
                "flow_sites": pat["flow_nodes"],
                "weight": pat["frequency"],
                "p_ideal": f"{pat['frequency'] / total:.4f}",
            }
        )
    return rows, total


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-a", "--atlas", type=Path, default=DEFAULT_ATLAS)
    ap.add_argument("-o", "--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()

    rows, total = rows_from_atlas(args.atlas)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {args.out} ({len(rows)} classes, total weight {total})")


if __name__ == "__main__":
    main()
