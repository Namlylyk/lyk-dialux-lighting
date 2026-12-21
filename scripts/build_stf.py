"""Write a DIALux evo STF file (rooms, luminaires, furniture boxes) from project.json.

Usage:
    python build_stf.py PROJECT_JSON OUT_STF [--no-furniture] [--no-luminaires] [--force]

Format (checked in DIALux evo with the V12 trial): ASCII only, CRLF line endings,
[VERSION] / [PROJECT] / [ROOM.Rn] sections. Inside a room: PointK=x y 0, then
LumK=TYPE / LumK.Pos / LumK.Rot, then NrStruct=0, NrLums, NrFurns, then
FurnK=name / FurnK.Ref=ROOM.Rn.FK / FurnK.Pos=cx cy h/2 / FurnK.Rot=0 0 0 / FurnK.Size=sx sy h.
After all rooms: one [ROOM.Rn.FK] section per furniture box (Poly.Color=40 150 150 150)
and one [TYPECODE] section per luminaire type used (Manufacturer, Name, OrderNr, Box,
Shape, Load, Flux, NrLamps).

The project is validated first (check_spec.validate); errors stop the build unless --force.
Note: DIALux shows STF luminaires as placeholders; replace them with the real
photometry file with "Replace selected luminaires" (each STF type is its own type).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dlx_common as dc  # noqa: E402
from check_spec import validate  # noqa: E402

PROGNAME = "lyk-dialux-skill"
PROGVERS = "1.0"
FURN_COLOR = "40 150 150 150"


def build_lines(p: dict, furniture: bool = True, luminaires: bool = True) -> list[str]:
    f = dc.fmt
    proj, defaults = p["project"], p["defaults"]
    d_refl = defaults.get("reflectance", {}) or {}
    rooms = p["rooms"]
    lines = ["[VERSION]", "STFF=1.0", f"Progname={PROGNAME}", f"Progvers={PROGVERS}", "",
             "[PROJECT]", f"Name={dc.fold_ascii(proj.get('name', ''))}",
             f"Date={dc.fold_ascii(proj.get('date', ''))}",
             f"Planer={dc.fold_ascii(proj.get('planner', ''))}",
             f"Description={dc.fold_ascii(proj.get('description', ''))}",
             f"NrRooms={len(rooms)}"]
    lines += [f"Room{i}=ROOM.{r['id']}" for i, r in enumerate(rooms, 1)]

    furn_sections, used_types = [], []
    for r in rooms:
        rid = r["id"]
        refl = {**d_refl, **(r.get("reflectance") or {})}
        poly = [(float(x), float(y)) for x, y in r["polygon"]]
        if len(poly) > 1 and poly[0] == poly[-1]:
            poly = poly[:-1]
        lines += ["", f"[ROOM.{rid}]", f"Name={dc.fold_ascii(r['name'])}", "Description=",
                  f"Height={f(r.get('height', defaults['height']))}",
                  f"R_Ceiling={f(refl.get('ceiling', 0.7))}", f"R_Wall={f(refl.get('wall', 0.5))}",
                  f"R_Floor={f(refl.get('floor', 0.2))}", f"NrPoints={len(poly)}"]
        lines += [f"Point{k}={f(x)} {f(y)} 0" for k, (x, y) in enumerate(poly, 1)]
        lums = (r.get("luminaires") or []) if luminaires else []
        for k, l in enumerate(lums, 1):
            rot = l.get("rot") or [0, 0, 0]
            lines += [f"Lum{k}={l['type']}", f"Lum{k}.Pos={f(l['x'])} {f(l['y'])} {f(l['z'])}",
                      f"Lum{k}.Rot={' '.join(f(v) for v in rot)}"]
            if l["type"] not in used_types:
                used_types.append(l["type"])
        furns = (r.get("furniture") or []) if furniture else []
        lines += ["NrStruct=0", f"NrLums={len(lums)}", f"NrFurns={len(furns)}"]
        for k, b in enumerate(furns, 1):
            x0, y0, x1, y1, h = (float(b[key]) for key in ("x0", "y0", "x1", "y1", "h"))
            ref = f"ROOM.{rid}.F{k}"
            lines += [f"Furn{k}={dc.fold_ascii(b['name'])}", f"Furn{k}.Ref={ref}",
                      f"Furn{k}.Pos={f((x0 + x1) / 2)} {f((y0 + y1) / 2)} {f(h / 2)}",
                      f"Furn{k}.Rot=0 0 0", f"Furn{k}.Size={f(x1 - x0)} {f(y1 - y0)} {f(h)}"]
            furn_sections += ["", f"[{ref}]", f"Poly.Color={FURN_COLOR}"]
    lines += furn_sections

    types = p["luminaire_types"]
    for code in [c for c in types if c in used_types]:  # declaration order
        t = types[code]
        name = " ".join(s for s in (t.get("name", ""), t.get("article", "")) if s)
        box = t["box_m"]
        lines += ["", f"[{code}]", f"Manufacturer={dc.fold_ascii(t.get('brand', ''))}",
                  f"Name={dc.fold_ascii(name, 80)}", f"OrderNr={code}",
                  f"Box={' '.join(f(v) for v in box)}", f"Shape={int(t.get('shape', 1))}",
                  f"Load={f(t['power_w'])}", f"Flux={f(t['flux_lm'])}", "NrLamps=1"]
    return lines


def main() -> int:
    dc.setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project_json")
    ap.add_argument("out_stf")
    ap.add_argument("--no-furniture", action="store_true", help="leave furniture boxes out")
    ap.add_argument("--no-luminaires", action="store_true", help="leave luminaires out (rooms only)")
    ap.add_argument("--force", action="store_true", help="write even if validation finds errors")
    a = ap.parse_args()
    if Path(a.out_stf).suffix.lower() != ".stf":
        print(f"LỖI: file ra phải có đuôi .stf (đang là {a.out_stf}); không ghi để tránh đè .evo hay file khác.")
        return 1

    p = dc.load_project_or_exit(a.project_json)
    res = validate(p)
    for w in res["warnings"]:
        print("CẢNH BÁO: " + w)
    for e in res["errors"]:
        print("LỖI: " + e)
    if res["errors"] and not a.force:
        print(f"Không ghi STF: {len(res['errors'])} lỗi. Sửa project.json hoặc dùng --force.")
        return 1

    lines = build_lines(p, furniture=not a.no_furniture, luminaires=not a.no_luminaires)
    text = "\r\n".join(lines) + "\r\n"
    bad = [ln for ln in lines if not all(32 <= ord(ch) < 127 for ch in ln)]
    if bad:
        print(f"LỖI: dòng không phải ASCII: {bad[0]!r}")
        return 1
    out = Path(a.out_stf)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(text.encode("ascii"))

    n_r = len(p["rooms"])
    n_l = 0 if a.no_luminaires else sum(len(r.get("luminaires") or []) for r in p["rooms"])
    n_f = 0 if a.no_furniture else sum(len(r.get("furniture") or []) for r in p["rooms"])
    n_t = sum(1 for ln in lines if ln.startswith("OrderNr="))
    print(f"Đã ghi {out}: {n_r} phòng, {n_l} đèn, {n_t} loại đèn, {n_f} nội thất.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
