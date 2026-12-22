#!/bin/sh
# Plain-arithmetic numeric cross-check, no dependencies beyond python3.
set -eu
cd "$(dirname "$0")"
python3 check_principal_point.py
