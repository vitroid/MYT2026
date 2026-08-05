# Documentation & per-exporter workspaces

各検定 exporter は **専用ディレクトリ** に文書・Makefile・結果を持つ。氷ケースなど共通データだけ `docs/` 直下に置く。

| パス | 内容 |
|------|------|
| [`cases.yaml`](cases.yaml) | 氷・セル定義（共通）。内部キー `A1`… と論文用 `paper_id`（構造名） |

論文に出すケース ID は構造名（`paper_id`）:

| paper_id | 内部キー | 内容 |
|----------|----------|------|
| H | A1 | 水素無秩序 Ih（65536） |
| C | A2 | 水素無秩序 Ic |
| F | B1 | 強誘電 XI（XIf） |
| A | （R0 と同一） | 反強誘電 XI（XIa）；表では R0 ≡ A |
| S2/S4/S8 | 同名 | サイズ梯子（Ih；S16≡H） |
| R*, P* | 同名 | Rahman / 強制分極 |

A3/A5 は別構造ではなく、結晶 H 上の hexagon / small_barrelan フラグメント行。

| [`Makefile.common`](Makefile.common) | GenIce3 ラッパ・パス（各 Makefile から include） |
| [`multipole/`](multipole/) | 多重極 |
| [`bernalstat/`](bernalstat/) | フラグメント配向 vs Atlas |
| [`dipole_Sq/`](dipole_Sq/) | 双極子構造因子 \(S(q)\) ブラッグ残存 |

`ringvort` / `spectrum` / `surfscale` は本リポジトリの現行スイートには含めない。

各ディレクトリで:

```bash
cd docs/<exporter>
make help
make smoke    # 小さいセルで配管確認
make core     # 論文サイズ（重い）
```

結果はすべて `docs/<exporter>/results/`（gitignore）。リポジトリルートにばらまかない。

## 論文用の表・図

まず論文サイズの生結果（TSV/CSV）を8並列で全部作る:

```bash
cd docs
make -j8 core-all      # H C F R0（内部 A1 A2 B1 R0；+ bernalstat 断片行）
make -j8 scaling-all   # サイズ梯子 S2 S4 S8（S16≡H）
make -j8 polars-all    # P16…P80（multipole / bernalstat / dipole_Sq）
```

Rahman 経過（R0, R5k, …, R159k）は GenIce CLI では出せないので、digraph を一旦ダンプしてから評価する:

```bash
make rahman-bernalstat-import   # 既存 work dir から bernalstat CSV だけ取り込む（速い）
make rahman-digraphs            # seed=1 で ice11 16³ をシャッフルし R* digraph を保存
make rahman-all                 # digraph 上で全 exporter を評価（重い）
```

詳細は [`rahman_ladder.py`](rahman_ladder.py)。

終わったら横断表・図:

```bash
make tables-paper    # → tables/Table_<exporter>_paper.md
                     #    tables/Table_validation_paper.md（3手法横断）
                     #    figures/Figure_metrics_paper.*
```

生の `*/results/` が無い場合は、追跡済みの `tables/*_paper.csv` からスタブを
自動生成してから集計する（`make materialize-results` 相当）。図だけなら
`make figures-paper`。

論文 Results のケース横断は `Table_validation_paper.md` を主表にし、手法詳細は `Table_{bernalstat,multipole,dipole_Sq}_paper.md` を参照する。執筆正本は [`../manuscript/paper.tex`](../manuscript/paper.tex)。

小さいセルの確認だけなら `make -j8 smoke-all` → `make tables-smoke`。

スクリプト: [`summarize_results.py`](summarize_results.py)。`-j` は **この `docs/Makefile` にだけ** 付け、各 exporter 側でさらに `-j` しない（ジョブサーバ共有）。
