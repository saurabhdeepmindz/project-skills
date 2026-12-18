#!/usr/bin/env bash
# build.sh - one command: draw, Word, HTML site, check.
# Usage: scripts/build.sh path/to/HLD-v1.md [site_folder] [--icons ICON_PACK] [--link-map URL=LOCALDIR]
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
MD="$1"; shift; SITE=""; ICONS=(); REST=()
while [ $# -gt 0 ]; do case "$1" in --icons) ICONS=(--icons "$2"); shift 2;; --*) REST+=("$1" "$2"); shift 2;; *) SITE="$1"; shift;; esac; done
DIR="$(cd "$(dirname "$MD")" && pwd)"; NAME="$(basename "${MD%.md}")"
python3 "$HERE/render_diagrams.py" "$MD" --out "$DIR/diagrams"
python3 "$HERE/render_bands.py" "$MD" --out "$DIR/diagrams" "${ICONS[@]}"
python3 "$HERE/render_docx.py" "$MD" --out "$DIR/$NAME.docx" --diagrams "$DIR/diagrams"
python3 "$HERE/render_html.py" "$MD" --out "$DIR/$NAME.html" --diagrams "$DIR/diagrams" "${ICONS[@]}"
if [ -n "$SITE" ]; then python3 "$HERE/render_html.py" "$MD" --site "$SITE" --diagrams "$DIR/diagrams" --download "$DIR/$NAME.docx" "${ICONS[@]}"; fi
python3 "$HERE/verify.py" "$MD" --docx "$DIR/$NAME.docx" --html "$DIR/$NAME.html" "${REST[@]}"
