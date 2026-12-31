#!/usr/bin/env python3
"""
Extract calibrated cumulative gap distribution curves from the vector PDF figures of
Charbonneau et al., Phys. Rev. E 104, 014102 (2021) [arXiv:2011.10899v3]:
  - Fig. 4(a): 2D 20% log-normal polydisperse disks (OC), N in {256, 1024, 4096, 16384}
  - Fig. 2(b): 3D monodisperse hard spheres (OC), N in {256, 1024, 4096, 16384}

Reads the raw PDF content streams, locates the axis major tick marks directly in PDF
user-space coordinates, maps the four curve polylines to (log10 h, log10 cdf), and
writes a self-documenting JSON file with SHA-256 provenance digests.

Dependencies: Python 3 standard library + numpy only.
"""
import argparse
import hashlib
import json
import re
import zlib
from pathlib import Path
import numpy as np


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_pdf_content(pdf_path: Path):
    data = pdf_path.read_bytes()
    streams = re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S)
    content = b""
    for s in streams:
        try:
            d = zlib.decompress(s)
        except Exception:
            d = s
        if b" m" in d and b" l" in d:
            content += b"\n" + d
    tokens = content.decode("latin1", errors="ignore").split()

    paths = []
    segs = []
    cur_path = []
    cur_pt = None
    color = None
    stack = []
    for tok in tokens:
        if tok in ("RG", "rg"):
            if len(stack) >= 3:
                color = tuple(round(float(x), 4) for x in stack[-3:])
            stack.clear()
        elif tok == "m":
            if len(cur_path) > 20:
                paths.append((color, cur_path))
            pt = (float(stack[-2]), float(stack[-1]))
            cur_path = [pt]
            cur_pt = pt
            stack.clear()
        elif tok == "l":
            pt = (float(stack[-2]), float(stack[-1]))
            cur_path.append(pt)
            if cur_pt is not None:
                segs.append((cur_pt, pt))
            cur_pt = pt
            stack.clear()
        elif tok in ("S", "s", "f", "F", "B", "n", "h", "re"):
            if len(cur_path) > 20:
                paths.append((color, cur_path))
            cur_path = []
            cur_pt = None
            stack.clear()
        else:
            try:
                float(tok)
                stack.append(tok)
            except ValueError:
                stack.clear()
    if len(cur_path) > 20:
        paths.append((color, cur_path))
    return paths, segs


def calibrate_2d_fig4a(pdf_path: Path):
    paths, segs = parse_pdf_content(pdf_path)
    # Major bottom ticks of panel (a): vertical segments of length ~3.5 around y in [215, 221]
    xt = sorted(set(
        round(a[0], 6) for a, b in segs
        if abs(a[0] - b[0]) < 1e-3 and 3.0 < abs(a[1] - b[1]) < 4.0 and 215.0 < min(a[1], b[1]) < 218.0
    ))
    # Major left ticks of panel (a): horizontal segments of length ~3.5 around x in [70, 76], y < 225
    yt = sorted(set(
        round(a[1], 6) for a, b in segs
        if abs(a[1] - b[1]) < 1e-3 and 3.0 < abs(a[0] - b[0]) < 4.0 and 70.0 < min(a[0], b[0]) < 73.0 and a[1] < 225.0
    ))
    assert len(xt) == 6, f"Expected 6 major x-ticks in 2D Fig 4(a), got {xt}"
    assert len(yt) == 5, f"Expected 5 major y-ticks in 2D Fig 4(a), got {yt}"
    # x ticks correspond to log10(h) = -10, -8, -6, -4, -2, 0
    # y ticks correspond to log10(cdf) = 0, -2, -4, -6, -8 (y increases downward in PDF panel)
    x_min, x_max = xt[0], xt[-1]
    y_top, y_bot = yt[0], yt[-1]
    sizes = [256, 1024, 4096, 16384]
    curves = {}
    for idx, N in enumerate(sizes):
        pts = np.array(paths[idx][1], dtype=float)
        lh = -10.0 + 10.0 * (pts[:, 0] - x_min) / (x_max - x_min)
        lc = 0.0 - 8.0 * (pts[:, 1] - y_top) / (y_bot - y_top)
        curves[str(N)] = [[round(float(a), 6), round(float(b), 6)] for a, b in zip(lh, lc)]
    return curves, {"x_ticks_pdf": xt, "y_ticks_pdf": yt, "sha256": sha256_file(pdf_path)}


def calibrate_3d_fig2b(pdf_path: Path):
    paths, segs = parse_pdf_content(pdf_path)
    # Panel (b) is the right-hand top panel (x > 430, y < 210)
    xt = sorted(set(
        round(a[0], 6) for a, b in segs
        if abs(a[0] - b[0]) < 1e-3 and 3.0 < abs(a[1] - b[1]) < 4.0
        and 199.0 < min(a[1], b[1]) < 202.0 and a[0] > 430.0
    ))
    yt = sorted(set(
        round(a[1], 6) for a, b in segs
        if abs(a[1] - b[1]) < 1e-3 and 3.0 < abs(a[0] - b[0]) < 4.0
        and 437.0 < min(a[0], b[0]) < 441.0 and a[1] < 210.0
    ))
    assert len(xt) == 6, f"Expected 6 major x-ticks in 3D Fig 2(b), got {xt}"
    assert len(yt) == 5, f"Expected 5 major y-ticks in 3D Fig 2(b), got {yt}"
    x_min, x_max = xt[0], xt[-1]
    y_top, y_bot = yt[0], yt[-1]
    sizes = [256, 1024, 4096, 16384]
    curves = {}
    for idx, N in enumerate(sizes):
        pts = np.array(paths[idx][1], dtype=float)
        lh = -10.0 + 10.0 * (pts[:, 0] - x_min) / (x_max - x_min)
        lc = 0.0 - 8.0 * (pts[:, 1] - y_top) / (y_bot - y_top)
        curves[str(N)] = [[round(float(a), 6), round(float(b), 6)] for a, b in zip(lh, lc)]
    return curves, {"x_ticks_pdf": xt, "y_ticks_pdf": yt, "sha256": sha256_file(pdf_path)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fig2d", type=Path, required=True, help="Path to Scaling-gaps--2d-HS--log-correction--w-left_linear_Nannot.pdf")
    ap.add_argument("--fig3d", type=Path, required=True, help="Path to Scaling-gaps--3d-HS--w-left_linear_Nannot.pdf")
    ap.add_argument("--out", type=Path, required=True, help="Output JSON path")
    args = ap.parse_args()

    c2, m2 = calibrate_2d_fig4a(args.fig2d)
    c3, m3 = calibrate_3d_fig2b(args.fig3d)
    payload = {
        "source": "Charbonneau et al., Phys. Rev. E 104, 014102 (2021) [arXiv:2011.10899v3]",
        "fig4a_2d_meta": m2,
        "fig2b_3d_meta": m3,
        "charb2d": c2,
        "charb3d": c3,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"Wrote {args.out} ({args.out.stat().st_size} bytes)")
    for tag, d in [("2D Fig 4(a)", c2), ("3D Fig 2(b)", c3)]:
        print(f"  {tag}: " + ", ".join(f"N={k}:{len(v)} pts" for k, v in d.items()))


if __name__ == "__main__":
    main()
