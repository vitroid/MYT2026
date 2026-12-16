"""Automated verification suite for MYT2026 scientific claims and manuscript sync.

Uses Python 3 standard library only so it runs cleanly on any fresh clone
without third-party packages. Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import csv
import itertools
import math
import pathlib
import re
import unittest

try:
    import yaml
except ImportError:
    yaml = None

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
TABLES_CSV_DIR = REPO_ROOT / "docs" / "tables"
EN_DIR = REPO_ROOT / "manuscript"
JA_DIR = REPO_ROOT / "manuscript-ja"

MANUSCRIPT_SECTIONS = [
    "introduction.tex",
    "methods.tex",
    "results.tex",
    "conclusions.tex",
    "acknowledgments.tex",
    "data_availability.tex",
    "appendix_bernalstat.tex",
]

MANUSCRIPT_TABLES = [
    "Table_hexagon_ideal_paper.tex",
    "Table_validation_paper.tex",
    "Table_bernalstat_paper.tex",
    "Table_size_scaling_paper.tex",
    "Table_dipole_Sq_paper.tex",
]


def _load_csv_rows(name: str) -> list[dict[str, str]]:
    path = TABLES_CSV_DIR / name
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _parse_float(raw: str) -> float:
    return float(str(raw).replace(",", "").strip())


def _enumerate_fragment(edges: list[tuple[int, int]]) -> dict[int, tuple[int, int, int, int]]:
    """Pure-Python exact ice-rule enumeration and spatial automorphism reduction.

    Returns {canonical_id: (multiplicity, flow_sites, leaf_sites, weight)}.
    """
    nodes = sorted({v for e in edges for v in e})
    m = len(edges)
    edge_set = {frozenset(e) for e in edges}
    edge_idx = {e: i for i, e in enumerate(edges)}

    auts: list[dict[int, int]] = []
    for perm in itertools.permutations(nodes):
        mapping = dict(zip(nodes, perm))
        if all(frozenset((mapping[u], mapping[v])) in edge_set for u, v in edges):
            auts.append(mapping)

    valid: list[tuple[int, int, int]] = []
    for code in range(1 << m):
        indeg = {v: 0 for v in nodes}
        outdeg = {v: 0 for v in nodes}
        for k, (u, v) in enumerate(edges):
            if ((code >> k) & 1) == 0:
                outdeg[u] += 1
                indeg[v] += 1
            else:
                outdeg[v] += 1
                indeg[u] += 1
        if all(indeg[v] <= 2 and outdeg[v] <= 2 for v in nodes):
            flow = sum(1 for v in nodes if indeg[v] == 1 and outdeg[v] == 1)
            leaf = sum(1 for v in nodes if indeg[v] + outdeg[v] == 1)
            valid.append((code, flow, leaf))

    classes: dict[int, list[tuple[int, int, int]]] = {}
    for code, flow, leaf in valid:
        images = []
        for aut in auts:
            img = 0
            for k, (u, v) in enumerate(edges):
                b = (code >> k) & 1
                du, dv = (u, v) if b == 0 else (v, u)
                au, av = aut[du], aut[dv]
                if (au, av) in edge_idx:
                    k2, b2 = edge_idx[(au, av)], 0
                else:
                    k2, b2 = edge_idx[(av, au)], 1
                if b2:
                    img |= 1 << k2
            images.append(img)
        classes.setdefault(min(images), []).append((code, flow, leaf))

    summary: dict[int, tuple[int, int, int, int]] = {}
    for cid, members in classes.items():
        mult = len(members)
        flow = members[0][1]
        leaf = members[0][2]
        weight = mult * (2**flow) * (3**leaf)
        summary[cid] = (mult, flow, leaf, weight)
    return summary


class TestMYT2026Claims(unittest.TestCase):
    """Verify machine-readable metadata, code-vs-LaTeX sync, and claims C1..C7."""

    def test_00_metadata_and_utf8(self) -> None:
        """All Agent-Native metadata files exist, decode as UTF-8, and lack placeholders."""
        required = [
            "AGENTS.md",
            "claims.yaml",
            "EXPLORATION.md",
            "CITATION.cff",
            "LICENSE",
            "README.md",
            ".github/ISSUE_TEMPLATE/peer-review.yml",
            ".github/ISSUE_TEMPLATE/config.yml",
        ]
        for rel in required:
            fpath = REPO_ROOT / rel
            self.assertTrue(fpath.exists(), f"Missing required file: {rel}")
            raw = fpath.read_text(encoding="utf-8")
            self.assertTrue(raw.strip(), f"Empty required file: {rel}")
            placeholders = re.findall(r"\{\{[A-Z0-9_]+\}\}", raw)
            self.assertEqual(placeholders, [], f"Unfilled placeholders in {rel}: {placeholders}")

        for fname in ("claims.yaml", "CITATION.cff"):
            raw = (REPO_ROOT / fname).read_text(encoding="utf-8")
            if yaml is not None:
                parsed = yaml.safe_load(raw)
                self.assertIsInstance(parsed, dict, f"{fname} did not parse as a YAML mapping")

        claims_raw = (REPO_ROOT / "claims.yaml").read_text(encoding="utf-8")
        for key in ("assumptions:", "models:", "claims:", "non_claims:"):
            self.assertRegex(claims_raw, rf"(?m)^{re.escape(key)}")
        for cid in ("C1", "C2", "C3", "C4", "C5", "C6", "C7"):
            self.assertIn(f"id: {cid}", claims_raw)

    def test_01_code_vs_manuscript_sync(self) -> None:
        """Verify EN/JA TeX parity, absence of stale symbols/verdicts, and parameter sync."""
        tex_paths: list[pathlib.Path] = [
            EN_DIR / "MYT2026.tex",
            JA_DIR / "MYT2026_ja.tex",
        ]
        for sec in MANUSCRIPT_SECTIONS:
            tex_paths.append(EN_DIR / "sections" / sec)
            tex_paths.append(JA_DIR / "sections" / sec)
        for tab in MANUSCRIPT_TABLES:
            tex_paths.append(EN_DIR / "tables" / tab)
            tex_paths.append(JA_DIR / "tables" / tab)

        stale_patterns = [
            (r"z_\{p\}|z_p\b", "stale lowercase z_p"),
            (r"p_\{\\mathrm\{rms\}\}", "stale lowercase p_rms"),
            (r"\\lvert\s*p\\rvert", "stale non-bold |p|"),
            (r"19\s*(?:classes|クラス)", "stale 19 classes for small-barrelan"),
            (r"(?:class|クラス)\s*\$?73\$?", "stale class 73 for small-barrelan"),
            (r"appendix_frt", "retired appendix_frt reference"),
        ]
        for path in tex_paths:
            self.assertTrue(path.exists(), f"Missing manuscript file: {path}")
            txt = path.read_text(encoding="utf-8")
            for pattern, label in stale_patterns:
                self.assertIsNone(
                    re.search(pattern, txt),
                    f"Found {label} in {path.relative_to(REPO_ROOT)}",
                )

        # Retired FRT appendices must stay removed
        self.assertFalse((EN_DIR / "sections" / "appendix_frt.tex").exists())
        self.assertFalse((JA_DIR / "sections" / "appendix_frt.tex").exists())

        # No legacy borderline verdicts in tracked paper CSVs
        for csv_path in sorted(TABLES_CSV_DIR.glob("*_paper.csv")):
            self.assertNotIn(
                "borderline",
                csv_path.read_text(encoding="utf-8").lower(),
                f"Legacy 'borderline' verdict found in {csv_path.name}",
            )

        # Exact numeric parity across all 5 EN/JA tables
        def _extract_body_rows(path: pathlib.Path) -> list[list[str]]:
            rows: list[list[str]] = []
            in_body = False
            for line in path.read_text(encoding="utf-8").splitlines():
                if "\\hline" in line or "\\midrule" in line:
                    in_body = True
                    continue
                if "\\bottomrule" in line or "\\end{tabular}" in line:
                    in_body = False
                if in_body and "&" in line:
                    rows.append([c.strip() for c in line.rstrip("\\ ").split("&")])
            return rows

        for tab in MANUSCRIPT_TABLES:
            en_rows = _extract_body_rows(EN_DIR / "tables" / tab)
            ja_rows = _extract_body_rows(JA_DIR / "tables" / tab)
            self.assertEqual(len(en_rows), len(ja_rows), f"Row count mismatch in {tab}")
            for i, (r_en, r_ja) in enumerate(zip(en_rows, ja_rows)):
                for j, (v_en, v_ja) in enumerate(zip(r_en, r_ja)):
                    # Skip localized prose status columns
                    if tab == "Table_bernalstat_paper.tex" and j == 4:
                        continue
                    if tab == "Table_size_scaling_paper.tex" and j == 5:
                        continue
                    self.assertEqual(v_en, v_ja, f"EN/JA mismatch in {tab} row {i} col {j}")

        # Sync key Appendix A small-barrelan numbers in both EN and JA
        for app_path in (
            EN_DIR / "sections" / "appendix_bernalstat.tex",
            JA_DIR / "sections" / "appendix_bernalstat.tex",
        ):
            app_txt = app_path.read_text(encoding="utf-8")
            for token in ("288", "28", "3294", "76", "48"):
                self.assertIn(token, app_txt, f"Missing {token} in {app_path}")

        # Sync verified Software Heritage v1.0 release SWHID across metadata and manuscripts
        swhid = "swh:1:rel:cbea3487162c42d44e53171c11922039b9bf20c7"
        for swh_path in (
            REPO_ROOT / "CITATION.cff",
            REPO_ROOT / "README.md",
            EN_DIR / "sections" / "data_availability.tex",
            JA_DIR / "sections" / "data_availability.tex",
        ):
            self.assertIn(
                swhid,
                swh_path.read_text(encoding="utf-8"),
                f"Missing verified SWHID {swhid} in {swh_path.relative_to(REPO_ROOT)}",
            )

    def test_C1_disordered_references(self) -> None:
        """Claim C1: H (Ih) and C (Ic) pass all three tests across fragments."""
        val = {r["id"]: r for r in _load_csv_rows("Table_validation_paper.csv")}
        self.assertEqual(val["H"]["multipole"], "homogeneous")
        self.assertEqual(val["C"]["multipole"], "homogeneous")

        self.assertAlmostEqual(_parse_float(val["H"]["z_p"]), 0.007174, places=5)
        self.assertEqual(_parse_float(val["C"]["z_p"]), 0.0)
        for pid in ("H", "C"):
            self.assertLessEqual(_parse_float(val[pid]["z_Q"]), 4.0)
            self.assertLessEqual(_parse_float(val[pid]["z_O"]), 4.0)
            self.assertGreater(_parse_float(val[pid]["z_Q"]), 0.5)
            self.assertGreater(_parse_float(val[pid]["z_O"]), 0.5)
            self.assertLessEqual(_parse_float(val[pid]["R"]), 20.0)

        self.assertAlmostEqual(_parse_float(val["H"]["dKL_bits"]), 0.019168, places=4)
        self.assertAlmostEqual(_parse_float(val["C"]["dKL_bits"]), 0.003513, places=5)
        self.assertAlmostEqual(_parse_float(val["H"]["R"]), 11.119, places=1)
        self.assertAlmostEqual(_parse_float(val["C"]["R"]), 10.866, places=1)

        bs = {(r["id"], r["fragment"]): r for r in _load_csv_rows("Table_bernalstat_paper.csv")}
        for key in (("H", "wurtzitane"), ("H", "hexagon"), ("H", "small_barrelan"), ("C", "adamantane")):
            self.assertEqual(bs[key]["verdict"], "pass")
            self.assertLessEqual(_parse_float(bs[key]["dKL_bits"]), 0.05)

    def test_C2_ordered_references(self) -> None:
        """Claim C2: Ordered F (polar) and A (quadrupolar) fail all three tests."""
        val = {r["id"]: r for r in _load_csv_rows("Table_validation_paper.csv")}
        sq = {r["id"]: r for r in _load_csv_rows("Table_dipole_Sq_paper.csv")}

        self.assertEqual(val["F"]["multipole"], "polar")
        self.assertAlmostEqual(_parse_float(val["F"]["z_p"]), 147.82, delta=0.5)
        self.assertAlmostEqual(_parse_float(val["F"]["dKL_bits"]), 9.4458, places=2)
        self.assertGreater(_parse_float(val["F"]["R"]), 1.0e20)
        self.assertEqual(sq["F"]["max_hkl"], "(0,0,16)")

        self.assertEqual(val["A"]["multipole"], "quadrupolar")
        self.assertLess(_parse_float(val["A"]["z_p"]), 1.0e-12)
        self.assertAlmostEqual(_parse_float(val["A"]["z_Q"]), 7.2758, places=2)
        self.assertAlmostEqual(_parse_float(val["A"]["dKL_bits"]), 8.4458, places=2)
        self.assertGreater(_parse_float(val["A"]["R"]), 1.0e20)
        self.assertEqual(sq["R0"]["max_hkl"], "(0,0,16)")

    def test_C3_forced_polarization_sweep(self) -> None:
        """Claim C3: P16--P80 increase z_P linearly while D_KL and R stay inside disordered windows."""
        mp = {r["id"]: r for r in _load_csv_rows("Table_multipole_paper.csv")}
        bs = {(r["id"], r["fragment"]): r for r in _load_csv_rows("Table_bernalstat_paper.csv")}
        sq = {r["id"]: r for r in _load_csv_rows("Table_dipole_Sq_paper.csv")}

        p_ids = ["P16", "P32", "P48", "P64", "P80"]
        zps = [_parse_float(mp[pid]["z_p"]) for pid in p_ids]
        self.assertEqual(zps, sorted(zps))
        self.assertAlmostEqual(zps[0], 4.6175, places=2)
        self.assertAlmostEqual(zps[-1], 23.080, places=2)
        # Linear scaling: z_P / polarization_index ~ constant (0.2885)
        for pid, idx, zp in zip(p_ids, (16, 32, 48, 64, 80), zps):
            self.assertEqual(mp[pid]["verdict"], "polar")
            self.assertAlmostEqual(zp / idx, 0.2885, delta=0.002)
            dkl = _parse_float(bs[(pid, "wurtzitane")]["dKL_bits"])
            self.assertGreater(dkl, 0.018)
            self.assertLess(dkl, 0.021)
            r_val = _parse_float(sq[pid]["R"])
            self.assertLessEqual(r_val, 20.0)
            self.assertEqual(sq[pid]["verdict"], "pass")

    def test_C4_finite_size_scaling(self) -> None:
        """Claim C4: Disordered Ih size ladder S2--S16 obeys D_KL < D_th(N) with stable z and R."""
        rows = _load_csv_rows("Table_size_scaling_paper.csv")
        self.assertEqual([r["id"] for r in rows], ["S2", "S4", "S8", "S16"])
        dkls = [_parse_float(r["dKL_bits"]) for r in rows]
        self.assertEqual(dkls, sorted(dkls, reverse=True))
        for r in rows:
            n_mol = int(r["n_mol"].replace(",", ""))
            dkl = _parse_float(r["dKL_bits"])
            dth = _parse_float(r["dth_bits"])
            self.assertAlmostEqual(dth, 0.05 * (65536.0 / n_mol), places=4)
            self.assertLess(dkl, dth)
            self.assertEqual(r["multipole"], "homogeneous")
            self.assertLessEqual(_parse_float(r["z_max"]), 4.0)
            r_val = _parse_float(r["R"])
            self.assertGreaterEqual(r_val, 6.9)
            self.assertLessEqual(r_val, 11.2)
            self.assertLessEqual(r_val, 20.0)

    def test_C5_rahman_trajectory_decoupling(self) -> None:
        """Claim C5: Rahman trajectory decouples multipole (R5k), local D_KL (R15k), and Bragg R (R159k)."""
        mp = {r["id"]: r for r in _load_csv_rows("Table_multipole_paper.csv")}
        bs = {(r["id"], r["fragment"]): r for r in _load_csv_rows("Table_bernalstat_paper.csv")}
        sq = {r["id"]: r for r in _load_csv_rows("Table_dipole_Sq_paper.csv")}

        # Multipole drops below 4 by R5k
        self.assertEqual(mp["R0"]["verdict"], "quadrupolar")
        for stage in ("R5k", "R10k", "R15k", "R20k", "R159k"):
            self.assertEqual(mp[stage]["verdict"], "homogeneous")
        self.assertAlmostEqual(_parse_float(mp["R5k"]["z_Q"]), 3.6388, places=2)

        # Wurtzitane D_KL drops below 0.05 between R10k and R15k
        self.assertGreater(_parse_float(bs[("R10k", "wurtzitane")]["dKL_bits"]), 0.05)
        self.assertLessEqual(_parse_float(bs[("R15k", "wurtzitane")]["dKL_bits"]), 0.05)
        self.assertAlmostEqual(_parse_float(bs[("R15k", "wurtzitane")]["dKL_bits"]), 0.03546, places=4)

        # Dipole structure factor R stays far above 20 at R15k & R20k on (0,0,16), passes at R159k
        for stage in ("R5k", "R10k", "R15k", "R20k"):
            self.assertGreater(_parse_float(sq[stage]["R"]), 20.0)
            self.assertEqual(sq[stage]["max_hkl"], "(0,0,16)")
            self.assertEqual(sq[stage]["verdict"], "fail")
        self.assertAlmostEqual(_parse_float(sq["R15k"]["R"]), 493.04, delta=1.0)
        self.assertAlmostEqual(_parse_float(sq["R20k"]["R"]), 101.96, delta=0.5)
        self.assertAlmostEqual(_parse_float(sq["R159k"]["R"]), 12.894, delta=0.05)
        self.assertEqual(sq["R159k"]["verdict"], "pass")

    def test_C6_fragment_combinatorics_and_r5k_calibration(self) -> None:
        """Claim C6: Exact hexagon/small-barrelan combinatorics and R5k fragment calibration."""
        # 1. Hexagon exact combinatorics vs Table_hexagon_ideal_paper.csv
        hex_edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
        hex_classes = _enumerate_fragment(hex_edges)
        self.assertEqual(len(hex_classes), 9)
        self.assertEqual(sum(v[0] for v in hex_classes.values()), 64)
        self.assertEqual(sum(v[3] for v in hex_classes.values()), 730)

        hex_csv = _load_csv_rows("Table_hexagon_ideal_paper.csv")
        self.assertEqual(len(hex_csv), 9)
        for row in hex_csv:
            cid = int(row["class"])
            mult, flow, leaf, weight = hex_classes[cid]
            self.assertEqual(int(row["multiplicity"]), mult)
            self.assertEqual(int(row["flow_sites"]), flow)
            self.assertEqual(leaf, 0)
            self.assertEqual(int(row["weight"]), weight)
            self.assertAlmostEqual(float(row["p_ideal"]), weight / 730.0, places=4)

        # 2. Small-barrelan exact combinatorics (matching Fig. 7 edge order)
        sb_edges = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 3), (0, 6), (6, 7), (7, 3)]
        sb_classes = _enumerate_fragment(sb_edges)
        self.assertEqual(len(sb_classes), 28)
        self.assertEqual(sum(v[0] for v in sb_classes.values()), 288)
        self.assertEqual(sum(v[3] for v in sb_classes.values()), 3294)
        self.assertNotIn(73, sb_classes)
        self.assertIn(76, sb_classes)
        self.assertEqual(sb_classes[76], (6, 3, 0, 48))

        # Verify code 222 belongs to class 76
        nodes = list(range(8))
        edge_set = {frozenset(e) for e in sb_edges}
        edge_idx = {e: i for i, e in enumerate(sb_edges)}
        imgs = []
        for perm in itertools.permutations(nodes):
            mp = dict(zip(nodes, perm))
            if not all(frozenset((mp[u], mp[v])) in edge_set for u, v in sb_edges):
                continue
            img = 0
            for k, (u, v) in enumerate(sb_edges):
                b = (222 >> k) & 1
                du, dv = (u, v) if b == 0 else (v, u)
                au, av = mp[du], mp[dv]
                if (au, av) in edge_idx:
                    k2, b2 = edge_idx[(au, av)], 0
                else:
                    k2, b2 = edge_idx[(av, au)], 1
                if b2:
                    img |= 1 << k2
            imgs.append(img)
        self.assertEqual(min(imgs), 76)

        # 3. R5k hexagon vs wurtzitane fragment calibration
        bs = {(r["id"], r["fragment"]): r for r in _load_csv_rows("Table_bernalstat_paper.csv")}
        h_hex = _parse_float(bs[("H", "hexagon")]["dKL_bits"])
        r5k_hex = _parse_float(bs[("R5k", "hexagon")]["dKL_bits"])
        r5k_wurt = _parse_float(bs[("R5k", "wurtzitane")]["dKL_bits"])
        self.assertGreater(r5k_hex / h_hex, 100.0)
        self.assertAlmostEqual(r5k_hex / h_hex, 120.95, delta=0.5)
        self.assertGreater(r5k_wurt / r5k_hex, 19.0)

    def test_C7_embedding_ratios_and_raw_consistency(self) -> None:
        """Claim C7: Verify embedding densities and raw TSV/CSV consistency when present."""
        raw_bs_dir = REPO_ROOT / "docs" / "bernalstat" / "results"
        if not (raw_bs_dir / "A1.csv").exists():
            # Fresh clone without gitignored raw results; verify tracked claims & table presence
            self.assertTrue((TABLES_CSV_DIR / "Table_bernalstat_paper.csv").exists())
            return

        expected_ratios = {
            "A1.csv": (65536, 32768, 0.5),   # wurtzitane on Ih
            "A2.csv": (32768, 32768, 1.0),   # adamantane on Ic
            "A3.csv": (65536, 131072, 2.0),  # hexagon on Ih
            "A5.csv": (65536, 32768, 0.5),   # small-barrelan on Ih
        }
        for fname, (n_mol, expected_emb, expected_ratio) in expected_ratios.items():
            first_line = (raw_bs_dir / fname).read_text(encoding="utf-8").splitlines()[0]
            m = re.search(r"total_embeddings=(\d+)", first_line)
            self.assertIsNotNone(m, f"Missing total_embeddings in {fname}")
            emb = int(m.group(1))
            self.assertEqual(emb, expected_emb)
            self.assertAlmostEqual(emb / n_mol, expected_ratio, places=12)

        # Confirm A5.csv matches 28 classes and class 76 ideal_frac = 48/3294
        a5_lines = (raw_bs_dir / "A5.csv").read_text(encoding="utf-8").splitlines()
        self.assertIn("observed_classes= 28/28", a5_lines[1])
        a5_map = {
            int(l.split()[0]): float(l.split()[1])
            for l in a5_lines
            if l.strip() and not l.startswith("#")
        }
        self.assertEqual(len(a5_map), 28)
        self.assertNotIn(73, a5_map)
        self.assertAlmostEqual(a5_map[76], 48.0 / 3294.0, places=5)

        # Confirm R159k progress > 0.99999 (131071/131072)
        r159k_hdr = (raw_bs_dir / "R159k.csv").read_text(encoding="utf-8").splitlines()[0]
        m_prog = re.search(r"progress=([0-9.]+)", r159k_hdr)
        self.assertIsNotNone(m_prog)
        self.assertGreater(float(m_prog.group(1)), 0.99999)

        # Verify multipole z = norm / rms and dipole_Sq R = max_S / median_S across raw TSVs
        for p in sorted((REPO_ROOT / "docs" / "multipole" / "results").glob("*.tsv")):
            txt = p.read_text(encoding="utf-8")
            vals = {
                k: float(re.search(rf"{re.escape(k)}=([0-9.eE+-]+)", txt).group(1))
                for k in ("|p|", "p_rms", "z_p", "|Q|_F", "Q_rms", "z_Q", "|O|_F", "O_rms", "z_O")
            }
            self.assertAlmostEqual(vals["z_p"], vals["|p|"] / vals["p_rms"], places=5)
            self.assertAlmostEqual(vals["z_Q"], vals["|Q|_F"] / vals["Q_rms"], places=5)
            self.assertAlmostEqual(vals["z_O"], vals["|O|_F"] / vals["O_rms"], places=5)

        for p in sorted((REPO_ROOT / "docs" / "dipole_Sq" / "results").glob("*.tsv")):
            txt = p.read_text(encoding="utf-8")
            r_val = float(re.search(r"\bR=([0-9.eE+-]+)", txt).group(1))
            max_s = float(re.search(r"\bmax_S=([0-9.eE+-]+)", txt).group(1))
            med_s = float(re.search(r"\bmedian_S=([0-9.eE+-]+)", txt).group(1))
            self.assertLess(abs(r_val - max_s / med_s) / max(r_val, 1e-30), 1e-5)


if __name__ == "__main__":
    unittest.main()
