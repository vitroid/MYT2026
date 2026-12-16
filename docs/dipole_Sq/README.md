# `dipole_Sq` — 双極子構造因子 \(S(\mathbf{q})\) によるブラッグ残存検定

## 作業ディレクトリ

```bash
cd docs/dipole_Sq
make smoke | make core | make polars
```

共通ケース: [`../cases.yaml`](../cases.yaml)。Rahman 中間点は [`../rahman_ladder.py`](../rahman_ladder.py)。

## 意図

実空間の球殻平均（\(C_{\mathrm{sq}}(r)\) など）は、Ice XI のような**特定方向の周期**を他方向の無相関と混ぜて希釈する。逆空間の \(S(\mathbf{q})\) なら、ユニットセル Bragg 点にコヒーレントな散乱が残り、単一スナップショットでも突出ピークとして検出できる。

## 何を測るか

分子双極子 \(\boldsymbol{\mu}_j\) と分数座標 \(\mathbf{s}_j\) について、超格子 Miller 指数 \(\mathbf{n}=(h,k,l)\) 上で

\[
S(\mathbf{q})=\frac{1}{N}\sum_{\alpha}\Bigl|\sum_j\mu_j^{\alpha}\,e^{-2\pi i\,\mathbf{n}\cdot\mathbf{s}_j}\Bigr|^{2}.
\]

秩序指標（参照構造不要）:

\[
R=\frac{\max_{\mathbf{q}}S(\mathbf{q})}{\mathrm{median}_{\mathbf{q}}\,S(\mathbf{q})}.
\]

サイズ梯子（無秩序 Ih, S2--S16）では \(R\sim 7\)–\(11\)。既定の合否閾値は \(R\le\texttt{pass\_R}=20\)。

## オプション

| キー | 既定 | 意味 |
|------|------|------|
| `pass_R` | `20` | PASS する最大 \(R\) |
| `hkl_max` | 複製数から自動 | 非負オクタント \(0..hkl\_max\) を走査 |
| `chunk` | `256` | バッチ幅 |
| `top` | `10` | 上位ピークの列挙数 |
| `json` | `0` | JSON 出力 |

例:

```bash
genice3 1h -r 2 2 2 -e dipole_Sq
genice3 ice11 -r 16 16 16 --pol_loop_1 0 --pol_loop_2 0 -e dipole_Sq :hkl_max 24
```

## 判定基準

| `verdict` | 条件 |
|-----------|------|
| `disordered` | \(R\le\texttt{pass\_R}\)（PASS） |
| `borderline` | \(\texttt{pass\_R}<R\le 2\,\texttt{pass\_R}\) |
| `ordered-residual` | \(R>2\,\texttt{pass\_R}\) |
| `insufficient` | \(R\) 非有限 |

論文の集計（[`../summarize_results.py`](../summarize_results.py)）では閾値を \(R\le 20\) の一本に統一しており、`borderline` は `ordered-residual` と同じ扱いにする。

## 出力

コメント付き TSV（要約 + 上位ピーク）。

## 限界・注意

- \(R\) は走査する \(q\) 点数にゆるく依存する（極値統計）。論文表は既定の `hkl_max`（複製数から）で統一する。
- 強分極セルは低次ピークを持ち上げうる。分極ラダー（P*）も同じ指標で報告する。
