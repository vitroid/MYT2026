#!/usr/bin/env python3
"""Parse docs/<exporter>/results into per-method paper tables and figures.

Usage (from docs/ or via Makefile)::

    poetry run python summarize_results.py --suite smoke
    poetry run python summarize_results.py --suite paper -o tables -f figures
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator, NullFormatter

_R_INF_CUTOFF = 1.0e20


def _clean_narrow_log_yaxis(ax: Any) -> None:
    """Format narrow (<2 decades) log y-axes cleanly using 1-2-5 labels."""
    lo, hi = ax.get_ylim()
    if lo <= 0 or hi <= lo or (hi / lo) >= 100.0:
        return

    def _fmt_125(v: float, _pos: int) -> str:
        if v <= 0:
            return ""
        exp = np.floor(np.log10(v))
        mant = round(v / (10.0**exp))
        if mant in (1, 2, 5):
            return f"{v:g}"
        return ""

    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(FuncFormatter(_fmt_125))

DOCS = Path(__file__).resolve().parent

# Results Figs 2–5: 80% of one-column width, 3×1 stack with shared x.
# Type ≈ figure-caption size (REVTeX footnotesize ~8 pt); AIP floor is ≥8 pt.
# Include with width=0.8\linewidth so print size matches this canvas (no rescale).
_AIP_COL_IN = 3.37
_AIP_TEXT_IN = 6.69
_FIG_WIDTH_IN = 0.80 * _AIP_COL_IN
_FS_TICK = 8
_FS_LABEL = 9
_FS_PANEL = 8
_FS_LEGEND = 8
_FS_ANNOT = 8
_FIGSIZE_3x1 = (_FIG_WIDTH_IN, 6.6)
_FIGSIZE_2x2 = (_FIG_WIDTH_IN, _FIG_WIDTH_IN)

plt.rcParams.update(
    {
        "font.size": _FS_TICK,
        "axes.labelsize": _FS_LABEL,
        "legend.fontsize": _FS_LEGEND,
        "xtick.labelsize": _FS_TICK,
        "ytick.labelsize": _FS_TICK,
        "svg.fonttype": "none",
    }
)
# Internal result-file stems → paper-facing metadata.
# paper_id: structure names (H/C/F; S* size ladder; R*/P* unchanged). R0 ≡ A (XIa).
CASE_META: dict[str, dict[str, Any]] = {
    "A1": {
        "paper_id": "H",
        "phase": "Ih",
        "role": "disordered",
        "n_mol": 65536,
        "fragment": "wurtzitane",
        "size_rep": 16,
    },
    "A2": {
        "paper_id": "C",
        "phase": "Ic",
        "role": "disordered",
        "n_mol": 32768,
        "fragment": "adamantane",
    },
    "A3": {
        "paper_id": "H",
        "phase": "Ih",
        "role": "disordered (=H)",
        "n_mol": 65536,
        "fragment": "hexagon",
    },
    "A5": {
        "paper_id": "H",
        "phase": "Ih",
        "role": "disordered (=H)",
        "n_mol": 65536,
        "fragment": "small_barrelan",
    },
    "B1": {
        "paper_id": "F",
        "phase": "XI_f",
        "role": "ordered",
        "n_mol": 65536,
        "fragment": "wurtzitane",
    },
    "S2": {
        "paper_id": "S2",
        "phase": "Ih",
        "role": "size ladder r=2",
        "n_mol": 128,
        "fragment": "wurtzitane",
        "size_rep": 2,
    },
    "S4": {
        "paper_id": "S4",
        "phase": "Ih",
        "role": "size ladder r=4",
        "n_mol": 1024,
        "fragment": "wurtzitane",
        "size_rep": 4,
    },
    "S8": {
        "paper_id": "S8",
        "phase": "Ih",
        "role": "size ladder r=8",
        "n_mol": 8192,
        "fragment": "wurtzitane",
        "size_rep": 8,
    },
    "R0": {
        "paper_id": "R0",
        "phase": "XI_a",
        "role": "Rahman 0 (=A)",
        "n_mol": 65536,
        "fragment": "wurtzitane",
    },
    "R0_hexagon": {
        "paper_id": "R0",
        "phase": "XI_a",
        "role": "Rahman 0 (=A)",
        "n_mol": 65536,
        "fragment": "hexagon",
    },
    "R5k": {
        "paper_id": "R5k",
        "phase": "XI_a",
        "role": "Rahman 5k",
        "n_mol": 65536,
        "fragment": "wurtzitane",
    },
    "R5k_hexagon": {
        "paper_id": "R5k",
        "phase": "XI_a",
        "role": "Rahman 5k",
        "n_mol": 65536,
        "fragment": "hexagon",
    },
    "R10k": {
        "paper_id": "R10k",
        "phase": "XI_a",
        "role": "Rahman 10k",
        "n_mol": 65536,
        "fragment": "wurtzitane",
    },
    "R10k_hexagon": {
        "paper_id": "R10k",
        "phase": "XI_a",
        "role": "Rahman 10k",
        "n_mol": 65536,
        "fragment": "hexagon",
    },
    "R15k": {
        "paper_id": "R15k",
        "phase": "XI_a",
        "role": "Rahman 15k",
        "n_mol": 65536,
        "fragment": "wurtzitane",
    },
    "R15k_hexagon": {
        "paper_id": "R15k",
        "phase": "XI_a",
        "role": "Rahman 15k",
        "n_mol": 65536,
        "fragment": "hexagon",
    },
    "R20k": {
        "paper_id": "R20k",
        "phase": "XI_a",
        "role": "Rahman 20k",
        "n_mol": 65536,
        "fragment": "wurtzitane",
    },
    "R20k_hexagon": {
        "paper_id": "R20k",
        "phase": "XI_a",
        "role": "Rahman 20k",
        "n_mol": 65536,
        "fragment": "hexagon",
    },
    "R159k": {
        "paper_id": "R159k",
        "phase": "XI_a",
        "role": "Rahman 159k",
        "n_mol": 65536,
        "fragment": "wurtzitane",
    },
    "R159k_hexagon": {
        "paper_id": "R159k",
        "phase": "XI_a",
        "role": "Rahman 159k",
        "n_mol": 65536,
        "fragment": "hexagon",
    },
    "P16": {"paper_id": "P16", "phase": "Ih", "role": "polar 16", "n_mol": 65536},
    "P32": {"paper_id": "P32", "phase": "Ih", "role": "polar 32", "n_mol": 65536},
    "P48": {"paper_id": "P48", "phase": "Ih", "role": "polar 48", "n_mol": 65536},
    "P64": {"paper_id": "P64", "phase": "Ih", "role": "polar 64", "n_mol": 65536},
    "P80": {"paper_id": "P80", "phase": "Ih", "role": "polar 80", "n_mol": 65536},
}


def _paper_id(case_id: str) -> str:
    return str(CASE_META.get(case_id, {}).get("paper_id", case_id))


def _figure_label(case_id: str) -> str:
    """Axis/legend labels for control-comparison figures (Fig. metrics).

    R0 is the Rahman-series alias of structure A; when plotted with H/C/F
    (not with R5k...), prefer A. Tables that list R0 with R* keep paper_id R0.
    """
    if case_id == "R0":
        return "A"
    return _paper_id(case_id)


def _kv_floats(line: str) -> dict[str, float]:
    """Parse ``key=value`` tokens from a comment line."""
    out: dict[str, float] = {}
    for m in re.finditer(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([-+0-9.eE]+)", line):
        try:
            out[m.group(1)] = float(m.group(2))
        except ValueError:
            continue
    return out


def _kv_token(line: str, key: str) -> str | None:
    m = re.search(rf"\b{re.escape(key)}=(\S+)", line)
    return m.group(1) if m else None


def _multipole_cascade(
    z_p: float | None,
    z_Q: float | None,
    z_O: float | None,
    *,
    pass_z: float = 4.0,
) -> tuple[str, bool]:
    """polar → quadrupolar → octupolar → homogeneous (same rule as exporter)."""
    vals = (z_p, z_Q, z_O)
    if any(v is None or not np.isfinite(float(v)) for v in vals):
        return "insufficient", False
    zp, zq, zo = (float(v) for v in vals)  # type: ignore[arg-type]
    if zp > pass_z:
        return "polar", False
    if zq > pass_z:
        return "quadrupolar", False
    if zo > pass_z:
        return "octupolar", False
    return "homogeneous", True


def parse_multipole(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    row: dict[str, Any] = {"exporter": "multipole", "path": str(path)}
    for line in text.splitlines():
        if not line.startswith("#"):
            continue
        if "baseline=" in line:
            continue
        vals = _kv_floats(line)
        if "z_Q=" in line and "z_Q" not in row:
            row["z_Q"] = vals.get("z_Q")
        if "z_O=" in line and "z_O" not in row:
            row["z_O"] = vals.get("z_O")
        if "z_p=" in line and "z_p" not in row:
            row["z_p"] = vals.get("z_p")
        if "pass_z=" in line and "pass_z" not in row:
            row["pass_z"] = vals.get("pass_z")
    pass_z = float(row.get("pass_z") or 4.0)
    verdict, passed = _multipole_cascade(
        row.get("z_p"),
        row.get("z_Q"),
        row.get("z_O"),
        pass_z=pass_z,
    )
    row["verdict"] = verdict
    row["passed"] = passed
    return row


def parse_bernalstat(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    row: dict[str, Any] = {"exporter": "bernalstat", "path": str(path)}
    for line in text.splitlines():
        if not line.startswith("#"):
            break
        if "fragment=" in line:
            row["fragment"] = _kv_token(line, "fragment")
            m = re.search(r"total_embeddings=(\d+)", line)
            if m:
                row["n_embeddings"] = int(m.group(1))
        if "dKL_bits=" in line or "dKL_bits= " in line:
            m = re.search(
                r"dKL_bits=\s*([-+0-9.eE]+|inf)\s+TV=\s*([-+0-9.eE]+)",
                line,
            )
            if m:
                row["dkl_bits"] = float("inf") if m.group(1) == "inf" else float(m.group(1))
                row["tv"] = float(m.group(2))
            cov = re.search(r"coverage=\s*([-+0-9.eE]+)", line)
            if cov:
                row["coverage"] = float(cov.group(1))
    dkl = row.get("dkl_bits")
    if dkl is None:
        row["verdict"] = "n/a"
        row["passed"] = False
    elif dkl <= 0.05:
        row["verdict"] = "pass"
        row["passed"] = True
    else:
        row["verdict"] = "fail"
        row["passed"] = False
    return row


def parse_dipole_Sq(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    row: dict[str, Any] = {"border": "dipole_Sq", "path": str(path)}
    for line in text.splitlines():
        if not line.startswith("#"):
            break
        vals = _kv_floats(line)
        if "verdict=" in line:
            row["verdict"] = _kv_token(line, "verdict")
            row["passed"] = _kv_token(line, "passed") == "1"
        if "R=" in line and "R_z=" in line:
            row["R"] = vals.get("R")
            row["R_z"] = vals.get("R_z")
            row["max_S"] = vals.get("max_S")
            row["median_S"] = vals.get("median_S")
        if "max_hkl=" in line:
            m = re.search(r"max_hkl=\((-?\d+),(-?\d+),(-?\d+)\)", line)
            if m:
                row["max_hkl"] = f"({m.group(1)},{m.group(2)},{m.group(3)})"
        if "hkl_max=" in line:
            row["hkl_max"] = vals.get("hkl_max")
            row["n_q"] = vals.get("n_q")
    verdict = row.get("verdict")
    if verdict == "disordered":
        row["verdict_soft"] = "pass"
    elif verdict in {"borderline", "ordered-residual"}:
        row["verdict_soft"] = "fail"
    else:
        row["verdict_soft"] = verdict or "n/a"
    return row


PARSERS = {
    "multipole": ("tsv", parse_multipole),
    "bernalstat": ("csv", parse_bernalstat),
    "dipole_Sq": ("tsv", parse_dipole_Sq),
}

# Preferred display order within each method (missing IDs are skipped)
METHOD_CASE_ORDER: dict[str, list[str]] = {
    "multipole": [
        "A1", "A2", "B1", "R0", "R5k", "R10k", "R15k", "R20k", "R159k",
        "S2", "S4", "S8",
        "P16", "P32", "P48", "P64", "P80",
    ],
    "bernalstat": [
        "A1", "A2", "A3", "A5", "B1",
        "S2", "S4", "S8",
        "R0", "R0_hexagon", "R5k", "R5k_hexagon", "R10k", "R10k_hexagon",
        "R15k", "R15k_hexagon", "R20k", "R20k_hexagon", "R159k", "R159k_hexagon",
        "P16", "P32", "P48", "P64", "P80",
    ],
    "dipole_Sq": [
        "A1", "A2", "B1", "R0", "R5k", "R10k", "R15k", "R20k", "R159k",
        "S2", "S4", "S8",
        "P16", "P32", "P48", "P64", "P80",
    ],
}


def collect_by_exporter(suite: str) -> dict[str, dict[str, dict[str, Any]]]:
    """Return ``{exporter: {case_id: metrics}}``."""
    out: dict[str, dict[str, dict[str, Any]]] = {}
    for exporter, (ext, parser) in PARSERS.items():
        base = DOCS / exporter / "results"
        folder = base / "smoke" if suite == "smoke" else base
        if not folder.is_dir():
            continue
        rows: dict[str, dict[str, Any]] = {}
        for path in sorted(folder.glob(f"*.{ext}")):
            case_id = path.stem
            if case_id.startswith("."):
                continue
            rows[case_id] = parser(path)
        if rows:
            out[exporter] = rows
    return out


def collect(suite: str) -> dict[str, dict[str, dict[str, Any]]]:
    """Return ``{case_id: {exporter: metrics}}`` (for figures)."""
    by_exp = collect_by_exporter(suite)
    table: dict[str, dict[str, dict[str, Any]]] = {}
    for exporter, cases in by_exp.items():
        for case_id, metrics in cases.items():
            table.setdefault(case_id, {})[exporter] = metrics
    return table


def _fmt(x: Any, digits: int = 5) -> str:
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, float):
        if not np.isfinite(x):
            return "inf" if np.isinf(x) else "—"
        return f"{x:.{digits}g}"
    return str(x)


def _case_sort_key(case_id: str) -> tuple:
    return (case_id[0], int(re.sub(r"\D", "", case_id) or "0"), case_id)


def _ordered_cases(exporter: str, cases: dict[str, Any]) -> list[str]:
    preferred = METHOD_CASE_ORDER.get(exporter, [])
    ordered = [c for c in preferred if c in cases]
    rest = sorted(set(cases) - set(ordered), key=_case_sort_key)
    return ordered + rest


def _write_md_csv(
    *,
    out_dir: Path,
    stem: str,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / f"{stem}.md"
    csv_path = out_dir / f"{stem}.csv"
    lines = [
        caption,
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
        *["| " + " | ".join(r) + " |" for r in rows],
        "",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows([headers, *rows])
    return md_path


def write_method_tables(
    by_exporter: dict[str, dict[str, dict[str, Any]]],
    out_dir: Path,
    suite: str,
) -> list[Path]:
    """One Markdown/CSV table per exporter; A3/A5 are H+fragment under bernalstat."""
    written: list[Path] = []

    specs: dict[str, tuple[str, list[str], Any]] = {
        "multipole": (
            "Multipole homogeneity: hierarchical z_p → z_Q → z_O "
            "(polar / quadrupolar / octupolar / homogeneous).",
            ["id", "phase", "role", "n_mol", "z_p", "z_Q", "z_O", "verdict"],
            lambda c, m: [
                _paper_id(c),
                CASE_META.get(c, {}).get("phase", "?"),
                CASE_META.get(c, {}).get("role", "?"),
                _n_mol(c),
                _fmt(m.get("z_p")),
                _fmt(m.get("z_Q")),
                _fmt(m.get("z_O")),
                m.get("verdict", "—"),
            ],
        ),
        "bernalstat": (
            "Fragment orientation vs BernalAtlas. "
            "pass if D_KL ≤ 0.05 bit. hexagon / small_barrelan share crystal H; "
            "only the fragment differs.",
            [
                "id",
                "phase",
                "role",
                "fragment",
                "n_mol",
                "dKL_bits",
                "verdict",
            ],
            lambda c, m: [
                _paper_id(c),
                CASE_META.get(c, {}).get("phase", "?"),
                CASE_META.get(c, {}).get("role", "?"),
                m.get("fragment") or CASE_META.get(c, {}).get("fragment") or "—",
                _n_mol(c),
                _fmt(m.get("dkl_bits")),
                m.get("verdict", "—"),
            ],
        ),
        "dipole_Sq": (
            "Dipole structure factor S(q). "
            "Order metric R = max S / median S; pass if R ≤ 20.",
            [
                "id",
                "phase",
                "role",
                "n_mol",
                "R",
                "max_hkl",
                "verdict",
            ],
            lambda c, m: [
                _paper_id(c),
                CASE_META.get(c, {}).get("phase", "?"),
                CASE_META.get(c, {}).get("role", "?"),
                _n_mol(c),
                _fmt(m.get("R")),
                m.get("max_hkl") or "—",
                m.get("verdict_soft") or m.get("verdict", "—"),
            ],
        ),
    }

    for exporter, cases in by_exporter.items():
        if exporter not in specs:
            continue
        caption_tail, headers, row_fn = specs[exporter]
        caption = f"**Table.** `{exporter}` validation (`{suite}`). {caption_tail}"
        rows = [row_fn(c, cases[c]) for c in _ordered_cases(exporter, cases)]
        path = _write_md_csv(
            out_dir=out_dir,
            stem=f"Table_{exporter}_{suite}",
            caption=caption,
            headers=headers,
            rows=rows,
        )
        written.append(path)
    return written


# Control cases for the slim cross-method summary (R*/P*/S* trends → figures).
# Internal keys; paper ids are H, C, F, R0≡A via _paper_id / figure labels.
VALIDATION_SUMMARY_ORDER: list[str] = [
    "A1",
    "A2",
    "B1",
    "R0",
]

# Size ladder: S2/S4/S8 + A1 as S16 (same disordered Ih, seed=1).
SIZE_SERIES: list[tuple[str, float]] = [
    ("S2", 128.0),
    ("S4", 1024.0),
    ("S8", 8192.0),
    ("A1", 65536.0),
]

RAHMAN_SERIES: list[tuple[str, float]] = [
    ("R0", 0.0),
    ("R5k", 5_000.0),
    ("R10k", 10_000.0),
    ("R15k", 15_000.0),
    ("R20k", 20_000.0),
    ("R159k", 159_000.0),
]
POLAR_SERIES: list[tuple[str, float]] = [
    ("P16", 16.0),
    ("P32", 32.0),
    ("P48", 48.0),
    ("P64", 64.0),
    ("P80", 80.0),
]

# One threshold per metric, drawn on the series figures.
SERIES_THRESHOLDS: dict[str, list[tuple[float, str]]] = {
    "z_p": [(4.0, "pass")],
    "z_O": [(4.0, "pass")],
    "z_Q": [(4.0, "pass")],
    "dkl_bits": [(0.05, "pass")],
    "R": [(20.0, "pass")],
}


def write_validation_summary(
    table: dict[str, dict[str, dict[str, Any]]],
    out_dir: Path,
    suite: str,
) -> Path | None:
    """Slim cross-method score table (controls); R*/P* trends are in figures."""
    cases = [c for c in VALIDATION_SUMMARY_ORDER if c in table]
    if not cases:
        cases = sorted(table, key=_case_sort_key)
    if not cases:
        return None
    caption = (
        f"**Table.** Homogeneity validation summary (`{suite}` suite, control structures). "
        "Scores: multipole z_p / z_Q / z_O (cascade), local-HB D_KL "
        "(bits; motif in fragment column), dipole S(q) prominence R. "
        "Rahman (R*) and polarization (P*) trends are plotted separately. "
        "Ids are structure names (H/C/F/A). "
        "n_mol = number of water molecules."
    )
    headers = [
        "id",
        "phase",
        "role",
        "n_mol",
        "fragment",
        "z_p",
        "z_Q",
        "z_O",
        "multipole",
        "dKL_bits",
        "R",
    ]
    rows: list[list[str]] = []
    for c in cases:
        mp = table[c].get("multipole", {})
        bs = table[c].get("bernalstat", {})
        sq = table[c].get("dipole_Sq", {})
        # Control table: R0 is structure A (ordered), not a Rahman checkpoint label.
        if c == "R0":
            pid, phase, role = "A", "XI_a", "ordered"
        else:
            pid = _paper_id(c)
            phase = CASE_META.get(c, {}).get("phase", "?")
            role = CASE_META.get(c, {}).get("role", "?")
        fragment = (
            bs.get("fragment")
            or CASE_META.get(c, {}).get("fragment")
            or "—"
        )
        rows.append(
            [
                pid,
                phase,
                role,
                _n_mol(c),
                str(fragment),
                _fmt(mp.get("z_p")),
                _fmt(mp.get("z_Q")),
                _fmt(mp.get("z_O")),
                mp.get("verdict", "—"),
                _fmt(bs.get("dkl_bits")),
                _fmt(sq.get("R")),
            ]
        )
    return _write_md_csv(
        out_dir=out_dir,
        stem=f"Table_validation_{suite}",
        caption=caption,
        headers=headers,
        rows=rows,
    )


def _n_mol(case_id: str) -> str:
    n = CASE_META.get(case_id, {}).get("n_mol")
    return f"{n:,}" if isinstance(n, int) else "—"


def _draw_threshold_lines(ax: Any, key: str, *, annotate: bool = False) -> None:
    """Draw the threshold of the metric; the label goes in a shared figure legend."""
    styles = {"pass": ("#2a9d8f", "--")}
    for value, label in SERIES_THRESHOLDS.get(key, []):
        color, ls = styles.get(label, ("#666", "--"))
        ax.axhline(value, color=color, ls=ls, lw=1.2, alpha=0.85, zorder=1)
        if annotate:
            ax.text(
                0.99,
                value,
                f" {label}",
                transform=ax.get_yaxis_transform(),
                ha="left",
                va="center",
                fontsize=_FS_ANNOT,
                color=color,
                clip_on=False,
            )


def _threshold_legend_handles() -> list[Line2D]:
    return [
        Line2D([0], [0], color="#2a9d8f", ls="--", lw=1.4, label="threshold"),
    ]


def _stacked_axes(n_panels: int):
    """n×1 stack with shared x; returns (fig, list[ax])."""
    if n_panels == 4:
        fig, axes = plt.subplots(2, 2, figsize=_FIGSIZE_2x2, constrained_layout=True)
        return fig, list(axes.ravel())
    fig, axes = plt.subplots(
        n_panels,
        1,
        figsize=_FIGSIZE_3x1 if n_panels == 3 else (_FIG_WIDTH_IN, 2.2 * n_panels),
        sharex=True,
        constrained_layout=True,
    )
    return fig, list(np.atleast_1d(axes))


def plot_metric_bars(table: dict[str, dict[str, dict[str, Any]]], fig_dir: Path, suite: str) -> Path | None:
    """Bar panels for controls with soft-pass thresholds (3×1, shared category axis).

    Multipole uses max(z_p, z_Q, z_O) so the bar matches the homogeneous rule
    (all three z-scores ≤ pass_z); omitting z_p would hide ferroelectric F.
    """
    cases = [c for c in ("A1", "A2", "B1", "R0") if c in table]
    if not cases:
        cases = sorted(table.keys(), key=_case_sort_key)
    if not cases:
        return None

    fig_dir.mkdir(parents=True, exist_ok=True)
    # key None → synthetic max(z_p, z_Q, z_O)
    metrics = [
        ("bernalstat", "dkl_bits", r"local-pattern $D_{\mathrm{KL}}$ (bit)", True),
        ("multipole", None, r"multipole $\max(z_{P},z_{Q},z_{O})$", True),
        ("dipole_Sq", "R", r"dipole $S(\mathbf{q})$ $R$", True),
    ]
    fig, ax_list = _stacked_axes(3)
    x = np.arange(len(cases))
    labels = [_figure_label(c) for c in cases]
    bar_colors = [
        "#9b2226"
        if str(CASE_META.get(c, {}).get("role", "")).startswith("ordered") or c == "R0"
        else "#1f4e79"
        for c in cases
    ]

    panel_tags = ["(a)", "(b)", "(c)"]
    for i, (ax, (exporter, key, title, logy), tag) in enumerate(
        zip(ax_list, metrics, panel_tags)
    ):
        vals: list[float] = []
        for c in cases:
            if key is None:
                zp = table[c].get(exporter, {}).get("z_p")
                zq = table[c].get(exporter, {}).get("z_Q")
                zo = table[c].get(exporter, {}).get("z_O")
                cand = [
                    float(v)
                    for v in (zp, zq, zo)
                    if v is not None and np.isfinite(float(v))
                ]
                vals.append(max(cand) if cand else float("nan"))
            else:
                v = table[c].get(exporter, {}).get(key)
                vals.append(float(v) if v is not None and np.isfinite(v) else float("nan"))
        thr_key = "z_p" if key is None else key
        inf_mask = [
            (key == "R") and (not np.isfinite(v) or v >= _R_INF_CUTOFF)
            for v in vals
        ]
        normal_vals = [
            v for v, is_inf in zip(vals, inf_mask)
            if not is_inf and np.isfinite(v) and (v > 0 if logy else True)
        ]
        finite = list(normal_vals)
        for thr, _ in SERIES_THRESHOLDS.get(thr_key, []):
            if thr > 0:
                finite.append(thr)
        if logy and finite:
            ymin = min(finite) * 0.5
            ymax = max(finite) * (5.0 if any(inf_mask) else 2.0)
        elif finite:
            lo, hi = min(finite), max(finite)
            pad = 0.08 * (hi - lo if hi > lo else max(abs(hi), 1.0))
            ymin, ymax = max(0.0, lo - pad), hi + pad
        else:
            ymin, ymax = 0.0, 1.0

        plot_vals = [ymax if is_inf else v for v, is_inf in zip(vals, inf_mask)]
        ax.bar(x, plot_vals, color=bar_colors, width=0.7, zorder=2)
        ax.set_xticks(x)
        ax.set_ylabel(title, fontsize=_FS_LABEL)
        ax.tick_params(labelsize=_FS_TICK)
        ax.text(
            0.03,
            0.97,
            tag,
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=_FS_PANEL,
            fontweight="bold",
        )
        if logy and finite:
            ax.set_yscale("log")
            ax.set_ylim(ymin, ymax)
            _clean_narrow_log_yaxis(ax)
        elif finite:
            ax.set_ylim(ymin, ymax)
        for xi, is_inf in zip(x, inf_mask):
            if is_inf:
                ax.plot(
                    [xi],
                    [ymax],
                    marker="^",
                    ms=6,
                    color="#9b2226",
                    zorder=4,
                    clip_on=False,
                )
                ax.annotate(
                    r"$\infty$",
                    xy=(xi, ymax),
                    xytext=(0, -10),
                    textcoords="offset points",
                    ha="center",
                    va="top",
                    fontsize=_FS_ANNOT,
                    color="white",
                    fontweight="bold",
                    zorder=5,
                )
        _draw_threshold_lines(ax, thr_key, annotate=False)
        ax.grid(True, axis="y", alpha=0.25, zorder=1)
        if i == len(ax_list) - 1:
            ax.set_xticklabels(labels, rotation=0, fontsize=_FS_TICK)
        else:
            ax.tick_params(labelbottom=False)

    role_handles = [
        Line2D([0], [0], color="#1f4e79", lw=6, solid_capstyle="butt", label="disordered (H, C)"),
        Line2D([0], [0], color="#9b2226", lw=6, solid_capstyle="butt", label="ordered (F, A)"),
    ]
    fig.legend(
        handles=role_handles + _threshold_legend_handles(),
        loc="outside upper center",
        ncol=2,
        frameon=False,
        fontsize=_FS_LEGEND,
    )
    out = fig_dir / f"Figure_metrics_{suite}"
    for ext in ("pdf", "png", "svg"):
        fig.savefig(f"{out}.{ext}", dpi=180)
    plt.close(fig)
    return Path(f"{out}.pdf")


def _series_metric(
    table: dict[str, dict[str, dict[str, Any]]],
    case_id: str,
    exporter: str,
    key: str,
) -> float:
    v = table.get(case_id, {}).get(exporter, {}).get(key)
    if v is None:
        return float("nan")
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def plot_series_trends(
    table: dict[str, dict[str, dict[str, Any]]],
    fig_dir: Path,
    suite: str,
    *,
    series: list[tuple[str, float]],
    xlabel: str,
    stem: str,
    panels: list[tuple[str, str, str, bool]],
    include_h_at_zero: bool = False,
    series_label: str = "series",
    panel_tag_loc: str = "upper left",
) -> Path | None:
    """Line panels for R* or P* with pass thresholds and disordered-H reference.

    Layout: 3×1 stack with shared x when three panels; 2×2 when four.
    """
    present = [(c, x) for c, x in series if c in table]
    if len(present) < 2:
        return None

    # Need at least one finite value across panels.
    if not any(
        np.isfinite(_series_metric(table, c, exp, key))
        for c, _ in present
        for exp, key, _, _ in panels
    ):
        return None

    fig_dir.mkdir(parents=True, exist_ok=True)
    fig, ax_list = _stacked_axes(len(panels))
    href = {
        key: _series_metric(table, "A1", exp, key)
        for exp, key, _, _ in panels
    }
    show_h_ref = False
    x_span = max((x for _, x in present), default=0.0)
    tag_right = panel_tag_loc == "upper right"

    panel_tags = [f"({chr(ord('a') + i)})" for i in range(len(panels))]
    for i, (ax, (exp, key, ylabel, logy), tag) in enumerate(
        zip(ax_list, panels, panel_tags)
    ):
        xs = [x for _, x in present]
        ys = [_series_metric(table, c, exp, key) for c, _ in present]
        plot_xs, plot_ys = xs, ys
        if include_h_at_zero and "A1" in table:
            hval = href[key]
            if np.isfinite(hval):
                plot_xs = [0.0, *xs]
                plot_ys = [hval, *ys]
        ax.plot(
            plot_xs,
            plot_ys,
            "o-",
            ms=5,
            lw=1.5,
            color="#1f4e79",
            zorder=3,
        )
        href_val = href[key]
        if np.isfinite(href_val):
            show_h_ref = True
            ax.axhline(
                href_val,
                color="#1f4e79",
                ls="-.",
                lw=1.1,
                alpha=0.55,
            )
        if logy:
            finite = [y for y in plot_ys if np.isfinite(y) and y > 0]
            if href_val > 0:
                finite.append(href_val)
            for thr, _ in SERIES_THRESHOLDS.get(key, []):
                if thr > 0:
                    finite.append(thr)
            if finite:
                ax.set_yscale("log")
                ymin = min(finite) * 0.5
                ymax = max(finite) * 2.0
                # If one point (e.g. R0 Bragg R) dwarfs the rest, clip the axis so
                # mid-trajectory decay remains readable; the series is clipped at
                # the top spine (off-scale), with the true value annotated.
                ordered = sorted({y for y in plot_ys if np.isfinite(y) and y > 0})
                if len(ordered) >= 2 and ordered[-1] / ordered[-2] > 50:
                    ymax = ordered[-2] * 5.0
                    i_max = int(np.nanargmax(plot_ys))
                    ax.plot(
                        [plot_xs[i_max]],
                        [ymax],
                        marker="^",
                        ms=6,
                        color="#1f4e79",
                        zorder=4,
                        clip_on=False,
                    )
                    # Keep the off-scale note inside the axes frame (below the top spine).
                    if key == "R" and plot_ys[i_max] >= _R_INF_CUTOFF:
                        note_txt = r"$\infty$ (diverges)"
                    else:
                        mant, exp = f"{plot_ys[i_max]:.1e}".split("e")
                        note_txt = rf"${mant}\times10^{{{int(exp)}}}$ (off scale)"
                    ax.annotate(
                        note_txt,
                        xy=(plot_xs[i_max], ymax),
                        xytext=(14, -10),
                        textcoords="offset points",
                        fontsize=_FS_ANNOT,
                        color="#1f4e79",
                        ha="left",
                        va="top",
                        clip_on=True,
                        zorder=5,
                    )
                ax.set_ylim(ymin, ymax)
                _clean_narrow_log_yaxis(ax)
        else:
            finite = [y for y in plot_ys if np.isfinite(y)]
            if np.isfinite(href_val):
                finite.append(href_val)
            finite.extend(thr for thr, _ in SERIES_THRESHOLDS.get(key, []))
            if finite:
                lo, hi = min(finite), max(finite)
                pad = 0.08 * (hi - lo if hi > lo else max(abs(hi), 1.0))
                ax.set_ylim(lo - pad, hi + pad)
        _draw_threshold_lines(ax, key, annotate=False)
        ax.set_ylabel(ylabel, fontsize=_FS_LABEL)
        ax.tick_params(labelsize=_FS_TICK)
        ax.text(
            0.97 if tag_right else 0.03,
            0.97,
            tag,
            transform=ax.transAxes,
            ha="right" if tag_right else "left",
            va="top",
            fontsize=_FS_PANEL,
            fontweight="bold",
        )
        if x_span >= 1000:
            ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            ax.xaxis.set_major_formatter(
                FuncFormatter(lambda v, _: f"{v/1000:.0f}k" if abs(v) >= 1000 else f"{v:.0f}")
            )
        ax.grid(True, alpha=0.25)
        if i == len(ax_list) - 1:
            ax.set_xlabel(xlabel, fontsize=_FS_LABEL)
        else:
            ax.tick_params(labelbottom=False)

    series_handles = [
        Line2D([0], [0], color="#1f4e79", marker="o", ms=4, lw=1.4, label=series_label),
    ]
    if show_h_ref:
        series_handles.append(
            Line2D([0], [0], color="#1f4e79", ls="-.", lw=1.1, alpha=0.7, label="H (disordered)"),
        )
    fig.legend(
        handles=series_handles + _threshold_legend_handles(),
        loc="outside upper center",
        ncol=2,
        frameon=False,
        fontsize=_FS_LEGEND,
    )
    out = fig_dir / f"{stem}_{suite}"
    for ext in ("pdf", "png", "svg"):
        fig.savefig(f"{out}.{ext}", dpi=180)
    plt.close(fig)
    return Path(f"{out}.pdf")


def plot_rahman_trends(
    table: dict[str, dict[str, dict[str, Any]]], fig_dir: Path, suite: str
) -> Path | None:
    # z_Q (not z_O) drops from the antiferroelectric start; matches the narrative.
    panels = [
        ("bernalstat", "dkl_bits", r"local-pattern $D_{\mathrm{KL}}$ (bit)", True),
        ("multipole", "z_Q", r"multipole $z_{Q}$", False),
        ("dipole_Sq", "R", r"dipole $S(\mathbf{q})$ $R$", True),
    ]
    return plot_series_trends(
        table,
        fig_dir,
        suite,
        series=RAHMAN_SERIES,
        xlabel=r"Rahman cycle count",
        stem="Figure_rahman_trends",
        panels=panels,
        include_h_at_zero=False,
        series_label="R*",
        panel_tag_loc="upper right",
    )


def write_size_scaling_table(
    table: dict[str, dict[str, dict[str, Any]]],
    out_dir: Path,
    suite: str,
) -> Path | None:
    """Four-rung Ih size ladder (S2/S4/S8 + H as S16)."""
    if suite != "paper":
        return None
    rows: list[list[str]] = []
    ref_n = 65536.0
    for case_id, n_mol in SIZE_SERIES:
        if case_id not in table:
            continue
        mp = table[case_id].get("multipole", {})
        bs = table[case_id].get("bernalstat", {})
        sq = table[case_id].get("dipole_Sq", {})
        zcand = [
            float(v)
            for v in (mp.get("z_p"), mp.get("z_Q"), mp.get("z_O"))
            if v is not None and np.isfinite(float(v))
        ]
        zmax = max(zcand) if zcand else float("nan")
        paper = "S16" if case_id == "A1" else _paper_id(case_id)
        rows.append(
            [
                paper,
                f"{int(n_mol):,}",
                _fmt(bs.get("dkl_bits")),
                _fmt(0.05 * (ref_n / float(n_mol))),
                _fmt(zmax),
                mp.get("verdict", "—"),
                _fmt(sq.get("R")),
            ]
        )
    if not rows:
        return None
    return _write_md_csv(
        out_dir=out_dir,
        stem=f"Table_size_scaling_{suite}",
        caption=(
            f"**Table.** Finite-size scaling on disordered Ih (`{suite}`). "
            "Replication r=2,4,8,16 (S16≡H); wurtzitane D_KL and "
            "its N_match-scaled acceptance cutoff D_th; "
            "multipole max(z_p,z_Q,z_O) and cascade verdict; dipole R."
        ),
        headers=[
            "id",
            "n_mol",
            "dKL_bits",
            "dth_bits",
            "z_max",
            "multipole",
            "R",
        ],
        rows=rows,
    )


def plot_size_trends(
    table: dict[str, dict[str, dict[str, Any]]], fig_dir: Path, suite: str
) -> Path | None:
    """Multipole / local-HB / dipole R versus system size N (3×1, shared N axis)."""
    if suite != "paper":
        return None
    series = [(c, n) for c, n in SIZE_SERIES if c in table]
    if len(series) < 2:
        return None

    panels = [
        ("bernalstat", "dkl_bits", r"local-pattern $D_{\mathrm{KL}}$ (bit)", True),
        ("multipole", None, r"multipole $\max(z_{P},z_{Q},z_{O})$", True),
        ("dipole_Sq", "R", r"dipole $S(\mathbf{q})$ $R$", True),
    ]
    fig, ax_list = _stacked_axes(3)
    xs = [n for _, n in series]
    labels = ["S16≡H" if c == "A1" else _paper_id(c) for c, _ in series]
    ref_n = 65536.0

    panel_tags = ["(a)", "(b)", "(c)"]
    for i, (ax, (exporter, key, title, logy), tag) in enumerate(
        zip(ax_list, panels, panel_tags)
    ):
        ys: list[float] = []
        for c, _ in series:
            if key is None:
                mp = table[c].get(exporter, {})
                cand = [
                    float(v)
                    for v in (mp.get("z_p"), mp.get("z_Q"), mp.get("z_O"))
                    if v is not None and np.isfinite(float(v))
                ]
                ys.append(max(cand) if cand else float("nan"))
            else:
                ys.append(_series_metric(table, c, exporter, key))
        ax.plot(xs, ys, "o-", color="#1f4e79", lw=1.5, ms=5, zorder=3)
        n_pts = len(xs)
        for j, (x, y, lab) in enumerate(zip(xs, ys, labels)):
            if not np.isfinite(y):
                continue
            # Keep point labels inside the axes so they do not inflate the
            # figure bbox and shrink the shared panel width.
            if j == 0:
                if exporter == "multipole":
                    xytext, ha, va = (4, -10), "left", "top"
                else:
                    xytext, ha, va = (4, 5), "left", "bottom"
            elif j == n_pts - 1:
                if exporter == "bernalstat":
                    xytext, ha, va = (-2, -8), "right", "top"
                else:
                    xytext, ha, va = (-3, 5), "right", "bottom"
            else:
                xytext, ha, va = (0, 5), "center", "bottom"
            ax.annotate(
                lab,
                (x, y),
                textcoords="offset points",
                xytext=xytext,
                ha=ha,
                va=va,
                fontsize=_FS_ANNOT,
                clip_on=True,
            )
        thr_key = "z_p" if key is None else key
        if exporter == "bernalstat" and key == "dkl_bits":
            styles = {"pass": ("#2a9d8f", "--")}
            for thr, label in SERIES_THRESHOLDS.get(thr_key, []):
                color, ls = styles[label]
                ythr = [thr * (ref_n / float(x)) for x in xs]
                ax.plot(xs, ythr, color=color, ls=ls, lw=1.3, zorder=2)
        else:
            _draw_threshold_lines(ax, thr_key, annotate=False)
        ax.set_xscale("log", base=2)
        ax.set_xticks(xs)
        ax.set_ylabel(title, fontsize=_FS_LABEL)
        ax.tick_params(axis="y", labelsize=_FS_TICK)
        tag_right = exporter == "bernalstat"
        ax.text(
            0.97 if tag_right else 0.03,
            0.97,
            tag,
            transform=ax.transAxes,
            ha="right" if tag_right else "left",
            va="top",
            fontsize=_FS_PANEL,
            fontweight="bold",
        )
        finite = [v for v in ys if np.isfinite(v) and (v > 0 if logy else True)]
        if exporter == "bernalstat" and key == "dkl_bits":
            for thr, _ in SERIES_THRESHOLDS.get(thr_key, []):
                for x in xs:
                    ythr = thr * (ref_n / float(x))
                    if ythr > 0:
                        finite.append(ythr)
        else:
            for thr, _ in SERIES_THRESHOLDS.get(thr_key, []):
                if thr > 0:
                    finite.append(thr)
        if logy and finite:
            ax.set_yscale("log")
            ymin_factor = 0.28 if (exporter == "bernalstat" and key == "dkl_bits") else 0.5
            ax.set_ylim(min(finite) * ymin_factor, max(finite) * 2.0)
            _clean_narrow_log_yaxis(ax)
        elif finite:
            lo, hi = min(finite), max(finite)
            pad = 0.08 * (hi - lo if hi > lo else max(abs(hi), 1.0))
            ax.set_ylim(max(0.0, lo - pad), hi + pad)
        ax.grid(True, alpha=0.25, zorder=1)
        if i == len(ax_list) - 1:
            ax.set_xticklabels([str(int(n)) for n in xs], fontsize=_FS_TICK)
            ax.set_xlabel(r"$N$ (water molecules)", fontsize=_FS_LABEL)
        else:
            ax.tick_params(labelbottom=False)

    fig.legend(
        handles=_threshold_legend_handles(),
        loc="outside upper center",
        ncol=2,
        frameon=False,
        fontsize=_FS_LEGEND,
    )
    out = fig_dir / f"Figure_size_trends_{suite}"
    for ext in ("pdf", "png", "svg"):
        fig.savefig(f"{out}.{ext}", dpi=180)
    plt.close(fig)
    return Path(f"{out}.pdf")


def plot_polar_trends(
    table: dict[str, dict[str, dict[str, Any]]], fig_dir: Path, suite: str
) -> Path | None:
    # z_p leads the multipole cascade under forced polarization.
    panels = [
        ("bernalstat", "dkl_bits", r"local-pattern $D_{\mathrm{KL}}$ (bit)", True),
        ("multipole", "z_p", r"multipole $z_{P}$", False),
        ("dipole_Sq", "R", r"dipole $S(\mathbf{q})$ $R$", True),
    ]
    return plot_series_trends(
        table,
        fig_dir,
        suite,
        series=POLAR_SERIES,
        xlabel=r"polarization index",
        stem="Figure_polar_trends",
        panels=panels,
        include_h_at_zero=True,
        series_label="P* (+H at 0)",
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--suite", choices=("smoke", "paper"), default="smoke")
    ap.add_argument("-o", "--tables", type=Path, default=DOCS / "tables")
    ap.add_argument("-f", "--figures", type=Path, default=DOCS / "figures")
    args = ap.parse_args()

    by_exp = collect_by_exporter(args.suite)
    if not by_exp:
        raise SystemExit(f"no results found for suite={args.suite!r}")

    for path in write_method_tables(by_exp, args.tables, args.suite):
        print(f"wrote {path}")

    table = collect(args.suite)
    summary = write_validation_summary(table, args.tables, args.suite)
    if summary:
        print(f"wrote {summary}")
    bar_fig = plot_metric_bars(table, args.figures, args.suite)
    if bar_fig:
        print(f"wrote {bar_fig}")
    rahman_fig = plot_rahman_trends(table, args.figures, args.suite)
    if rahman_fig:
        print(f"wrote {rahman_fig}")
    polar_fig = plot_polar_trends(table, args.figures, args.suite)
    if polar_fig:
        print(f"wrote {polar_fig}")
    size_tab = write_size_scaling_table(table, args.tables, args.suite)
    if size_tab:
        print(f"wrote {size_tab}")
    size_fig = plot_size_trends(table, args.figures, args.suite)
    if size_fig:
        print(f"wrote {size_fig}")


if __name__ == "__main__":
    main()
