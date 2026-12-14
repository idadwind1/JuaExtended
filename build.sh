#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
cc scripts/extract.c $(pkg-config --cflags --libs freetype2) -lm -o build/extract
build/extract sources/RoundedMplusBold.ttf -10 > build/outlines
python3 scripts/build.py
