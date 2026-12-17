#!/bin/sh
# Render a .pptx to PNG pages with PowerPoint (one deck at a time; a lock directory serialises callers).
# Usage: sh work/yingjie-ma/deck/render.sh deck.pptx out_dir
set -e
DIR=$(cd "$(dirname "$0")" && pwd)
IN=$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")
OUT=$(mkdir -p "$2" && cd "$2" && pwd -P)
LOCK=/tmp/ee608_pptx_render.lock
while ! mkdir "$LOCK" 2>/dev/null; do sleep 2; done
trap 'rmdir "$LOCK"' EXIT
PDF="${IN%.pptx}.render.pdf"; rm -f "$PDF" "$OUT"/p*.png   # next to the deck: PowerPoint's sandbox can write there
osascript - "$IN" "$PDF" "$(basename "$IN")" <<'OSA' >/dev/null
on run argv
  set inPath to item 1 of argv
  set pdfPath to item 2 of argv
  set baseName to item 3 of argv
  tell application "Microsoft PowerPoint"
    repeat with q in (get presentations)
      if name of q is baseName then close q saving no
    end repeat
    open POSIX file inPath
    delay 2
    set p to missing value
    repeat with q in (get presentations)
      if name of q is baseName then set p to q
    end repeat
    save p in POSIX file pdfPath as save as PDF
    close p saving no
  end tell
end run
OSA
swift "$DIR/render.swift" "$PDF" "$OUT"
mv "$PDF" "$OUT/preview.pdf"
