#!/usr/bin/env python3
"""Exploratory fingerprint scan for dipole S(q) (optional; paper tables use -e dipole_Sq).

Usage::

    poetry run python docs/dipole_Sq/fingerprint.py --suite rahman --mode grid --hkl-max 24
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from genice3.genice import GenIce3
from genice3.plugin import safe_import

from genice3_validate.exporter.dipole_Sq import (
    dipole_structure_factor,
    miller_grid,
)
from genice3_validate.exporter.multipole import molecular_dipoles

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent
DEFAULT_CKPT = DOCS / "rahman" / "checkpoints"
DEFAULT_OUT = HERE / "fingerprint_out"

RAHMAN_IDS = ("R0", "R5k", "R10k", "R15k", "R20k", "R159k")


def load_rahman(case_id: str, ckpt_dir: Path, rep: int = 16) -> GenIce3:
    sys.path.insert(0, str(DOCS))
    from rahman_ladder import load_genice_from_digraph  # noqa: WPS433

    path = ckpt_dir / f"{case_id}.edges"
    if not path.is_file():
        raise FileNotFoundError(path)
    return load_genice_from_digraph(path, rep=rep)


def generate_ice(lattice: str, rep: int, seed: int = 1, **uc_kwargs: Any) -> GenIce3:
    uc = safe_import("unitcell", lattice).UnitCell(**uc_kwargs)
    genice = GenIce3(
        seed=seed,
        replication_matrix=np.diag([rep, rep, rep]).astype(int),
    )
    genice.unitcell = uc
    return genice


def unitcell_order_hkl(rep: int, n_uc: int = 3) -> np.ndarray:
    rows: list[tuple[int, int, int]] = []
    for h in range(0, n_uc + 1):
        for k in range(0, n_uc + 1):
            for l in range(0, n_uc + 1):
                if h == 0 and k == 0 and l == 0:
                    continue
                rows.append((h * rep, k * rep, l * rep))
    return np.asarray(rows, dtype=int)


def evaluate_case(genice: GenIce3, hkl: np.ndarray, *, chunk: int = 256) -> dict[str, Any]:
    mu = molecular_dipoles(genice)
    pos = np.asarray(genice.lattice_sites, dtype=float)
    t0 = time.perf_counter()
    S = dipole_structure_factor(pos, mu, hkl, chunk=chunk)
    return {
        "n": int(mu.shape[0]),
        "net_dipole_norm": float(np.linalg.norm(mu.sum(axis=0))),
        "hkl": hkl,
        "S": S,
        "elapsed_s": time.perf_counter() - t0,
    }


def _to_jsonable(obj: Any) -> Any:
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, dict):
        return {k: _to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_jsonable(v) for v in obj]
    return obj


def write_case_csv(path: Path, hkl: np.ndarray, S: np.ndarray) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["h", "k", "l", "S"])
        for (h, k, l), s in zip(hkl, S, strict=True):
            w.writerow([int(h), int(k), int(l), f"{float(s):.8g}"])


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cases", default="R0,R5k,R159k")
    p.add_argument("--suite", choices=("rahman",), default=None)
    p.add_argument("--ckpt-dir", type=Path, default=DEFAULT_CKPT)
    p.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    p.add_argument("--rep", type=int, default=16)
    p.add_argument("--hkl-max", type=int, default=32)
    p.add_argument("--mode", choices=("uc-bragg", "grid"), default="uc-bragg")
    p.add_argument("--chunk", type=int, default=256)
    p.add_argument("--fingerprint-from", default="R0")
    p.add_argument("--top", type=int, default=15)
    return p.parse_args()


def load_case(case_id: str, args: argparse.Namespace) -> GenIce3:
    if case_id in RAHMAN_IDS or case_id.startswith("R"):
        return load_rahman(case_id, args.ckpt_dir, rep=args.rep)
    if case_id == "A1":
        return generate_ice("1h", args.rep, seed=1)
    if case_id == "B1":
        g = GenIce3(
            seed=1,
            pol_loop_1=0,
            pol_loop_2=0,
            replication_matrix=np.diag([args.rep] * 3).astype(int),
        )
        g.unitcell = safe_import("unitcell", "11i").UnitCell(type=1)
        return g
    raise KeyError(case_id)


def main() -> None:
    args = parse_args()
    cases = list(RAHMAN_IDS) if args.suite == "rahman" else [
        c.strip() for c in args.cases.split(",") if c.strip()
    ]
    if args.mode == "uc-bragg":
        hkl = unitcell_order_hkl(args.rep, n_uc=max(1, args.hkl_max // args.rep))
    else:
        hkl = miller_grid(args.hkl_max, include_negative=False)

    print(
        f"Evaluating {len(hkl)} q-points (mode={args.mode}, hkl_max={args.hkl_max}) "
        f"for cases {cases}",
        flush=True,
    )
    args.out_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, dict[str, Any]] = {}

    for case_id in cases:
        print(f"\n--- loading {case_id} ---", flush=True)
        genice = load_case(case_id, args)
        ev = evaluate_case(genice, hkl, chunk=args.chunk)
        results[case_id] = ev
        write_case_csv(args.out_dir / f"{case_id}.csv", hkl, ev["S"])
        print(
            f"{case_id}: N={ev['n']} |p|={ev['net_dipole_norm']:.3e} "
            f"elapsed={ev['elapsed_s']:.2f}s maxS={ev['S'].max():.4g}",
            flush=True,
        )

    fp = args.fingerprint_from
    if fp not in results:
        raise SystemExit(f"fingerprint case {fp} not among computed cases")
    top_idx = np.argsort(-results[fp]["S"])[: args.top]
    top_hkl = hkl[top_idx]

    print("\n========== Fingerprint peaks (from %s) ==========" % fp)
    print(f"{'hkl':>14s}" + "".join(f"{c:>14s}" for c in cases))
    rows_out: list[list[Any]] = []
    for i in top_idx:
        h, k, l = map(int, hkl[i])
        vals = [results[c]["S"][i] for c in cases]
        print(f"({h:3d},{k:3d},{l:3d})" + "".join(f"{v:14.4g}" for v in vals))
        rows_out.append([h, k, l, *vals])

    print("\n========== Diffuse background (median S) ==========")
    for c in cases:
        print(f"  {c}: median={np.median(results[c]['S']):.4g}")

    summary = {
        "mode": args.mode,
        "hkl_max": args.hkl_max,
        "rep": args.rep,
        "cases": cases,
        "fingerprint_from": fp,
        "top_hkl": top_hkl.tolist(),
        "top_S": {c: results[c]["S"][top_idx].tolist() for c in cases},
        "median_S": {c: float(np.median(results[c]["S"])) for c in cases},
        "max_S": {c: float(np.max(results[c]["S"])) for c in cases},
    }
    (args.out_dir / "summary.json").write_text(
        json.dumps(_to_jsonable(summary), indent=2) + "\n", encoding="utf-8"
    )
    with (args.out_dir / "fingerprint_compare.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["h", "k", "l", *cases])
        for row in rows_out:
            w.writerow(row)
    print(f"\nWrote {args.out_dir / 'summary.json'}")


if __name__ == "__main__":
    main()
