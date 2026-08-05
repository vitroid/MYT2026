# `multipole` — 多重極展開による均一性

## 作業ディレクトリ

```bash
cd docs/multipole
make smoke | make core | make polars
```

共通ケース: [`../cases.yaml`](../cases.yaml)。

## 意図

系全体の双極子 \(\mathbf{p}=\sum_i\boldsymbol{\mu}_i\) が小さく抑えられていても、アルゴリズムが空間ドメイン（半分上下、\(z\) 層状、シードからの放射成長など）を残すと、**四重極・八重極**に指紋が残る。

独立等方配向の RMS を基準にした無次元 \(z\)-score を、**原点シフトの階層**に合わせて読む均一性検定である: \(p\) が大きいときは \(Q\) を信用せず、\(Q\) が大きいときは \(O\) を信用しない。

## 何を測るか

分子双極子 \(\boldsymbol{\mu}_i\)（GenIce3 配向）と、セル幾何中心から測った位置 \(\mathbf{r}_i\)（分数座標を \([-1/2,1/2)\) に折り返し）：

\[
p_\alpha=\sum_i\mu_{i\alpha},\quad
Q_{\alpha\beta}=\sum_i r_{i\alpha}\mu_{i\beta},\quad
O_{\alpha\beta\gamma}=\sum_i r_{i\alpha}r_{i\beta}\mu_{i\gamma}.
\]

独立配向仮定での Frobenius ノルムの RMS を解析的に求め、

\[
z_p=\lvert p\rvert / p_{\mathrm{rms}},\quad
z_Q=\lvert Q\rvert_F / Q_{\mathrm{rms}},\quad
z_O=\lvert O\rvert_F / O_{\mathrm{rms}}.
\]

任意で、\(|\mu_i|\) を保ったまま向きだけランダム化したベースラインも出す。

## オプション

| キー | 別名 | 既定 | 意味 |
|------|------|------|------|
| `pass_z` | `z_tol`, `tol`, `sigma` | `4` | 階層 cascade のカット（\(z_p,z_Q,z_O\)） |
| `baseline` / `no_baseline` | — | ON | ランダム配向ノルム |
| `seed` | — | なし | ベースライン RNG |
| `detail` | — | `0` | 全 \(Q_{ij}\), \(O_{ijk}\) を印刷 |
| `json` | — | `0` | JSON 出力 |

例:

```bash
genice3 1h -r 8 8 8 -e multipole
genice3 1h -r 16 16 16 -e multipole :json 1
genice3 1h -r 8 8 8 -e multipole :pass_z 4 :detail 1
```

## 判定基準

同一カット `pass_z`（既定 4）で階層分類:

1. \(z_p > \texttt{pass\_z}\) → `polar`
2. else \(z_Q > \texttt{pass\_z}\) → `quadrupolar`
3. else \(z_O > \texttt{pass\_z}\) → `octupolar`
4. else → `homogeneous`

`passed` は `verdict == homogeneous` のときのみ。\(z_p,z_Q,z_O\) は各 null RMS で割った無次元量なので比較可能。

| `verdict` | 意味 |
|-----------|------|
| `homogeneous` | 3 つの \(z\) とも帰無カット以下（偏極クラスに属さない） |
| `polar` | ネット双極子が先に閾値超え |
| `quadrupolar` | \(z_p\) は小さく \(z_Q\) が閾値超え |
| `octupolar` | \(z_p,z_Q\) は小さく \(z_O\) が閾値超え |
| `insufficient` | RMS が非有限など |

レポートでは成分別 \(z\) の上位も出し、どの \(Q_{zz}\) 等が効いているかを示す。

## 出力

コメント付き TSV（要約 + 上位成分）または JSON。

## 限界・注意

- カット `pass_z` は独立配向 null に対する有意水準（本稿では 4）。
- セル形状・原点の取り方が \(Q\), \(O\) に効く（実装はセル中心 + wrap）。階層読みが原点依存への応答。
- 強い秩序相・強制分極では意図的に FAIL する（均一無秩序の検定）。
