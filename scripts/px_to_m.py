"""Calibrate a drawing image (pixels per metre) and convert pixel coordinates to metres.

Usage:
  1) Scale from two reference points with a known real distance:
        python px_to_m.py scale --p1 PX1 PY1 --p2 PX2 PY2 --dist METRES
  2) Scale from overall extents (outer walls) in pixels and metres:
        python px_to_m.py scale --extent-x PX_LEFT PX_RIGHT --width-m W
                                [--extent-y PY_TOP PY_BOTTOM --height-m H]
     With both directions it prints each scale and the difference (> 2 % usually
     means a misread dimension or a stretched image) and uses the mean.
  3) Convert a CSV of pixel coordinates to metres:
        python px_to_m.py convert IN.csv --px-per-m S --origin-px X0 Y0 [--out OUT.csv]
                                  [--decimals 2] [--json]
     IN.csv columns: name,px,py              (points: luminaires)
                 or: name,px0,py0,px1,py1    (boxes: furniture, room rectangles)
     Output columns: name,x,y  or  name,x0,y0,x1,y1 (corners sorted so x0<x1, y0<y1).
     --json prints the rows as JSON objects to paste into project.json.

Mapping (image y axis points down): x = (px - X0) / S,  y = (Y0 - py) / S
where (X0, Y0) is the pixel of the project origin (bottom-left outer wall corner).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dlx_common as dc  # noqa: E402


def cmd_scale(a) -> int:
    if a.p1 and a.p2 and a.dist:
        d_px = math.dist(a.p1, a.p2)
        s = d_px / a.dist
        print(f"Khoảng cách {d_px:.1f} px = {a.dist:g} m -> {s:.2f} px/m")
        print(f"px_per_m={s:.2f}")
        return 0
    scales = []
    if a.extent_x and a.width_m:
        sx = abs(a.extent_x[1] - a.extent_x[0]) / a.width_m
        scales.append(sx)
        print(f"Ngang: {abs(a.extent_x[1] - a.extent_x[0]):.1f} px / {a.width_m:g} m = {sx:.2f} px/m")
    if a.extent_y and a.height_m:
        sy = abs(a.extent_y[1] - a.extent_y[0]) / a.height_m
        scales.append(sy)
        print(f"Dọc: {abs(a.extent_y[1] - a.extent_y[0]):.1f} px / {a.height_m:g} m = {sy:.2f} px/m")
    if not scales:
        print("Cần --p1 --p2 --dist, hoặc --extent-x --width-m (và/hoặc --extent-y --height-m)")
        return 1
    s = sum(scales) / len(scales)
    if len(scales) == 2:
        diff = abs(scales[0] - scales[1]) / s * 100
        print(f"Chênh ngang/dọc: {diff:.1f}%" + ("  <- lớn hơn 2%, kiểm tra lại kích thước hoặc ảnh bị kéo giãn"
                                                 if diff > 2 else ""))
    if a.extent_x and a.extent_y:
        print(f"Gốc tọa độ gợi ý (góc dưới trái): --origin-px {min(a.extent_x):g} {max(a.extent_y):g}")
    print(f"px_per_m={s:.2f}")
    return 0


def cmd_convert(a) -> int:
    S, (X0, Y0) = a.px_per_m, a.origin_px
    nd = a.decimals

    def to_m(px, py):
        return round((px - X0) / S, nd), round((Y0 - py) / S, nd)

    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("CSV trống")
        return 1
    cols = {c.strip().lower() for c in rows[0].keys()}
    out = []
    try:
        if {"px0", "py0", "px1", "py1"} <= cols:
            for r in rows:
                r = {k.strip().lower(): v for k, v in r.items()}
                xa, ya = to_m(float(r["px0"]), float(r["py0"]))
                xb, yb = to_m(float(r["px1"]), float(r["py1"]))
                out.append({"name": r["name"], "x0": min(xa, xb), "y0": min(ya, yb),
                            "x1": max(xa, xb), "y1": max(ya, yb)})
        elif {"px", "py"} <= cols:
            for r in rows:
                r = {k.strip().lower(): v for k, v in r.items()}
                x, y = to_m(float(r["px"]), float(r["py"]))
                out.append({"name": r["name"], "x": x, "y": y})
        else:
            print("CSV cần cột name,px,py hoặc name,px0,py0,px1,py1")
            return 1
    except (KeyError, ValueError) as e:
        print(f"Lỗi đọc CSV: {e}")
        return 1
    fields = list(out[0].keys())
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(out)
        print(f"Đã ghi {a.out} ({len(out)} dòng)")
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    elif not a.out:
        print(",".join(fields))
        for r in out:
            print(",".join(str(r[k]) for k in fields))
    return 0


def main() -> int:
    dc.setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scale", help="compute pixels per metre")
    s.add_argument("--p1", type=float, nargs=2, metavar=("PX", "PY"))
    s.add_argument("--p2", type=float, nargs=2, metavar=("PX", "PY"))
    s.add_argument("--dist", type=float, help="real distance between p1 and p2 (m)")
    s.add_argument("--extent-x", type=float, nargs=2, metavar=("PX_LEFT", "PX_RIGHT"))
    s.add_argument("--width-m", type=float)
    s.add_argument("--extent-y", type=float, nargs=2, metavar=("PY_TOP", "PY_BOTTOM"))
    s.add_argument("--height-m", type=float)
    c = sub.add_parser("convert", help="convert a CSV of pixel coordinates to metres")
    c.add_argument("csv")
    c.add_argument("--px-per-m", type=float, required=True)
    c.add_argument("--origin-px", type=float, nargs=2, required=True, metavar=("X0", "Y0"))
    c.add_argument("--out")
    c.add_argument("--decimals", type=int, default=2)
    c.add_argument("--json", action="store_true")
    a = ap.parse_args()
    return cmd_scale(a) if a.cmd == "scale" else cmd_convert(a)


if __name__ == "__main__":
    sys.exit(main())
