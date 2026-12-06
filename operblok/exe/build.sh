#!/bin/sh
# Сборка ZavOperblok.exe из ../pult.html (нужен mingw-w64: apt-get install gcc-mingw-w64-x86-64; Python 3 с Pillow для иконки)
set -e
cd "$(dirname "$0")"
OUT="${1:-ZavOperblok.exe}"
B=$(mktemp -d)
cp ../pult.html "$B/pult.html"
python3 bin2h.py "$B/pult.html" "$B/pult_html.h"
python3 make_icon.py "$B/app.ico"
cp res.rc "$B/res.rc"
x86_64-w64-mingw32-windres "$B/res.rc" -O coff -o "$B/res.o"
x86_64-w64-mingw32-gcc -O2 -municode -mwindows -I"$B" launcher.c "$B/res.o" -o "$OUT" -lshell32 -lole32 -s -static
rm -rf "$B"
ls -l "$OUT"
