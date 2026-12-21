"""Validate a project.json (lyk-dialux-project/1) before building the STF.

Usage:
    python check_spec.py PROJECT_JSON [--json]

Checks (references/project_spec.md, "Quy tắc kiểm tra"):
  * schema and required fields; room ids unique; polygon has >= 3 points, is simple
  * rooms do not overlap (shared edges allowed; shared area > 1e-4 m2 is an error)
  * every luminaire lies inside (or on the edge of) its room polygon
  * recessed / surface luminaires: z equals the room height (tolerance 0.01 m)
  * luminaire codes unique in the whole project; every type exists in luminaire_types
  * furniture boxes inside their room, not overlapping each other, not taller than the ceiling
  * names written to the STF are printable ASCII without '=', '[' or ']'
  * warning (not error) when source.confirmed_by_sales is not true

Exit code 0 = no errors (warnings allowed), 1 = errors found, 2 = file unreadable.
Other scripts import validate() from this module.
"""
from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dlx_common as dc  # noqa: E402

Z_TOL = 0.01
AREA_TOL = 1e-4
TOP_KEYS = ["schema", "project", "source", "origin", "defaults", "luminaire_types", "rooms"]
KNOWN_USES = {"bedroom", "kitchen", "bathroom", "living_dining", "loggia", "outdoor_service",
              "corridor", "office", "meeting_room", "hotel_room", "hotel_corridor", "lobby",
              "restaurant", "retail"}
MOUNTINGS = {"recessed", "surface", "pendant", "wall", "track"}


def validate(p: dict) -> dict:
    """Return {"errors": [...], "warnings": [...]} for a loaded project dict."""
    errors, warns = [], []
    E, W = errors.append, warns.append

    for k in TOP_KEYS:
        if k not in p:
            E(f"Thiếu trường cấp cao nhất '{k}'")
    if p.get("schema") != dc.SCHEMA:
        E(f"schema phải là '{dc.SCHEMA}' (đang là {p.get('schema')!r})")

    proj = p.get("project", {}) or {}
    for k in ("name", "description", "planner"):
        if k in proj and not dc.is_stf_safe(str(proj[k])):
            E(f"project.{k} phải là ASCII, không có = [ ]: {proj[k]!r}")
    if not proj.get("name"):
        E("project.name trống")

    src = p.get("source", {}) or {}
    if src.get("confirmed_by_sales") is not True:
        W("source.confirmed_by_sales chưa là true: sales chưa xác nhận kích thước, chưa nên chạy DIALux")

    defaults = p.get("defaults", {}) or {}
    if not isinstance(defaults.get("height"), (int, float)):
        E("defaults.height (cao trần) thiếu hoặc không phải số")

    types = p.get("luminaire_types", {}) or {}
    for code, t in types.items():
        if not code or not dc.is_stf_safe(code) or " " in code:
            E(f"Mã loại đèn '{code}' phải là ASCII, không dấu cách, không = [ ]")
        for k in ("flux_lm", "power_w"):
            if not isinstance(t.get(k), (int, float)) or t.get(k) <= 0:
                E(f"Loại {code}: {k} phải là số > 0")
        box = t.get("box_m")
        if not (isinstance(box, list) and len(box) == 3 and all(isinstance(v, (int, float)) and v > 0 for v in box)):
            E(f"Loại {code}: box_m phải là [dài, rộng, cao] > 0")
        if t.get("mounting") not in MOUNTINGS:
            E(f"Loại {code}: mounting '{t.get('mounting')}' không hợp lệ ({', '.join(sorted(MOUNTINGS))})")
        if t.get("shape") not in (0, 1):
            W(f"Loại {code}: shape nên là 0 (vuông) hoặc 1 (tròn)")
        if "general" not in t:
            W(f"Loại {code}: thiếu 'general', coi như false")

    rooms = p.get("rooms", []) or []
    if not rooms:
        E("Không có phòng nào")
    ids = [r.get("id") for r in rooms]
    for rid in {i for i in ids if ids.count(i) > 1}:
        E(f"Mã phòng trùng: {rid}")

    polys = {}
    used_types, codes = set(), {}
    for r in rooms:
        rid = r.get("id", "?")
        if not rid or not dc.is_stf_safe(str(rid)) or " " in str(rid):
            E(f"Mã phòng {rid!r} phải là ASCII, không dấu cách")
        if not dc.is_stf_safe(str(r.get("name", ""))) or not r.get("name"):
            E(f"{rid}: name phải có và là ASCII không dấu, không = [ ] (đang là {r.get('name')!r})")
        if r.get("use") not in KNOWN_USES:
            W(f"{rid}: use '{r.get('use')}' không có trong lux_targets.md")
        for k in ("target_lx", "workplane_m"):
            if not isinstance(r.get(k), (int, float)):
                W(f"{rid}: thiếu {k}")
        H = r.get("height", defaults.get("height"))
        if not isinstance(H, (int, float)) or H <= 0:
            E(f"{rid}: height không hợp lệ")
            H = None
        poly = r.get("polygon") or []
        try:
            poly = [(float(x), float(y)) for x, y in poly]
        except (TypeError, ValueError):
            E(f"{rid}: polygon phải là danh sách [x, y]")
            poly = []
        if len(poly) >= 2 and poly[0] == poly[-1]:
            W(f"{rid}: polygon lặp điểm đầu ở cuối; nên bỏ điểm cuối")
            poly = poly[:-1]
        if len(poly) < 3:
            E(f"{rid}: polygon cần ít nhất 3 điểm")
            continue
        if dc.area(poly) < AREA_TOL:
            E(f"{rid}: polygon có diện tích bằng 0")
            continue
        if dc.self_intersects(poly):
            E(f"{rid}: polygon tự cắt (thứ tự đỉnh sai?)")
            continue
        if dc.signed_area(poly) < 0:
            W(f"{rid}: polygon đang theo chiều kim đồng hồ; quy ước là ngược chiều")
        polys[rid] = poly

        for l in r.get("luminaires", []) or []:
            code = l.get("code", "?")
            codes.setdefault(code, []).append(rid)
            t = types.get(l.get("type"))
            if t is None:
                E(f"{rid}/{code}: loại '{l.get('type')}' không có trong luminaire_types")
            else:
                used_types.add(l.get("type"))
            try:
                x, y, z = float(l["x"]), float(l["y"]), float(l["z"])
            except (KeyError, TypeError, ValueError):
                E(f"{rid}/{code}: thiếu hoặc sai x, y, z")
                continue
            if not dc.point_in_polygon(x, y, poly, eps=1e-4):
                d = dc.dist_to_boundary(x, y, poly)
                E(f"{rid}/{code}: đèn ({x}, {y}) nằm ngoài phòng, cách mép {d:.2f} m")
            elif t and t.get("mounting") != "wall" and dc.dist_to_boundary(x, y, poly) < 0.1:
                W(f"{rid}/{code}: đèn cách tường dưới 0,1 m")
            if t and H is not None:
                if t.get("mounting") in ("recessed", "surface") and abs(z - H) > Z_TOL:
                    E(f"{rid}/{code}: đèn {t.get('mounting')} phải có z = cao trần {H} (đang {z})")
                elif not 0 < z <= H + Z_TOL:
                    E(f"{rid}/{code}: z = {z} phải nằm trong (0, {H}]")
            rot = l.get("rot", [0, 0, 0])
            if not (isinstance(rot, list) and len(rot) == 3):
                E(f"{rid}/{code}: rot phải là [rx, ry, rz]")

        boxes = []
        for f in r.get("furniture", []) or []:
            name = str(f.get("name", ""))
            if not name or not dc.is_stf_safe(name):
                E(f"{rid}: tên nội thất {name!r} phải là ASCII không dấu, không = [ ]")
            try:
                x0, y0, x1, y1, h = (float(f[k]) for k in ("x0", "y0", "x1", "y1", "h"))
            except (KeyError, TypeError, ValueError):
                E(f"{rid}/{name}: thiếu hoặc sai x0, y0, x1, y1, h")
                continue
            if x1 <= x0 or y1 <= y0 or h <= 0:
                E(f"{rid}/{name}: cần x1 > x0, y1 > y0, h > 0")
                continue
            box = dc.rect(x0, y0, x1, y1)
            outside = dc.area(box) - dc.intersection_area(box, poly)
            if outside > AREA_TOL:
                E(f"{rid}/{name}: hộp nội thất lòi ra ngoài phòng {outside:.3f} m2")
            if H is not None and h > H + Z_TOL:
                E(f"{rid}/{name}: cao {h} m vượt trần {H} m")
            boxes.append((name, x0, y0, x1, y1))
        for (na, ax0, ay0, ax1, ay1), (nb, bx0, by0, bx1, by1) in combinations(boxes, 2):
            ov = max(0.0, min(ax1, bx1) - max(ax0, bx0)) * max(0.0, min(ay1, by1) - max(ay0, by0))
            if ov > AREA_TOL:
                E(f"{rid}: nội thất '{na}' chồng lên '{nb}' {ov:.3f} m2")

    for code, where in codes.items():
        if len(where) > 1:
            E(f"Mã đèn trùng: {code} (phòng {', '.join(where)})")
    for code in types:
        if code not in used_types:
            W(f"Loại đèn {code} khai báo nhưng không dùng")

    for (ra, pa), (rb, pb) in combinations(polys.items(), 2):
        ov = dc.intersection_area(pa, pb)
        if ov > AREA_TOL:
            E(f"Phòng {ra} và {rb} chồng lên nhau {ov:.3f} m2")

    room_ids = set(ids)
    for item in p.get("linear", []) or []:
        if item.get("room") not in room_ids:
            W(f"linear {item.get('code')}: phòng '{item.get('room')}' không tồn tại")

    return {"errors": errors, "warnings": warns}


def main() -> int:
    dc.setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project_json")
    ap.add_argument("--json", action="store_true", help="print a machine-readable result")
    a = ap.parse_args()
    try:
        p = dc.load_project(a.project_json)
    except (OSError, ValueError) as e:
        print(f"Không đọc được {a.project_json}: {e}", file=sys.stderr)
        return 2
    res = validate(p)
    ok = not res["errors"]
    if a.json:
        n_l = sum(len(r.get("luminaires", []) or []) for r in p.get("rooms", []))
        n_f = sum(len(r.get("furniture", []) or []) for r in p.get("rooms", []))
        print(json.dumps({"ok": ok, **res, "counts": {"rooms": len(p.get("rooms", [])), "luminaires": n_l,
                                                     "furniture": n_f}}, ensure_ascii=False, indent=1))
    else:
        print(f"LỖI ({len(res['errors'])}):")
        for e in res["errors"]:
            print("  - " + e)
        print(f"CẢNH BÁO ({len(res['warnings'])}):")
        for w in res["warnings"]:
            print("  - " + w)
        print("KẾT QUẢ: " + ("ĐẠT, có thể dựng STF" if ok else "CÓ LỖI, sửa project.json trước"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
