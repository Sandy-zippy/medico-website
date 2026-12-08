#!/bin/bash
# Downloads Medico own Instagram reels (URLs from the Meta Graph API, 8 Dec 2026) into _footage/raw/
cd "$(dirname "$0")" && mkdir -p raw
while read f u; do [ -s "raw/$f" ] || curl -sL --fail -o "raw/$f" "$u" && echo "ok $f"; done < list.txt
ls -la raw
