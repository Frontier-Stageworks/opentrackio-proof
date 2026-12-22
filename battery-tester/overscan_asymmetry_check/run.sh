#!/bin/sh
# Plain-arithmetic numeric counterexample, no dependencies beyond python3.
set -eu
cd "$(dirname "$0")"
python3 overscan_check.py
