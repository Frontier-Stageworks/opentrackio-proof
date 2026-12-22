#!/usr/bin/env python3
"""Pixel-exact comparison of freshly-rendered otrk_math example images against
the historical, committed reference images in reference/opentrackio/examples/.

Decodes PGM directly (pure stdlib). The historical images are PNG (one of
them, 01.png, is a 1-bit indexed-palette PNG -- pnmtopng's lossless encoding
of a pure black/white checkerboard); decoding arbitrary PNG (palette, filter
reconstruction, zlib) from scratch is out of scope here, so PNG decoding is
delegated to the single, well-tested `magick` call below and only that one
step is not pure-Python. All comparison arithmetic after that is plain
Python over raw bytes -- nothing here reimplements or reinterprets otrk_math's
own math.
"""
import subprocess
import sys
import os

CASES = ["01", "02", "03", "04", "05", "06", "07", "08", "09"]


def parse_pgm(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:2] == b"P5", f"{path}: not a raw PGM (P5)"
    # whitespace-separated header: magic, width, height, maxval, then exactly
    # one whitespace byte before the raw pixel data
    pos = 2
    fields = []
    while len(fields) < 3:
        while data[pos:pos + 1].isspace():
            pos += 1
        if data[pos:pos + 1] == b"#":
            while data[pos:pos + 1] != b"\n":
                pos += 1
            continue
        start = pos
        while not data[pos:pos + 1].isspace():
            pos += 1
        fields.append(int(data[start:pos]))
    pos += 1  # the single mandatory whitespace byte after maxval
    w, h, maxval = fields
    assert maxval == 255, f"{path}: expected maxval 255, got {maxval}"
    pixels = data[pos:pos + w * h]
    assert len(pixels) == w * h, f"{path}: truncated pixel data"
    return w, h, pixels


def png_to_pgm(png_path, pgm_path):
    # -depth 8 forces maxval=255 even for the 1-bit indexed-palette encoding
    # pnmtopng used for 01.png's pure black/white checkerboard (otherwise
    # magick emits a bilevel PGM with maxval=1).
    subprocess.run(["magick", png_path, "-depth", "8", pgm_path], check=True,
                    stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def compare_one(fresh_pgm, historical_png, tmp_pgm):
    png_to_pgm(historical_png, tmp_pgm)
    w1, h1, fresh = parse_pgm(fresh_pgm)
    w2, h2, hist = parse_pgm(tmp_pgm)
    assert (w1, h1) == (w2, h2), f"size mismatch: {w1}x{h1} vs {w2}x{h2}"
    n = w1 * h1
    nonzero = 0
    max_diff = 0
    sum_sq = 0
    bbox = None  # (xmin, ymin, xmax, ymax)
    for i in range(n):
        d = fresh[i] - hist[i]
        if d:
            ad = d if d > 0 else -d
            nonzero += 1
            sum_sq += ad * ad
            if ad > max_diff:
                max_diff = ad
            x, y = i % w1, i // w1
            if bbox is None:
                bbox = [x, y, x, y]
            else:
                if x < bbox[0]:
                    bbox[0] = x
                if y < bbox[1]:
                    bbox[1] = y
                if x > bbox[2]:
                    bbox[2] = x
                if y > bbox[3]:
                    bbox[3] = y
    rmse = (sum_sq / n) ** 0.5
    return dict(total=n, nonzero=nonzero, pct=100.0 * nonzero / n,
                max_diff=max_diff, rmse=rmse, bbox=bbox)


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "out"
    ref_dir = sys.argv[2] if len(sys.argv) > 2 else "../../../reference/opentrackio/examples"
    tmp_dir = sys.argv[3] if len(sys.argv) > 3 else ".build"
    os.makedirs(tmp_dir, exist_ok=True)

    rows = []
    for c in CASES:
        fresh = os.path.join(out_dir, f"{c}.pgm")
        historical = os.path.join(ref_dir, f"{c}.png")
        tmp_pgm = os.path.join(tmp_dir, f"historical_{c}.pgm")
        r = compare_one(fresh, historical, tmp_pgm)
        r["case"] = c
        rows.append(r)

    header = f"{'case':<6}{'nonzero_px':>12}{'% of image':>12}{'max |Δ|':>10}{'RMSE':>10}  bbox(xmin,ymin,xmax,ymax)"
    print(header)
    print("-" * len(header))
    for r in rows:
        bbox = r["bbox"] if r["bbox"] else "-"
        print(f"{r['case']:<6}{r['nonzero']:>12}{r['pct']:>11.4f}%{r['max_diff']:>10}{r['rmse']:>10.4f}  {bbox}")

    return rows


if __name__ == "__main__":
    main()
