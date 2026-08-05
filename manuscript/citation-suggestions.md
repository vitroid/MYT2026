# 引用追加の提案メモ

原稿『Homogeneity Diagnostics for Hydrogen-Disordered Ice』向け。  
文献キーは未登録のため **提案のみ**（Paperpile で追加後に `refs.bib` を再同期）。既存キーは括弧内に示した。

優先度: **必須** → **推奨** → **任意**。

---

## 0. 既存引用の整理（完了）

| 箇所 | 修正前 | 修正後 |
|------|--------|--------|
| Intro の Rahman–Stillinger プロトコル | `Rahman1973-xt`（液体水） | **`Rahman1972-jd`**（氷のサイクル反転／$g_K$ 論文） |
| Methods の Rahman 段落 | `Rahman1972-jd` | 変更なし（正しい） |
| Intro の Kirkwood $g$ | `Rahman1972-jd` | 変更なし（プロトコルと共有） |
| Methods の分極指数 | `matsumoto2021-ay`（大小文字不一致） | **`Matsumoto2021-ay`**（`refs.bib` のキーに一致） |
| `refs-extra.bib` の `grishina2004` | Paperpile 側 `Grishina2004-fy` と重複・未使用 | 削除 |

`Rahman1973-xt` は原稿から参照されなくなった（`refs.bib` には Paperpile 由来で残ってよい）。

---

## 1. 必須寄り

### 1.1 再配向が遅い（Introduction）

**原稿の主張:** 標準 MD/MC の時間スケールでは中距離バイアスが残りうる。

| 候補 | なぜ |
|------|------|
| **Rick, S. W.** *Simulations of proton order and disorder in ice Ih.* J. Chem. Phys. **122**, 094504 (2005). DOI: [10.1063/1.1854619](https://doi.org/10.1063/1.1854619) | 通常 MD ではプロトン再配置が取れないこと、ループ型 MC が必要なことを明示。シミュレーション文脈に最適。 |
| **MacDowell, L. G.; Vega, C.** *Dielectric Constant of Ice Ih and Ice V…* J. Phys. Chem. B **114**, 6089 (2010). DOI: [10.1021/jp100167y](https://doi.org/10.1021/jp100167y) | Rick–Haymet 型リング更新の必要性を再確認。 |
| **Johari, G. P.; Whalley, E.** *The dielectric properties of ice Ih in the range 272–133 K.* J. Chem. Phys. **75**, 1333 (1981). DOI: [10.1063/1.442139](https://doi.org/10.1063/1.442139) | 実験側の誘電緩和（再配向が遅いことの古典的根拠）。 |
| **Petrenko, V. F.; Whitworth, R. W.** *Physics of Ice.* Oxford Univ. Press (1999/2002). DOI: [10.1093/acprof:oso/9780198518945.001.0001](https://doi.org/10.1093/acprof:oso/9780198518945.001.0001) | 欠陥機構・誘電の教科書的まとめ。1冊で広くカバー。 |

**入れ方の目安:** シミュレーション主張 → Rick（± MacDowell）；実験・一般論 → Johari–Whalley または Petrenko–Whitworth。

---

### 1.2 ice XI の実験的議論（Methods「実験決定は議論が残る」）

Hirsch / Fan はモデル側。実験・構造の土台を足す。

| 候補 | なぜ |
|------|------|
| **Leadbetter, A. J. et al.** *The equilibrium low-temperature structure of ice.* J. Chem. Phys. **82**, 424 (1985). DOI: [10.1063/1.448763](https://doi.org/10.1063/1.448763) | KOH ドープ氷の中性子回折、$Cmc2_1$ の古典実験。**最優先。** |
| **Line, C. M. B.; Whitworth, R. W.** *A high resolution neutron powder diffraction study of D₂O ice XI.* J. Chem. Phys. **104**, 10008 (1996). DOI: [10.1063/1.471745](https://doi.org/10.1063/1.471745) | 粉末中性子の追試・精密化。 |
| **Jackson, S. M. et al.** *Single-Crystal Neutron Diffraction Studies of the Structure of Ice XI.* J. Phys. Chem. B **101**, 6142 (1997). DOI: [10.1021/jp9632551](https://doi.org/10.1021/jp9632551) | 単結晶中性子；$Cmc2_1$ との整合。 |
| **Jackson, S. M.; Whitworth, R. W.** *Evidence for ferroelectric ordering of ice Ih.* J. Chem. Phys. **103**, 7647 (1995). DOI: [10.1063/1.470285](https://doi.org/10.1063/1.470285) | 強誘電的秩序の実験的議論。 |
| （既にある）`Hirsch2004-oe`, `Fan2010-xu` | 計算候補構造。実験文のあとに「モデルとして」と続ける形が自然。 |

**入れ方の目安:** 「実験は Leadbetter 系で $Cmc2_1$ が提案されるがドメイン・部分秩序等の議論が残る → 本稿は Hirsch / Fan の完全秩序モデルをネガティブコントロールに用いる」。

既存 `Fukazawa2005-lb`, `Matsuo1986-hu` も ice XI 周辺なら併用可（中身を確認してから）。

---

### 1.3 双極子構造因子・逆空間の残留秩序（Methods § dipole $S(\mathbf{q})$）

本手法そのものの直接の先例は薄い。**散漫散乱／構造因子で水素無秩序を見る**系譜を橋渡しに。

| 候補 | なぜ |
|------|------|
| **Li, J. C. et al.** *Diffuse neutron-scattering study of deuterated ice Ih.* Philos. Mag. B **69**, 1173 (1994). DOI: [10.1080/01418639408240187](https://doi.org/10.1080/01418639408240187) | Ih の散漫中性子散乱の定番。 |
| **Nield, V. M.; Whitworth, R. W.** *Disorder in ice Ih.* Phys. Scr. **T57**, 180 (1995). DOI: [10.1088/0031-8949/1995/T57/031](https://doi.org/10.1088/0031-8949/1995/t57/031) | 逆空間での無秩序の解釈。 |
| **Wehinger, B. et al.** *Diffuse scattering in Ih ice.* J. Phys.: Condens. Matter **26**, 265401 (2014). DOI: [10.1088/0953-8984/26/26/265401](https://doi.org/10.1088/0953-8984/26/26/265401) | 近代的な散漫散乱レビュー／データ。 |
| **Bovo, L. et al.** *Neutron studies of gauge field and charge in Ih heavy-water ice.* Phys. Rev. B **99**, 174111 (2019). DOI: [10.1103/PhysRevB.99.174111](https://doi.org/10.1103/physrevb.99.174111) | Bragg と散漫の役割分担が明確（長距離平均 vs 相関）。 |

**入れ方の目安:** 「中性子では Bragg＝長距離平均、散漫＝局所水素相関。本稿の分子双極子 $S(\mathbf{q})$ はシミュレーションスナップショット上で、親格子の Bragg 残留を見る実空間補完診断である」と位置づける。

---

### 1.4 Kullback–Leibler（Methods § local HB）

| 候補 | なぜ |
|------|------|
| **Kullback, S.; Leibler, R. A.** *On Information and Sufficiency.* Ann. Math. Statist. **22**, 79 (1951). DOI: [10.1214/aoms/1177729694](https://doi.org/10.1214/aoms/1177729694) | 定義の原典。**必須級。** |
| **Cover, T. M.; Thomas, J. A.** *Elements of Information Theory*, 2nd ed. Wiley (2006). | ビット単位・多項分布との関係の教科書。 |
| （漸近・閾値の根拠を厚くするなら）**Agrawal, R.** *Finite-Sample Concentration of the Multinomial in Relative Entropy.* IEEE Trans. Inf. Theory **66**, 6297 (2020). DOI: [10.1109/TIT.2020.2996134](https://doi.org/10.1109/tit.2020.2996134) | $D_{\mathrm{KL}}(\hat q\|p)=O((k-1)/N)$ 型の有限標本根拠。査読で閾値を突かれたときの備え。 |

---

## 2. 推奨

### 2.1 多重極・空間ドメイン（Methods § multipole）

本稿の $z$ スコア診断そのものではない。**分子双極子の多重極が氷で議論されてきたこと／原点・定義の注意**を示す。

| 候補 | なぜ |
|------|------|
| **Batista, E. R.; Xantheas, S. S.; Jónsson, H.** *Molecular multipole moments of water molecules in ice Ih.* J. Chem. Phys. **109**, 4546 (1998). DOI: [10.1063/1.477058](https://doi.org/10.1063/1.477058) | 氷中の分子多重極の定番計算。 |
| **Batista, E. R.; Xantheas, S. S.; Jónsson, H.** *Multipole moments… from first principles.* J. Chem. Phys. **111**, 6011 (1999). DOI: [10.1063/1.479897](https://doi.org/10.1063/1.479897) | 分割スキーム依存性（定義の注意）。 |
| **Coulson, C. A.; Eisenberg, D.** *Interactions of H₂O molecules in ice I…* Proc. R. Soc. Lond. A **291**, 445 (1966). DOI: [10.1098/rspa.1966.0105](https://doi.org/10.1098/rspa.1966.0105) | 歴史的参照。 |
| **Neumann, M.** *Dipole moment fluctuation formulas in computer simulations of polar systems.* Mol. Phys. **50**, 841 (1983). DOI: [10.1080/00268978300102721](https://doi.org/10.1080/00268978300102721) | シミュレーションでの双極子ゆらぎ・境界条件。 |

PBC 下の巨視的分極の幾何学的位相まで踏み込むなら Resta (Rev. Mod. Phys. 1994) だが、本稿のスコープでは過剰になりやすい。

---

### 2.2 Bjerrum 欠陥（Intro / Conclusions）

| 候補 | なぜ |
|------|------|
| **Bjerrum, N.** *Structure and Properties of Ice.* Science **115**, 385 (1952). DOI: [10.1126/science.115.2989.385](https://doi.org/10.1126/science.115.2989.385) | 配向欠陥の原典。 |
| （既にある）`Grishina2004-fy` | 欠陥移動スキームのシミュレーション。 |

---

### 2.3 Ih/Ic トポロジー（六員環・二部性；Appendix FRT）

| 候補 | なぜ |
|------|------|
| **Petrenko & Whitworth** *Physics of Ice*（上記） | 構造の標準記述。 |
| **Kuhs, W. F.; Lehmann, M. S.** *The Structure of Ice Ih.* In *Water Science Reviews* / 関連総説（1986 前後）。 | 結晶学的詳細。 |
| （生成セルの「乱雑さ」指標）**Hayward, J. A.; Reimers, J. R.** *Unit cells for the simulation of hexagonal ice.* J. Chem. Phys. **106**, 1518 (1997). DOI: [10.1063/1.473300](https://doi.org/10.1063/1.473300) | 無秩序度の定量・セル選択。均一性診断の先行意識と接続しやすい。 |

---

### 2.4 Bethe-tree 近似（Appendix bernalstat）

| 候補 | なぜ |
|------|------|
| **Bethe, H. A.** *Statistical Theory of Superlattices.* Proc. R. Soc. Lond. A **150**, 552 (1935). DOI: [10.1098/rspa.1935.0122](https://doi.org/10.1098/rspa.1935.0122) | 「Bethe」の名前を付けるなら原典。 |
| または「independent boundary (tree-like) approximation」と書き、引用を薄くする | 物理化学読者にはこちらの方が負担が少ない場合あり。 |

---

### 2.5 無秩序氷セルの生成・妥当性の先行（文脈補強）

| 候補 | なぜ |
|------|------|
| **Hayward & Reimers** (1997)（上記） | 乱雑さ指標。 |
| **Rick** (2005)（上記） | 秩序／無秩序サンプリング。 |
| （既にある）`Matsumoto2018-ia`, `Matsumoto2021-ay`, `Matsumoto2024-rd` | 自グループの生成・検証。 |

---

## 3. 任意（読みやすさ・分野横断）

### 3.1 非バックトラック歩行の現代的入口

Hashimoto（既存 `Hashimoto1989-db`）で足りる。物理／ネットワーク読者向けの橋渡しなら:

| 候補 | なぜ |
|------|------|
| **Krzakala, F. et al.** *Spectral redemption in clustering sparse networks.* Proc. Natl. Acad. Sci. U.S.A. **110**, 20935 (2013). DOI: [10.1073/pnas.1312486110](https://doi.org/10.1073/pnas.1312486110) | Hashimoto / non-backtracking の再流行の入口。氷とは無関係なので脚注級で十分。 |

---

### 3.2 First-return time の確率過程

| 候補 | なぜ |
|------|------|
| **Feller, W.** *An Introduction to Probability Theory and Its Applications*, Vol. 1. Wiley. | 初回回帰の古典。必須ではない。 |

---

### 3.3 モチーフ名（wurtzitane / adamantane / barrelan）

- 自前の **`Matsumoto2024-rd`** / BernalAtlas で定義・図示しているなら、それで足りることが多い。  
- 有機化学命名の原典まで辿る必要は通常ない。図キャプションで「oxygen-graph topology」と明記済みなら追加引用は低優先。

---

## 4. 箇所別チェックリスト（編集用）

| # | 原稿箇所 | 現状 | 提案アクション |
|---|----------|------|----------------|
| A | Intro: 再配向が遅い | **済** | `Rick2005-wa`, `MacDowell2010-ly`, `Petrenko1999-il`, `Johari2001-bh` |
| B | Intro: Rahman–Stillinger | **済** | `Rahman1972-jd`（+ `Rick2005-wa`） |
| C | Intro: Kirkwood $g$ | **済** | `Rahman1972-jd` |
| D | Intro: Bjerrum | **済** | `Bjerrum1952-lm`, `Grishina2004-fy` |
| E | Methods: ice XI 実験議論 | **済** | Leadbetter / Line / Jackson / Fukazawa / Matsuo / Singer / Parkkinen 等 |
| F | Methods: $D_{\mathrm{KL}}$ | **済** | `Kullback1951-ui`, `Cover1999-dl` |
| G | Methods: 多項分布ゆらぎ | **済** | `Cover1999-dl`, `Agrawal2020-vf` |
| H | Methods: multipole | **済** | `Coulson1966-ff`, `Batista1998-pt`, `Batista1999-wt`, `Neumann1983-oq` |
| I | Methods: $S(\mathbf{q})$ | **済** | `Li1994-zz`, `Nield1995-ud`, `Wehinger2014-qc`, `Morris2019-dg` |
| J | Appendix FRT: Bernal–Fowler | **済** | `Bernal1933-hx` |
| K | Appendix FRT: 六員環 | **済** | `Kuhs1986-kn`, `Petrenko1999-il` |
| L | Appendix: Bethe-tree | **済** | `Bethe1935-co` |
| M | Appendix: VF2 | OK | `Cordella2004-ci` |
| N | FRT / Hashimoto | OK | `Hashimoto1989-db` |
| O | モチーフ / Hayward | **済** | `Matsumoto2024-rd`, `Hayward1997-kc` |

---

## 5. Paperpile に入れるときの最小セット（案）

時間が限られる場合の **最小パッケージ:**

1. Rahman キー整理（1973 → 1972 プロトコル）  
2. Rick, S. W. (2005) — 遅い再配向  
3. Leadbetter et al. (1985) — ice XI 実験  
4. Kullback & Leibler (1951) — $D_{\mathrm{KL}}$  
5. Batista et al. (1998) — 多重極の文脈  
6. Li et al. (1994) または Wehinger et al. (2014) — 逆空間／散漫散乱の橋渡し  
7. （余裕があれば）Bjerrum (1952)、Petrenko & Whitworth (1999)

---

## 6. メモ

- キーは **発明しないこと**。Paperpile 同期後の実キーで `\cite{...}` を入れる。  
- DOI は検索時点の案内。最終は出版社ページで確認。  
- `refs.bib` は Paperpile 上書き対象。手動追記は `refs-extra.bib` のみ。

作成日: 2026-07-31（原稿ドラフト時点）
