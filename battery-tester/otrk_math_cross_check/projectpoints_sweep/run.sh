#!/bin/sh
# Runs the full OpenCV projectPoints vs. lens.cpp sweep from scratch:
# regenerates cases.txt, rebuilds and reruns the lens.cpp driver against the
# vendored, unmodified reference/opentrackio clone, recomputes real-OpenCV
# ground truth, and reprints the comparison (matching results.txt).
#
# Needs a C++11 compiler and a Python venv with the pinned packages in
# requirements.txt (real OpenCV, via cv2.projectPoints -- not a
# reimplementation). Creates ./.venv on first run if one doesn't already
# exist; set OTRK_VENV to reuse an existing venv instead.
set -eu
cd "$(dirname "$0")"
REF=../../../reference/opentrackio
if [ ! -f "$REF/lens.cpp" ]; then
  echo "error: $REF not found -- re-clone it per ../../../reference/README.md" >&2
  exit 1
fi

VENV="${OTRK_VENV:-.venv}"
if [ ! -x "$VENV/bin/python3" ]; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install --quiet -r requirements.txt
fi

mkdir -p .build

"$VENV/bin/python3" gen_cases.py
g++ -std=c++11 -I"$REF" lens_cpp_driver.cpp "$REF/lens.cpp" "$REF/image.cpp" -o .build/lens_cpp_driver
./.build/lens_cpp_driver
"$VENV/bin/python3" opencv_groundtruth.py
"$VENV/bin/python3" compare.py
