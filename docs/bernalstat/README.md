# `bernalstat` — フラグメント配向ヒストグラム vs BernalAtlas

実装は [genice3-bernalstat](https://github.com/vitroid/genice3-bernalstat)（本リポジトリは re-export）。理想分布は [BernalAtlas](https://github.com/vitroid/BernalAtlas) の厳密（または高品質）カタログに依存する。

## 作業ディレクトリ

```bash
# 初回のみ（BernalAtlas ルートを PYTHONPATH に載せない）
poetry run pip install -e ../BernalAtlas igraph pyyaml

cd docs/bernalstat
make smoke    # 小さいセル
make core     # 断片行 H/C/F 相当（内部 A1 A2 A3 A5 B1；論文サイズ）
make scaling  # サイズ梯子 S2 S4 S8（wurtzitane）
```

共通ケース定義: [`../cases.yaml`](../cases.yaml)。出力は `results/`。Makefile は兄弟の `../genice3-bernalstat` を `PYTHONPATH` で参照する。

## 意図

固定トポロジの**フラグメント**（例: wurtzitane、adamantane、6-cycle、barrelan）について、埋め込み上の結合配向パターンの頻度分布を、無秩序理想分布と比較する。

局所的な配向統計が Pauling／アイスルール無秩序の期待に近いかを、KL や全変動距離で定量する古典的な「均一性ラダー」の一段である。

## 何を測るか

1. `genice.graph` 上で BernalAtlas グラフ YAML のフラグメントを VF2 埋め込み列挙。
2. 各埋め込みの digraph 配向を正規化し、パターン頻度（観測ヒストグラム）。
3. atlas JSON の理想分布と比較:

   - \(D_{\mathrm{KL}}\)（bit）
   - 全変動距離 TV
   - 任意: 理想分布からのモンテカルロ帰無（`p_upper`, percentile 等）

論文表（genice3-bernalstat の validation ladder）では、Ih/Ic の良好サンプルで \(D_{\mathrm{KL}}\sim 10^{-2}\)–\(10^{-4}\)、秩序相 XI では \(\sim 10\)・TV≈1 などと対比する。

## オプション

| キー | 別名 | 既定 | 意味 |
|------|------|------|------|
| `graph` | `spec` | **必須** | BernalAtlas グラフ YAML |
| `atlas` | `json` | **必須** | 統計 JSON |
| `mc` | — | `1000`（exporter 経由） | MC 帰無のレプリカ数。`0` でオフ |
| `seed` | — | なし | MC RNG |

例:

```bash
genice3 1h -r 4 4 4 -e bernalstat \
  :graph ../BernalAtlas/graphs/wurtzitane.yaml \
  :atlas ../BernalAtlas/data/wurtzitane.json \
  :mc 0
```

## 判定基準

**exporter 自体は自動 PASS/FAIL を出さない。** メトリクスを報告する。

実務上の目安（論文・validation ladder より）:

| 状況 | 目安 |
|------|------|
| 均一無秩序（Ih/Ic 等） | \(D_{\mathrm{KL}}\) が小さく（フラグメント依存で \(\lesssim 0.02\) 程度）、TV も小さい |
| 強秩序・偏り | \(D_{\mathrm{KL}}\) が大きく、TV → 1 に近づく |
| MC あり | 観測 \(D_{\mathrm{KL}}\) が帰無の上側に張り付くと「理想から遠い」 |

閾値はフラグメント・系サイズ依存なので、固定カットオフより参照表・同条件比較を推奨。

## 出力

`# canonical_id  ideal_frac  obs_frac  obs_count` 形式の表 + 要約コメント。

## 限界・注意

- YAML/JSON が必須。フラグメントと氷相の組み合わせを間違えると無意味。
- 埋め込み数が少ないとヒストグラムが荒い。
- マクロ分極や長距離ドメインには鈍感な場合がある（局所統計は良く見えても均一でない、というケースは `multipole` と併用）。
