#!/bin/sh
# Thin wrapper to run.py, kept so this directory matches the uniform
# `./run.sh` entry point every sibling check in otrk_math_cross_check/ uses
# (and so battery-tester/otrk_math_cross_check/README.md's "Running
# everything" loop needs no special-casing). All the logic -- the
# coordinate-level check against the proven Lean formula, the image-level
# rendering comparison, fixture registration, and pass/fail/tolerance
# accounting -- lives in run.py, following the same registered-runner
# convention as ../../opencv_cross_check/run.py and
# ../../semantic_oracle/run.py.
#
# Dependencies: a C++11 compiler, Python 3 (stdlib only), and ImageMagick
# (`magick`) for PNG<->PGM conversion -- see README.md.
set -eu
cd "$(dirname "$0")"
exec python3 run.py "$@"
