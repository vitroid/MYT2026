# 日本語読解コピー（投稿用ではない）

英文原稿 [`../manuscript/MYT2026.tex`](../manuscript/MYT2026.tex) のニュアンス確認用。
ビルドドライバは **[`MYT2026_ja.tex`](MYT2026_ja.tex)**（`article` + LuaLaTeX + luatexja）。
ページ幾何は AIP/JCP の REVTeX **`preprint`**（letter・12pt・1段・本文幅 468pt）に合わせ、[`../manuscript/MYT2026-preprint.pdf`](../manuscript/MYT2026-preprint.pdf) と並べて読みやすくしてある。

## 構成

| パス | 役割 |
|------|------|
| `MYT2026_ja.tex` | 前文・要旨・セクション `\input` |
| `sections/` | 本文の日本語訳 |
| `tables/` | 数値は英文と同一、キャプションのみ日本語 |
| `../refs.bib` / `../refs-extra.bib` | リポジトリルートの書誌（`MYT2026_ja.tex` から参照） |
| `fonts/` | HaranoAji OTF（gitignore；初回は下記スクリプト） |
| 図 | `\includegraphics{../docs/figures/...}` |

## ビルド

```bash
cd manuscript-ja
./scripts/fetch_fonts.sh   # 初回のみ（HaranoAji を fonts/ へ）
make pdf                   # → MYT2026_ja.pdf
make clean
```

必要: TeX Live の `lualatex`，ユーザ TeX 木の `luatexja`（本環境では user-mode で導入済み）。
