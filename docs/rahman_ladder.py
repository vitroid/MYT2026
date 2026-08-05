#!/usr/bin/env python3
"""Rahman--Stillinger checkpoint ladder for genice3-validate.

Reproduces paper Table 1 rows R0, R5k, R10k, R15k, R20k, R159k from ice XI_a
(``ice11``, 16³, seed=1) — the same protocol as genice3-bernalstat
``rahman_bernalstat.py``.

Modes::

    # 1) Dump digraphs at paper steps (~few minutes; shuffle itself is fast)
    poetry run python docs/rahman_ladder.py dump-digraphs

    # 2) Import bernalstat CSVs from sibling genice3-bernalstat work dir
    poetry run python docs/rahman_ladder.py import-bernalstat

    # 3) Evaluate exporters from dumped digraphs
    poetry run python docs/rahman_ladder.py eval --exporters multipole,bernalstat

    # 4) Shuffle + evaluate in one pass (no digraph files)
    poetry run python docs/rahman_ladder.py run --exporters multipole
"""

from __future__ import annotations

import argparse
import random
import shutil
import sys
import time
from pathlib import Path
from typing import Callable, Iterable

import networkx as nx
import numpy as np
from genice3.genice import GenIce3
from genice3.plugin import safe_import

DOCS = Path(__file__).resolve().parent
REPO = DOCS.parent
DEFAULT_CKPT_DIR = DOCS / "rahman" / "checkpoints"
DEFAULT_BERNAL_WORK = REPO.parent / "genice3-bernalstat" / "rahman_ice11_size16_work"

# Paper Table 1 R-row labels → Rahman cycle count
PAPER_STEPS: dict[str, int] = {
    "R0": 0,
    "R5k": 5_000,
    "R10k": 10_000,
    "R15k": 15_000,
    "R20k": 20_000,
    "R159k": 159_000,
}


def _ensure_bernalstat_src() -> Path:
    src = REPO.parent / "genice3-bernalstat"
    if not (src / "genice3_bernalstat").is_dir():
        raise SystemExit(f"missing sibling genice3-bernalstat at {src}")
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))
    return src


def build_ice11(rep: int) -> GenIce3:
    uc = safe_import("unitcell", "ice11").UnitCell()
    genice = GenIce3(
        pol_loop_1=0,
        pol_loop_2=0,
        replication_matrix=np.diag([rep, rep, rep]).astype(int),
    )
    genice.unitcell = uc
    return genice


def digraph_path(ckpt_dir: Path, case_id: str) -> Path:
    return ckpt_dir / f"{case_id}.edges"


def write_digraph(path: Path, digraph: nx.DiGraph, *, case_id: str, step: int, progress: float, seed: int, rep: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# rahman_checkpoint case={case_id} step={step} progress={progress:.12g} "
        f"seed={seed} rep={rep} n_edges={digraph.number_of_edges()}",
        "# directed edges: u v",
    ]
    for u, v in digraph.edges():
        lines.append(f"{u} {v}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_digraph_edges(path: Path) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        a, b = line.split()
        edges.append((int(a), int(b)))
    if not edges:
        raise ValueError(f"no edges in {path}")
    return edges


def load_genice_from_digraph(path: Path, *, rep: int) -> GenIce3:
    edges = read_digraph_edges(path)
    genice = build_ice11(rep)
    d = genice.digraph
    if d.number_of_nodes() * 2 != len(edges):
        # ice rules: |E| = 2 |V|; allow mismatch only if file is incomplete
        pass
    d.clear_edges()
    d.add_edges_from(edges)
    return genice


def shuffle_to_steps(
    *,
    rep: int,
    seed: int,
    want_steps: Iterable[int],
    on_checkpoint: Callable[[int, float, GenIce3], None],
) -> None:
    """Run Rahman flips; call ``on_checkpoint(step, progress, genice)`` at each wanted step."""
    _ensure_bernalstat_src()
    from genice3_bernalstat import rahman_stillinger as Rahman

    random.seed(seed)
    np.random.seed(seed)
    genice = build_ice11(rep)
    d = genice.digraph
    g = nx.Graph(d)
    g0 = g.number_of_edges()
    if g0 == 0:
        raise SystemExit("empty footprint graph")

    targets = sorted({0, *want_steps})
    next_i = 0

    def progress() -> float:
        return 1.0 - g.number_of_edges() / g0

    if targets[next_i] == 0:
        on_checkpoint(0, 0.0, genice)
        next_i += 1

    steps = 0
    t0 = time.time()
    while next_i < len(targets):
        steps += 1
        cycle = Rahman.six(d, d.number_of_nodes())
        if not cycle:
            continue
        Rahman.invert_cycle(d, cycle, g)
        if steps == targets[next_i]:
            prog = progress()
            print(
                f"checkpoint step={steps} progress={prog:.6f} "
                f"({time.time() - t0:.1f}s)",
                file=sys.stderr,
                flush=True,
            )
            on_checkpoint(steps, prog, genice)
            next_i += 1

    print(f"done shuffle in {time.time() - t0:.1f}s", file=sys.stderr)


def cmd_dump_digraphs(args: argparse.Namespace) -> None:
    step_to_id = {v: k for k, v in PAPER_STEPS.items()}
    want = sorted(PAPER_STEPS.values())

    def on_ckpt(step: int, progress: float, genice: GenIce3) -> None:
        case_id = step_to_id[step]
        path = digraph_path(args.ckpt_dir, case_id)
        write_digraph(
            path,
            genice.digraph,
            case_id=case_id,
            step=step,
            progress=progress,
            seed=args.seed,
            rep=args.rep,
        )
        print(f"  wrote {path}", file=sys.stderr)

    shuffle_to_steps(
        rep=args.rep,
        seed=args.seed,
        want_steps=want,
        on_checkpoint=on_ckpt,
    )


def cmd_import_bernalstat(args: argparse.Namespace) -> None:
    work = args.work_dir
    out = DOCS / "bernalstat" / "results"
    out.mkdir(parents=True, exist_ok=True)
    for case_id, step in PAPER_STEPS.items():
        src = work / f"checkpoint_{step:08d}.csv"
        if not src.is_file():
            raise SystemExit(f"missing {src}")
        dst = out / f"{case_id}.csv"
        shutil.copy2(src, dst)
        print(f"copied {src.name} → {dst}")


def _eval_one(
    genice: GenIce3,
    *,
    exporter: str,
    case_id: str,
    seed: int,
    atlas: Path,
) -> Path:
    if exporter == "multipole":
        from genice3_validate.exporter.multipole import dumps

        text = dumps(genice)
        path = DOCS / "multipole" / "results" / f"{case_id}.tsv"
    elif exporter == "bernalstat":
        # Requires PYTHONPATH=../genice3-bernalstat (re-export)
        from genice3_validate.exporter.bernalstat import dumps

        text = dumps(
            genice,
            graph=str(atlas / "graphs" / "wurtzitane.yaml"),
            atlas=str(atlas / "data" / "wurtzitane.json"),
            mc_samples=0,
        )
        path = DOCS / "bernalstat" / "results" / f"{case_id}.csv"
    elif exporter == "dipole_Sq":
        from genice3_validate.exporter.dipole_Sq import dumps

        text = dumps(genice)
        path = DOCS / "dipole_Sq" / "results" / f"{case_id}.tsv"
    else:
        raise SystemExit(f"unknown exporter: {exporter}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def cmd_eval(args: argparse.Namespace) -> None:
    exporters = [e.strip() for e in args.exporters.split(",") if e.strip()]
    atlas = Path(args.atlas)
    cases = args.cases.split(",") if args.cases else list(PAPER_STEPS)
    for case_id in cases:
        case_id = case_id.strip()
        if case_id not in PAPER_STEPS:
            raise SystemExit(f"unknown case {case_id}; choose from {list(PAPER_STEPS)}")
        path = digraph_path(args.ckpt_dir, case_id)
        if not path.is_file():
            raise SystemExit(f"missing digraph {path}; run dump-digraphs first")
        print(f"loading {path} …", file=sys.stderr, flush=True)
        genice = load_genice_from_digraph(path, rep=args.rep)
        for exporter in exporters:
            t0 = time.time()
            out = _eval_one(
                genice,
                exporter=exporter,
                case_id=case_id,
                seed=args.seed,
                atlas=atlas,
            )
            print(
                f"  {case_id}/{exporter} → {out} ({time.time() - t0:.1f}s)",
                file=sys.stderr,
                flush=True,
            )


def cmd_run(args: argparse.Namespace) -> None:
    """Shuffle once and evaluate selected exporters at each paper step."""
    exporters = [e.strip() for e in args.exporters.split(",") if e.strip()]
    atlas = Path(args.atlas)
    step_to_id = {v: k for k, v in PAPER_STEPS.items()}
    want = sorted(PAPER_STEPS.values())

    def on_ckpt(step: int, progress: float, genice: GenIce3) -> None:
        case_id = step_to_id[step]
        if args.dump_digraphs:
            write_digraph(
                digraph_path(args.ckpt_dir, case_id),
                genice.digraph,
                case_id=case_id,
                step=step,
                progress=progress,
                seed=args.seed,
                rep=args.rep,
            )
        for exporter in exporters:
            t0 = time.time()
            out = _eval_one(
                genice,
                exporter=exporter,
                case_id=case_id,
                seed=args.seed,
                atlas=atlas,
            )
            print(
                f"  {case_id}/{exporter} → {out} ({time.time() - t0:.1f}s)",
                file=sys.stderr,
                flush=True,
            )

    shuffle_to_steps(
        rep=args.rep,
        seed=args.seed,
        want_steps=want,
        on_checkpoint=on_ckpt,
    )


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rep", type=int, default=16)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--ckpt-dir", type=Path, default=DEFAULT_CKPT_DIR)
    p.add_argument(
        "--atlas",
        type=Path,
        default=REPO.parent / "BernalAtlas",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("dump-digraphs", help="Shuffle and write digraph edge lists")
    d.set_defaults(func=cmd_dump_digraphs)

    i = sub.add_parser(
        "import-bernalstat",
        help="Copy checkpoint_*.csv from genice3-bernalstat work dir",
    )
    i.add_argument("--work-dir", type=Path, default=DEFAULT_BERNAL_WORK)
    i.set_defaults(func=cmd_import_bernalstat)

    e = sub.add_parser("eval", help="Evaluate exporters from dumped digraphs")
    e.add_argument(
        "--exporters",
        default="multipole,bernalstat,dipole_Sq",
        help="Comma-separated exporter names",
    )
    e.add_argument(
        "--cases",
        default="",
        help="Comma-separated case IDs (default: all R*)",
    )
    e.set_defaults(func=cmd_eval)

    r = sub.add_parser("run", help="Shuffle + evaluate without requiring digraph files")
    r.add_argument(
        "--exporters",
        default="multipole,bernalstat,dipole_Sq",
    )
    r.add_argument(
        "--dump-digraphs",
        action="store_true",
        help="Also write digraph edge lists at each checkpoint",
    )
    r.set_defaults(func=cmd_run)
    return p


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
