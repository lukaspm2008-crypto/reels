#!/bin/bash
cd /home/claude/gum
F=($(python3 -c "import json;print(' '.join(map(str,json.load(open('timeline.json'))['F'])))"))
for s in 1 2 3 4 5 6 7 8 9 10 11; do
  n=${F[$((s-1))]}
  python3 gum3d.py $s $n > logs_shot$s.txt 2>&1
  echo "shot $s done $(date +%T) frames $(ls frames/shot$(printf %02d $s) | wc -l)/$n"
done
echo ALLDONE
