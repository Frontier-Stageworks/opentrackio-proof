#!/bin/sh
# Plain-arithmetic numeric counterexamples, no dependencies beyond python3.
set -eu
cd "$(dirname "$0")"
python3 overscan_check.py
echo
echo "=== DeltaC robustness sweep (follow-up audit check) ==="
python3 overscan_check_deltaC_sweep.py
