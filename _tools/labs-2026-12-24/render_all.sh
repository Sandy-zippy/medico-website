#!/bin/bash
cd "$(dirname "$0")"
for v in hoods hoodclose hazardous ante; do python3 cleanroom.py $v out/cr-$v.png 64 2>&1 | grep -E 'Saved|rror'; done
