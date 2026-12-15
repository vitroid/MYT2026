#!/usr/bin/env python3
"""Plot ranked dipole S(q) for the manuscript (Eq. S and R).

Uses paper-scan TSV exports in docs/dipole_Sq/results/ (same hkl_max as tables).
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "dipole_Sq" / "results"
FIG_DIR = HERE / "figures"

CASES = [
    ("R0", "R0 (A)"),
    ("R5k", "R5k"),
    ("R20k", "R20k"),
    ("R159k", "R159k"),
    ("A1", "H"),
]
COLORS = {
    "R0": "#9b2226",
    "R5k": "#ca6702",
    "R20k": "#ee9b00",
    "R159k": "#0a9396",
    "A1": "#1f4e79",
}


def parse_tsv(path: Path) -> tuple[float, list[tuple[int, int, int, float]]]:
    median = float("nan")
    rows: list[tuple[int, int, int, float]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") and "median_S=" in line:
                m = re.search(r"median_S=([0-9.eE+-]+)", line)
                if m:
                    median = float(m.group(1))
                continue
            if line.startswith("#") or line.startswith("rank"):
                continue
            parts = line.strip().split("\t")
            if len(parts) < 5:
                continue
            _, h, k, l, s = parts[:5]
            rows.append((int(h), int(k), int(l), float(s)))
    return median, rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--out", type=Path, default=FIG_DIR / "Figure_Sq_ranked_paper")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(4.2, 3.4), constrained_layout=True)

    ymin = 5e-2
    for case_id, label in CASES:
        median, rows = parse_tsv(RESULTS / f"{case_id}.tsv")
        ranks = np.arange(1, len(rows) + 1, dtype=float)
        S = np.array([r[3] for r in rows], dtype=float)
        # Drop ranks that fall below the plotted window (R0 has only three Bragg peaks).
        keep = S >= ymin
        ax.plot(ranks[keep], S[keep], "o-", ms=3.5, lw=1.2, color=COLORS[case_id], label=label)
        if median >= ymin:
            ax.hlines(median, 1, len(rows), colors=COLORS[case_id], linestyles=":", lw=1.0)
        if case_id == "R0":
            offsets = {
                1: ((6, 2), "left", "bottom"),
                2: ((4, 5), "left", "bottom"),
                3: ((6, -1), "left", "center"),
            }
            for rank, (h, k, l, s) in enumerate(rows[:3], start=1):
                if s < ymin:
                    continue
                xytext, ha, va = offsets.get(rank, ((4, 2), "left", "bottom"))
                ax.annotate(
                    f"({h},{k},{l})",
                    (rank, s),
                    textcoords="offset points",
                    xytext=xytext,
                    ha=ha,
                    va=va,
                    fontsize=7,
                    color=COLORS[case_id],
                )

    ax.set_yscale("log")
    ax.set_ylim(ymin, 1e5)
    ax.set_xlabel("rank")
    ax.set_ylabel(r"$S(\mathbf{q})$")
    ax.set_xticks(range(1, 11))
    handles = [
        Line2D([0], [0], color=COLORS[c], marker="o", lw=1.2, label=lab)
        for c, lab in CASES
    ]
    handles.append(Line2D([0], [0], color="0.3", ls=":", lw=1.0, label="median $S$"))
    ax.legend(handles=handles, frameon=False, fontsize=8, loc="upper right")
    ax.grid(True, axis="y", alpha=0.25, zorder=1)

    for ext in ("pdf", "png", "svg"):
        fig.savefig(f"{args.out}.{ext}", dpi=200)
    plt.close(fig)
    print(f"wrote {args.out}.pdf")


if __name__ == "__main__":
    main()
