#!/usr/bin/env python3
"""Generate the motif topology figure used in the manuscript."""

from __future__ import annotations

import argparse
from math import cos, pi, sin
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica Neue", "Helvetica", "DejaVu Sans"],
        "font.size": 8,
        "axes.labelsize": 9,
        "legend.fontsize": 8,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "mathtext.fontset": "custom",
        "mathtext.rm": "Arial",
        "mathtext.it": "Arial:italic",
        "mathtext.bf": "Arial:bold",
        "svg.fonttype": "none",
        "axes.unicode_minus": False,
    }
)


def _hexagon_graph() -> nx.Graph:
    g = nx.Graph()
    g.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)])
    return g


def _wurtzitane_graph() -> nx.Graph:
    g = nx.Graph()
    g.add_edges_from(
        [
            (0, 1),
            (1, 2),
            (2, 3),
            (3, 4),
            (4, 5),
            (5, 0),
            (6, 7),
            (7, 8),
            (8, 9),
            (9, 10),
            (10, 11),
            (11, 6),
            (0, 6),
            (2, 8),
            (4, 10),
        ]
    )
    return g


def _adamantane_graph() -> nx.Graph:
    g = nx.Graph()
    g.add_edges_from(
        [
            (0, 1),
            (1, 2),
            (2, 3),
            (3, 4),
            (4, 5),
            (5, 0),
            (0, 6),
            (2, 7),
            (4, 8),
            (6, 9),
            (7, 9),
            (8, 9),
        ]
    )
    return g


def _small_barrelan_graph() -> nx.Graph:
    g = nx.Graph()
    g.add_edges_from(
        [
            (0, 1),
            (1, 2),
            (2, 3),
            (0, 4),
            (4, 5),
            (5, 3),
            (0, 6),
            (6, 7),
            (7, 3),
        ]
    )
    return g


def _regular_polygon(n: int, *, radius: float = 1.0, phase: float = 0.0) -> dict[int, tuple[float, float]]:
    return {
        i: (
            radius * cos(phase + 2.0 * pi * i / n),
            radius * sin(phase + 2.0 * pi * i / n),
        )
        for i in range(n)
    }


def _center_scale(
    pos: dict[int, tuple[float, float]], *, scale: float = 1.0
) -> dict[int, tuple[float, float]]:
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)
    return {node: ((x - cx) * scale, (y - cy) * scale) for node, (x, y) in pos.items()}


def _euler_matrix(ax: float, ay: float, az: float) -> np.ndarray:
    cx, sx = np.cos(ax), np.sin(ax)
    cy, sy = np.cos(ay), np.sin(ay)
    cz, sz = np.cos(az), np.sin(az)
    rx = np.array([[1.0, 0.0, 0.0], [0.0, cx, -sx], [0.0, sx, cx]])
    ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]])
    rz = np.array([[cz, -sz, 0.0], [sz, cz, 0.0], [0.0, 0.0, 1.0]])
    return rz @ ry @ rx


def _project_best_3d(pos3: dict[int, np.ndarray]) -> dict[int, tuple[float, float]]:
    nodes = sorted(pos3)
    arr = np.array([pos3[n] for n in nodes], dtype=float)
    arr -= arr.mean(axis=0)
    best: dict[int, tuple[float, float]] | None = None
    best_span = -1.0
    for ax in np.deg2rad([-20, -10, 0, 10, 20]):
        for ay in np.deg2rad([-25, -15, -5, 5, 15, 25]):
            for az in np.deg2rad([-15, -5, 5, 15]):
                rot = arr @ _euler_matrix(ax, ay, az).T
                cand = {n: (float(rot[i, 0]), float(rot[i, 1])) for i, n in enumerate(nodes)}
                xs = [p[0] for p in cand.values()]
                ys = [p[1] for p in cand.values()]
                span = min(max(xs) - min(xs), max(ys) - min(ys))
                if span > best_span:
                    best = cand
                    best_span = span
    assert best is not None
    return _center_scale(best, scale=1.0)


def _spring_layout_2d(graph: nx.Graph, *, seed: int, k: float | None = None) -> dict[int, tuple[float, float]]:
    pos = nx.spring_layout(graph, seed=seed, k=k, iterations=300)
    return _center_scale({n: (float(x), float(y)) for n, (x, y) in pos.items()}, scale=1.15)


def _spring_layout_3d(graph: nx.Graph, *, seed: int) -> dict[int, tuple[float, float]]:
    pos3 = nx.spring_layout(graph, dim=3, seed=seed, k=1.1, iterations=400, scale=1.0)
    return _project_best_3d({n: np.asarray(v, dtype=float) for n, v in pos3.items()})


PANELS: list[tuple[str, nx.Graph, str, int]] = [
    ("(a) hexagon", _hexagon_graph(), "regular", 1),
    ("(b) wurtzitane", _wurtzitane_graph(), "spring3d", 2),
    ("(c) adamantane", _adamantane_graph(), "spring2d", 3),
    ("(d) small-barrelan", _small_barrelan_graph(), "spring2d", 5),
]


def _layout_for(kind: str, graph: nx.Graph, seed: int) -> dict[int, tuple[float, float]]:
    if kind == "regular":
        return _regular_polygon(graph.number_of_nodes(), radius=0.82, phase=pi / 6.0)
    if kind == "spring3d":
        return _spring_layout_3d(graph, seed=seed)
    return _spring_layout_2d(graph, seed=seed, k=0.75 / max(graph.number_of_nodes() ** 0.5, 1.0))


def _draw_panel(ax: plt.Axes, title: str, graph: nx.Graph, kind: str, seed: int) -> None:
    pos = _layout_for(kind, graph, seed)
    ax.text(
        0.02,
        0.98,
        title,
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=8,
        fontweight="bold",
    )
    nx.draw_networkx_edges(graph, pos, ax=ax, width=1.4, edge_color="#4d4d4d")
    nx.draw_networkx_nodes(
        graph,
        pos,
        ax=ax,
        node_size=90,
        node_color="#2166ac",
        edgecolors="#2166ac",
        linewidths=0.0,
    )
    xs = [xy[0] for xy in pos.values()]
    ys = [xy[1] for xy in pos.values()]
    pad = 0.28
    ax.set_xlim(min(xs) - pad, max(xs) + pad)
    ax.set_ylim(min(ys) - pad, max(ys) + pad)
    ax.set_aspect("equal")
    ax.axis("off")


def export_figure(fig: plt.Figure, output: Path) -> None:
    stem = output.with_suffix("")
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".pdf"), format="pdf", bbox_inches="tight")
    fig.savefig(stem.with_suffix(".png"), format="png", dpi=300, bbox_inches="tight")
    fig.savefig(stem.with_suffix(".svg"), format="svg", bbox_inches="tight")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "figures" / "Figure_motifs_paper",
        help="Output stem or path.",
    )
    args = parser.parse_args()

    fig, axes = plt.subplots(2, 2, figsize=(3.37, 3.5))
    for ax, (title, graph, kind, seed) in zip(axes.ravel(), PANELS, strict=True):
        _draw_panel(ax, title, graph, kind, seed)
    fig.subplots_adjust(left=0.04, right=0.98, top=0.98, bottom=0.04, wspace=0.12, hspace=0.14)
    export_figure(fig, args.output)
    plt.close(fig)
    print(f"wrote {args.output.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()
