#!/usr/bin/env bash
# Fetch HaranoAji OTFs into manuscript-ja/fonts/ (luatexja default Japanese fonts).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/fonts"
mkdir -p "$DEST"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
curl -fsSL -o "$TMP/HaranoAjiFonts.zip" \
  "https://github.com/trueroad/HaranoAjiFonts/archive/refs/heads/master.zip"
unzip -qo "$TMP/HaranoAjiFonts.zip" -d "$TMP"
cp "$TMP"/HaranoAjiFonts-master/HaranoAji{Mincho,Gothic}-{Regular,Medium,Bold}.otf "$DEST/"
ls -la "$DEST"
