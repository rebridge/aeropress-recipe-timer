#!/usr/bin/env bash
# Regenerates everything in fab/ from the KiCad files. Run from hardware/pcb:  scripts/export.sh
# Needs kicad-cli (comes with KiCad 7 or newer).
set -euo pipefail
cd "$(dirname "$0")/.."
NAME=aeropress-timer
VER=v1.0
OUT=fab
TMP=$(mktemp -d)
mkdir -p "$OUT"
kicad-cli pcb export gerbers -o "$TMP/" \
  --layers F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask $NAME.kicad_pcb
kicad-cli pcb export drill -o "$TMP/" --excellon-separate-th --generate-map --map-format pdf $NAME.kicad_pcb
mkdir -p "$TMP/maps" && mv "$TMP"/*-drl_map.pdf "$TMP/maps/" 2>/dev/null || true
rm -f "$OUT/$NAME-$VER-gerbers.zip"
(cd "$TMP" && zip -q -j "$OLDPWD/$OUT/$NAME-$VER-gerbers.zip" ./*.g* ./*.drl)
kicad-cli sch export pdf -o "$OUT/$NAME-schematic.pdf" $NAME.kicad_sch
# 1:1 drilling template for the box floor (print at 100 %, no "fit to page")
kicad-cli pcb export pdf -o "$OUT/$NAME-drill-template-1to1.pdf" --layers Edge.Cuts,Cmts.User --black-and-white --ibt $NAME.kicad_pcb
rm -rf "$TMP"
unzip -l "$OUT/$NAME-$VER-gerbers.zip"
