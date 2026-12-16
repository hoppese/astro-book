#!/bin/zsh
# Double-click to edit the PHYS 115 course site (Bridges, class pages, book chapters) in the browser. Close this window to stop.
cd "$(dirname "$0")"
(sleep 1.5; open "http://localhost:8137/astro-book/") &
exec python3 serve.py 8137
