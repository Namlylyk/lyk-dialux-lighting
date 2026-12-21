"""Draw project.json geometry back onto the drawing image so the read-off can be checked.

Usage:
    python plan_overlay.py PROJECT_JSON PLAN_IMAGE OUT_PNG --px-per-m S --origin-px X0 Y0
                           [--no-furniture] [--no-luminaires]

Rooms: red outlines with the room id; luminaires: blue circles with their code
(drawn in orange when they fall outside their room); furniture: grey boxes.
A legend line, a 1 m scale bar and a cross at the origin are added.

Pixel mapping (image y axis points down):  px = X0 + x * S,  py = Y0 - y * S
(X0, Y0) is the pixel of the project origin (x = 0, y = 0); S is pixels per metre
(get it with px_to_m.py). Needs Pillow: python -m pip install pillow
The overlay is drawn even if project.json has validation errors (that is what it is for).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dlx_common as dc  # noqa: E402
from check_spec import validate  # noqa: E402

RED, BLUE, ORANGE, GREY, BLACK = (220, 30, 30), (20, 60, 230), (255, 140, 0), (110, 110, 110), (0, 0, 0)


def load_font(size: int):
    from PIL import ImageFont
    for name in ("arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def main() -> int:
    dc.setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project_json")
    ap.add_argument("plan_image")
    ap.add_argument("out_png")
    ap.add_argument("--px-per-m", type=float, required=True, help="pixels per metre on the image")
    ap.add_argument("--origin-px", type=float, nargs=2, required=True, metavar=("X0", "Y0"),
                    help="pixel position of the project origin (x=0, y=0)")
    ap.add_argument("--no-furniture", action="store_true")
    ap.add_argument("--no-luminaires", action="store_true")
    a = ap.parse_args()
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Thiếu Pillow. Cài bằng: python -m pip install pillow")
        return 2

    p = dc.load_project_or_exit(a.project_json)
    res = validate(p)
    if res["errors"]:
        print(f"Lưu ý: project.json có {len(res['errors'])} lỗi (vẫn vẽ để kiểm tra):")
        for e in res["errors"]:
            print("  - " + e)

    S, (X0, Y0) = a.px_per_m, a.origin_px

    def px(x, y):
        return X0 + x * S, Y0 - y * S

    base = Image.open(a.plan_image).convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fs = max(12, int(S * 0.16))
    font, small = load_font(fs), load_font(max(10, int(fs * 0.8)))
    lw = max(2, int(S / 40))
    outside = 0

    for r in p.get("rooms", []):
        poly = [(float(x), float(y)) for x, y in r.get("polygon", [])]
        if len(poly) < 3:
            continue
        if not a.no_furniture:
            for f in r.get("furniture") or []:
                (ax, ay), (bx, by) = px(f["x0"], f["y1"]), px(f["x1"], f["y0"])
                d.rectangle((ax, ay, bx, by), fill=GREY + (60,), outline=GREY + (255,), width=max(1, lw // 2))
        pts = [px(x, y) for x, y in poly]
        d.line(pts + [pts[0]], fill=RED + (255,), width=lw)
        x0, y0, x1, y1 = dc.bbox(poly)
        tx, ty = px(x0, y1)
        d.text((tx + lw + 3, ty + lw + 2), f"{r.get('id')} {dc.fold_ascii(r.get('name', ''))}",
               fill=RED + (255,), font=font)
        if a.no_luminaires:
            continue
        rad = max(5, S * 0.08)
        for l in r.get("luminaires") or []:
            cx, cy = px(float(l["x"]), float(l["y"]))
            inside = dc.point_in_polygon(float(l["x"]), float(l["y"]), poly, eps=1e-4)
            col = BLUE if inside else ORANGE
            outside += not inside
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=col + (255,), width=lw)
            d.text((cx + rad + 2, cy - rad - 2), str(l.get("code", "")), fill=col + (255,), font=small)

    # origin cross
    ox, oy = px(0, 0)
    d.line((ox - 12, oy, ox + 12, oy), fill=BLACK + (255,), width=2)
    d.line((ox, oy - 12, ox, oy + 12), fill=BLACK + (255,), width=2)
    # legend + 1 m scale bar, top-left on a white strip
    W, H = base.size
    pad = 8
    legend = "Do: phong | Xanh: den (cam = ngoai phong) | Xam: noi that | + : goc toa do"
    strip_h = fs * 2 + 3 * pad + 10
    d.rectangle((0, 0, min(W, max(int(S) + 2 * pad, int(len(legend) * fs * 0.55)) + 2 * pad), strip_h),
                fill=(255, 255, 255, 220))
    d.text((pad, pad), legend, fill=BLACK + (255,), font=font)
    by_ = pad * 2 + fs + 8
    d.line((pad, by_, pad + S, by_), fill=BLACK + (255,), width=3)
    for xx in (pad, pad + S):
        d.line((xx, by_ - 6, xx, by_ + 6), fill=BLACK + (255,), width=2)
    d.text((pad + S + 8, by_ - fs // 2 - 2), "1 m", fill=BLACK + (255,), font=font)

    out = Image.alpha_composite(base, layer).convert("RGB")
    Path(a.out_png).parent.mkdir(parents=True, exist_ok=True)
    out.save(a.out_png)
    n_l = sum(len(r.get("luminaires") or []) for r in p.get("rooms", []))
    n_f = sum(len(r.get("furniture") or []) for r in p.get("rooms", []))
    print(f"Đã ghi {a.out_png} ({W}x{H} px, {S:g} px/m): {len(p.get('rooms', []))} phòng, {n_l} đèn, "
          f"{n_f} nội thất; đèn ngoài phòng: {outside}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
