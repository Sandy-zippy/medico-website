#!/bin/bash
# 9 Dec 2026: 28 more Medico reels (URLs from the Meta Graph API, expire ~6 days). Run from repo root on this branch.
cd "$(dirname "$0")" && mkdir -p raw
while read f u; do [ -s "raw/$f" ] || curl -sL --fail -o "raw/$f" "$u" && echo "ok $f"; done < list3.txt
