#!/bin/sh
# Builds and runs the z-rotation numeric cross-check against the vendored,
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

echo "=== check_zrotation ==="
g++ -std=c++11 -I"$REF" check_zrotation.cpp -o .build/check_zrotation
./.build/check_zrotation
