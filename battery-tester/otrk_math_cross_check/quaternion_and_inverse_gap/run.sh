#!/bin/sh
# Builds and runs both C++ checks in this directory against the vendored,
# unmodified reference/opentrackio clone (see ../../../reference/README.md
# for the pinned commit -- re-clone it first if reference/opentrackio/ is
# missing). No external dependencies beyond a C++11 compiler.
set -eu
cd "$(dirname "$0")"
REF=../../../reference/opentrackio
if [ ! -f "$REF/algebra.h" ]; then
  echo "error: $REF not found -- re-clone it per ../../../reference/README.md" >&2
  exit 1
fi
mkdir -p .build

echo "=== check_quaternion ==="
g++ -std=c++11 -I"$REF" check_quaternion.cpp -o .build/check_quaternion
./.build/check_quaternion

echo
echo "=== check_m4_inverse_gap ==="
g++ -std=c++11 -I"$REF" check_m4_inverse_gap.cpp "$REF/lens.cpp" "$REF/image.cpp" -o .build/check_m4_inverse_gap
./.build/check_m4_inverse_gap
