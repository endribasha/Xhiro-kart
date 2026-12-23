#!/bin/bash
# Rifà la rifinitura dei kart partendo dai kart com'erano prima (cartella con i .glb originali).
# uso: tools/blender/piloti/tutti.sh <python con bpy> <cartella originali> <cartella di lavoro> [id ...]
set -e; cd "$(dirname "$0")/../../.."; PY=$1 O=$2 L=$3; shift 3; mkdir -p $L/raw $L/rif; T=tools/kart
IDS=${@:-$(ls $O | sed -n 's/\.glb$//p' | grep -v '^shote$')} # Shote: dopo rifinisci.py passa da sorriso_shote.py
uno(){ [ -f $L/raw/$1.glb ] || node $T/unmeshopt.mjs $O/$1.glb $L/raw/$1.glb >/dev/null; $PY tools/blender/piloti/rifinisci.py $L/raw/$1.glb $L/rif/$1.glb $1 | grep triangoli
 D=assets/04-game/karts/$1.glb; if [ $1 = genti ]; then node $T/aggiungirif.mjs $O/genti.glb $L/rif/genti.glb $D; else node $T/wrapkart.mjs $L/rif/$1.glb $L/rif/$1.json $D --texture-pronta | grep KB; fi; }
export -f uno; export PY O L T; echo $IDS | tr ' ' '\n' | xargs -P 3 -I{} bash -c 'uno {}'
