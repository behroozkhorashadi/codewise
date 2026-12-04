#!/bin/zsh
# Rebuild the accessible (tagged) PDF from the formatted Word file.
# Usage: ./build_pdf.sh IN.docx OUT.pdf "Title" "Author"
# Needs: Apple Pages, and a Python with pikepdf (pip install -r requirements.txt)
set -euo pipefail
IN=${1:a}; OUT=${2:a}; TITLE=$3; AUTHOR=$4
PY=${PYTHON:-python3}
HERE=${0:a:h}
TMP=$(mktemp -d)
osascript <<OSA
tell application "Pages"
  set d to open POSIX file "$IN"
  export d to POSIX file "$TMP/raw.pdf" as PDF
  close d saving no
end tell
OSA
$PY "$HERE/pdffix.py"    "$TMP/raw.pdf"  "$TMP/a.pdf" "$TITLE" "$AUTHOR"
$PY "$HERE/structfix.py" "$TMP/a.pdf"    "$TMP/b.pdf"
$PY "$HERE/mctag.py"     "$TMP/b.pdf"    "$OUT"
$PY "$HERE/tags.py" "$OUT" /H1,/H2
rm -rf "$TMP"
echo "Wrote $OUT. Check the heading list above, then run Acrobat's Full Check."
