#!/usr/bin/env bash
# Word-like (token-level) LaTeX diff PDF via latexdiff.
# Deletes: red strikeout; inserts: blue underline.
#
# Usage (from manuscript/ or repo root):
#   ./latex-word-diff.sh [OLD_REV]
# Default OLD_REV=HEAD (working tree vs last commit).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OLD_REV="${1:-HEAD}"
OUT="${ROOT}/manuscript/paper-diff.pdf"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/latex-word-diff.XXXXXX")"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

export PATH="/Library/TeX/texbin:${PATH:-}"
for bin in latexpand latexdiff latexmk; do
  command -v "$bin" >/dev/null || { echo "missing: $bin" >&2; exit 1; }
done

mkdir -p "$TMP/old" "$TMP/new"
git -C "$ROOT" archive "$OLD_REV" manuscript refs.bib refs-extra.bib \
  | tar -x -C "$TMP/old"
cp -R "$ROOT/manuscript" "$TMP/new/"
cp "$ROOT/refs.bib" "$ROOT/refs-extra.bib" "$TMP/new/"

# Figures are gitignored; always point at the working-tree copies.
mkdir -p "$TMP/old/docs" "$TMP/new/docs"
ln -sfn "$ROOT/docs/figures" "$TMP/old/docs/figures"
ln -sfn "$ROOT/docs/figures" "$TMP/new/docs/figures"

( cd "$TMP/old/manuscript" && latexpand paper.tex > "$TMP/old-flat.tex" )
( cd "$TMP/new/manuscript" && latexpand paper.tex > "$TMP/new-flat.tex" )

latexdiff --type=UNDERLINE --subtype=SAFE --floattype=FLOATSAFE \
  "$TMP/old-flat.tex" "$TMP/new-flat.tex" > "$TMP/new/manuscript/paper-diff.tex"

# Missing figures must not block a text-centric review PDF.
perl -i -pe 's/\\usepackage\{graphicx\}/\\usepackage[draft]{graphicx}/' \
  "$TMP/new/manuscript/paper-diff.tex"

( cd "$TMP/new/manuscript" && latexmk -pdf -interaction=nonstopmode paper-diff.tex )
cp -f "$TMP/new/manuscript/paper-diff.pdf" "$OUT"
echo "Wrote $OUT"
