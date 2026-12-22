#!/bin/sh
# Builds and runs check_tangential.cpp against the vendored, unmodified
# reference/opentrackio clone (see ../../../reference/README.md for the
# pinned commit -- re-clone it first if reference/opentrackio/ is missing).
# No external dependencies beyond a C++11 compiler.
set -eu
cd "$(dirname "$0")"
REF=../../../reference/opentrackio
if [ ! -f "$REF/lens.cpp" ]; then
  echo "error: $REF not found -- re-clone it per ../../../reference/README.md" >&2
  exit 1
fi
mkdir -p .build
g++ -std=c++11 -I"$REF" check_tangential.cpp "$REF/lens.cpp" "$REF/image.cpp" -o .build/check_tangential
./.build/check_tangential
