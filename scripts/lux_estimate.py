"""Quick lux estimate per room from project.json (before or alongside DIALux).

Usage:
    python lux_estimate.py PROJECT_JSON OUT_XLSX [--ldt TYPE=path.ldt ...] [--md OUT_MD]
                           [--no-photometry-files] [--force]

Lumen method for every room:
    k  = A / (hm * perimeter / 2),  hm = luminaire height - workplane height
    UF = table for direct recessed downlights, reflectances 0.7/0.5/0.2 (linear interpolation,
         clamped outside 0.3..3.0)
    Em_general = sum(flux of general luminaires) * UF * MF / A
    Em_all     = Em_general + sum(flux * factor) * UF * MF / A for non-general luminaires
                 (factor: pendant 0.6, wall 0.5, spot and other 0.3)
    Status: Đạt (>= 90 % of target), Thiếu (< 90 %), Dư (> 150 %).
    Lumens needed per general luminaire = target * A / (n_general * UF * MF).

Point-by-point (only for rooms where every general luminaire type has a photometry file):
    grid 0.25 m inside the polygon, minus a 0.5 m border band (0.2 m if the room is
    narrower than 2 m), direct E = I * cos^3(gamma) / h^2 with MF, plus a Sumpner
    inter-reflection term; reports Em, Emin, U0.

Photometry: --ldt TYPE=path (EULUMDAT .ldt or IES .ies, repeatable). Without --ldt for a
type, the type's photometry_file from project.json is used when that file exists
(turn off with --no-photometry-files). Files are read by a built-in reader (standard
library), so pyldt is not needed. openpyxl is needed for the xlsx output.

These are estimates, not DIALux results.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dlx_common as dc  # noqa: E402
from check_spec import validate  # noqa: E402

UF_K = [0.3, 0.4, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0]
UF_V = [0.33, 0.39, 0.50, 0.59, 0.66, 0.72, 0.76, 0.82, 0.86, 0.89]
FACTORS = {"pendant": 0.6, "wall": 0.5, "other": 0.3}
GRID_STEP = 0.25
HEADER_FILL = "1F6F5C"


def uf_from_k(k: float) -> float:
    if k <= UF_K[0]:
        return UF_V[0]
    if k >= UF_K[-1]:
        return UF_V[-1]
    for i in range(len(UF_K) - 1):
        if UF_K[i] <= k <= UF_K[i + 1]:
            t = (k - UF_K[i]) / (UF_K[i + 1] - UF_K[i])
            return UF_V[i] + t * (UF_V[i + 1] - UF_V[i])
    return UF_V[-1]


def factor_for(t: dict) -> float:
    if t.get("general"):
        return 1.0
    return FACTORS.get(t.get("mounting"), FACTORS["other"])


def grid_points(poly, band: float):
    x0, y0, x1, y1 = dc.bbox(poly)
    pts = []
    y = y0 + band + GRID_STEP / 2
    while y < y1 - band:
        x = x0 + band + GRID_STEP / 2
        while x < x1 - band:
            if dc.point_in_polygon(x, y, poly, eps=0) and dc.dist_to_boundary(x, y, poly) >= band - 1e-9:
                pts.append((x, y))
            x += GRID_STEP
        y += GRID_STEP
    return pts


def point_grid(room, gen, phot, mf, H, refl):
    """Direct point-by-point on the work plane + Sumpner term. gen: list of (lum, type_code)."""
    poly = room["_poly"]
    wp = float(room.get("workplane_m", 0.0))
    bx0, by0, bx1, by1 = dc.bbox(poly)
    band = 0.5 if min(bx1 - bx0, by1 - by0) >= 2.0 else 0.2
    pts = grid_points(poly, band)
    if not pts:
        band = 0.0
        pts = grid_points(poly, 0.0)
    if not pts:
        return None
    vals = []
    for x, y in pts:
        e = 0.0
        for l, code in gen:
            h = float(l["z"]) - wp
            if h <= 0:
                continue
            dx, dy = x - float(l["x"]), y - float(l["y"])
            d = math.hypot(dx, dy)
            g = math.degrees(math.atan2(d, h))
            rz = float((l.get("rot") or [0, 0, 0])[2])
            c = math.degrees(math.atan2(dy, dx)) - rz
            e += phot[code].intensity(c, g) * math.cos(math.radians(g)) ** 3 / h ** 2
        vals.append(e * mf)
    A, P = dc.area(poly), dc.perimeter(poly)
    a_tot = 2 * A + P * H
    rho = (A * refl["ceiling"] + A * refl["floor"] + P * H * refl["wall"]) / a_tot
    flux = sum(phot[code].flux for _, code in gen)
    e_ind = flux * mf * rho / (a_tot * (1 - rho))
    em = sum(vals) / len(vals) + e_ind
    emin = min(vals) + e_ind
    return dict(em=em, emin=emin, u0=emin / em if em else 0.0, e_ind=e_ind, n_pts=len(pts), band=band)


def estimate(p: dict, phot: dict | None = None):
    """Return (room_rows, lum_rows). phot: {type_code: dc.Photometry}."""
    phot = phot or {}
    types, defaults = p["luminaire_types"], p["defaults"]
    d_refl = {"ceiling": 0.7, "wall": 0.5, "floor": 0.2, **(defaults.get("reflectance") or {})}
    rooms_out, lums_out = [], []
    for r in p["rooms"]:
        poly = [(float(x), float(y)) for x, y in r["polygon"]]
        if len(poly) > 1 and poly[0] == poly[-1]:
            poly = poly[:-1]
        r = {**r, "_poly": poly}
        H = float(r.get("height", defaults["height"]))
        wp = float(r.get("workplane_m", 0.0))
        mf = float(r.get("mf", defaults.get("mf", 0.8)))
        refl = {**d_refl, **(r.get("reflectance") or {})}
        target = r.get("target_lx")
        A, P = dc.area(poly), dc.perimeter(poly)
        lums = r.get("luminaires") or []
        gen = [l for l in lums if types[l["type"]].get("general")]
        other = [l for l in lums if not types[l["type"]].get("general")]
        z_l = sum(float(l["z"]) for l in gen) / len(gen) if gen else H
        hm = max(z_l - wp, 0.1)
        k = A / (hm * P / 2)
        uf = uf_from_k(k)
        flux_gen = sum(types[l["type"]]["flux_lm"] for l in gen)
        flux_eq_other = sum(types[l["type"]]["flux_lm"] * factor_for(types[l["type"]]) for l in other)
        em_gen = flux_gen * uf * mf / A
        em_all = (flux_gen + flux_eq_other) * uf * mf / A
        lm_need = target * A / (len(gen) * uf * mf) if gen and target else None
        watts = sum(types[l["type"]]["power_w"] for l in lums)
        row = dict(id=r["id"], name=r.get("name", ""), name_vn=r.get("name_vn") or r.get("name", ""),
                   use=r.get("use", ""), area=A, perimeter=P, height=H, wp=wp, hm=hm, k=k, uf=uf, mf=mf,
                   target=target, n_gen=len(gen), n_other=len(other), flux_gen=flux_gen,
                   em_gen=em_gen, st_gen=dc.status(em_gen, target), em_all=em_all,
                   st_all=dc.status(em_all, target), lm_need=lm_need, watts=watts,
                   w_m2=watts / A, u0_min=dc.u0_min(r.get("use")), grid=None, grid_note="")
        gen_codes = [(l, l["type"]) for l in gen]
        missing = sorted({c for _, c in gen_codes if c not in phot})
        if not gen:
            row["grid_note"] = "Không có đèn chung"
        elif missing:
            row["grid_note"] = "Chưa có file quang học: " + ", ".join(missing)
        else:
            g = point_grid(r, gen_codes, phot, mf, H, refl)
            if g:
                g["status"] = dc.status(g["em"], target)
                g["u0_ok"] = g["u0"] >= row["u0_min"]
                mean_flux = sum(phot[c].flux for _, c in gen_codes) / len(gen_codes)
                g["lm_need"] = mean_flux * target / g["em"] if g["em"] and target else None
                row["grid"] = g
                row["grid_note"] = f"Lưới {g['n_pts']} điểm, bỏ dải {g['band']:g} m sát tường".replace(".", ",")
            else:
                row["grid_note"] = "Phòng quá nhỏ cho lưới 0,25 m"
        rooms_out.append(row)
        for l in lums:
            t = types[l["type"]]
            ph = phot.get(l["type"])
            lums_out.append(dict(code=l["code"], room=r["id"], room_vn=row["name_vn"], type=l["type"],
                                 brand=t.get("brand", ""), name=t.get("name", ""), article=t.get("article", ""),
                                 flux=t["flux_lm"], power=t["power_w"], cct=t.get("cct_k"), ip=t.get("ip", ""),
                                 mounting=t.get("mounting", ""), general=bool(t.get("general")),
                                 factor=factor_for(t), x=float(l["x"]), y=float(l["y"]), z=float(l["z"]),
                                 phot=Path(ph.source).name if ph else "",
                                 phot_flux=round(ph.flux) if ph else None))
    return rooms_out, lums_out


def load_photometry(p: dict, ldt_args: list[str], use_files: bool):
    phot = {}
    types = p["luminaire_types"]
    for item in ldt_args or []:
        if "=" not in item:
            raise SystemExit(f"--ldt cần dạng TYPE=đường_dẫn (đang là {item!r})")
        code, path = item.split("=", 1)
        if code not in types:
            raise SystemExit(f"--ldt: loại {code} không có trong luminaire_types")
        phot[code] = dc.read_photometry(path)
    if use_files:
        for code, t in types.items():
            f = t.get("photometry_file")
            if code not in phot and f and Path(f).is_file():
                phot[code] = dc.read_photometry(f)
    for code, ph in phot.items():
        dev = (ph.flux / types[code]["flux_lm"] - 1) * 100
        print(f"Quang học {code}: {Path(ph.source).name}, {ph.flux:.0f} lm "
              f"(project.json {types[code]['flux_lm']} lm, lệch {dev:+.0f}%)")
    return phot


def r0(v, nd=0):
    return None if v is None else round(v, nd) if nd else int(round(v))


def write_xlsx(path, p, rooms, lums):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
    except ImportError:
        raise SystemExit("Thiếu openpyxl. Cài bằng: python -m pip install openpyxl")
    wb = Workbook()
    ws = wb.active
    ws.title = "Phong"
    ws.append(["Mã phòng", "Phòng", "Loại phòng", "Diện tích (m²)", "Chu vi (m)", "Cao trần (m)",
               "Mặt tính (m)", "hm (m)", "Chỉ số phòng K", "UF", "MF", "Mục tiêu (lx)",
               "Số đèn chung", "Tổng lm đèn chung", "Em đèn chung (lx)", "% mục tiêu",
               "Kết luận (đèn chung)", "Em bật hết (lx)", "Kết luận (bật hết)",
               "lm mỗi đèn chung cần để đạt", "Công suất đèn (W)", "W/m²",
               "Em lưới điểm (lx)", "Emin (lx)", "U0", "U0 tối thiểu", "Kết luận lưới", "Ghi chú lưới"])
    for r in rooms:
        g = r["grid"] or {}
        pct = r["em_gen"] / r["target"] if r["target"] else None
        ws.append([r["id"], r["name_vn"], r["use"], round(r["area"], 2), round(r["perimeter"], 2), r["height"],
                   r["wp"], round(r["hm"], 2), round(r["k"], 2), round(r["uf"], 3), r["mf"], r["target"],
                   r["n_gen"], r["flux_gen"], r0(r["em_gen"]), round(pct, 3) if pct is not None else None,
                   r["st_gen"], r0(r["em_all"]), r["st_all"], r0(r["lm_need"]), round(r["watts"], 1),
                   round(r["w_m2"], 1), r0(g.get("em")), r0(g.get("emin")),
                   round(g["u0"], 2) if g else None, r["u0_min"],
                   (g["status"] + ("" if g["u0_ok"] else ", U0 thấp")) if g else "", r["grid_note"]])
    for c in ws["P"][1:]:
        c.number_format = "0%"

    ws2 = wb.create_sheet("Den")
    ws2.append(["Mã đèn", "Phòng", "Tên phòng", "Loại", "Hãng", "Tên đèn", "Mã hàng", "Quang thông (lm)",
                "Công suất (W)", "CCT (K)", "IP", "Lắp đặt", "Tính vào chiếu sáng chung", "Tỉ lệ góp",
                "X (m)", "Y (m)", "Z (m)", "File quang học", "lm theo file quang học"])
    for l in lums:
        ws2.append([l["code"], l["room"], l["room_vn"], l["type"], l["brand"], l["name"], l["article"], l["flux"],
                    l["power"], l["cct"], l["ip"], l["mounting"], "Có" if l["general"] else "Không",
                    l["factor"], l["x"], l["y"], l["z"], l["phot"], l["phot_flux"]])
    for item in p.get("linear") or []:
        ws2.append([item.get("code"), item.get("room"), "", "LED dây / hắt", "", item.get("type_note", ""), "",
                    None, None, None, "", "linear", "Không (vẽ tay trong DIALux, không tính ở đây)", None,
                    None, None, item.get("z")])

    ws3 = wb.create_sheet("Gia dinh")
    refl = p["defaults"].get("reflectance") or {}
    rows = [["Hạng mục", "Giá trị"],
            ["Bản chất số liệu", "Ước tính nhanh, KHÔNG phải kết quả DIALux. Dùng để chọn gói quang thông "
             "trước khi chạy DIALux và để đối chiếu sau."],
            ["Mức lux nhà ở", "Mức lux phòng ở là thực hành thiết kế, không phải số bắt buộc của tiêu chuẩn "
             "(EN 12464-1 / TCVN 7114-1 chỉ áp dụng cho nơi làm việc)."],
            ["Hệ số duy trì MF", f"Mặc định {p['defaults'].get('mf', 0.8)}; phòng có trường mf thì dùng mf riêng"],
            ["Phản xạ trần / tường / sàn",
             f"{refl.get('ceiling', 0.7)} / {refl.get('wall', 0.5)} / {refl.get('floor', 0.2)} (mặc định)"],
            ["Chỉ số phòng K", "K = A / (hm × chu vi / 2); hm = cao đèn chung trung bình − cao mặt tính"],
            ["Bảng UF", "Downlight âm trần chiếu trực tiếp, phản xạ 0,7/0,5/0,2; nội suy tuyến tính, "
             "ngoài khoảng thì lấy giá trị biên"]]
    rows += [[f"UF tại K = {k:g}", v] for k, v in zip(UF_K, UF_V)]
    rows += [["Em đèn chung", "Tổng lm đèn chung × UF × MF / A"],
             ["Em bật hết", "Thêm đèn không tính chung: lm × tỉ lệ góp × UF × MF / A"],
             ["Tỉ lệ góp đèn thả (pendant)", FACTORS["pendant"]],
             ["Tỉ lệ góp đèn tường (wall)", FACTORS["wall"]],
             ["Tỉ lệ góp spot và loại khác", FACTORS["other"]],
             ["Kết luận", "Đạt: Em ≥ 90% mục tiêu; Thiếu: dưới 90%; Dư: trên 150%"],
             ["Lưới điểm (khi có file quang học)",
              "Bước 0,25 m trong đa giác phòng, bỏ dải 0,5 m sát tường (0,2 m nếu phòng hẹp dưới 2 m); "
              "E trực tiếp = I·cos³γ/h² × MF, cộng phần phản xạ ước theo Sumpner; chỉ đèn chung"],
             ["Chưa tính", "LED dây/hắt, che khuất do nội thất, đèn nghiêng (chỉ xoay quanh trục đứng)"]]
    for row in rows:
        ws3.append(row)

    for w in wb.worksheets:
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=HEADER_FILL)
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for col in w.columns:
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col) + 2
            w.column_dimensions[col[0].column_letter].width = max(9, min(60, width))
        w.freeze_panes = "A2"
    ws3.column_dimensions["B"].width = 100
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


def to_markdown(p, rooms) -> str:
    def n(v):
        return "-" if v is None else f"{v:,.0f}".replace(",", ".")
    lines = [f"# Ước tính độ rọi: {p['project'].get('name_vn') or p['project'].get('name')}", "",
             "Ước tính nhanh, không phải kết quả DIALux. Mức lux nhà ở là thực hành thiết kế.", "",
             "| Phòng | m² | Mục tiêu (lx) | Em đèn chung (lx) | Kết luận | Em bật hết (lx) | "
             "lm/đèn chung cần | Lưới: Em / U0 |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rooms:
        g = r["grid"]
        gtxt = f"{n(g['em'])} / {g['u0']:.2f}".replace(".", ",") if g else "-"
        lines.append(f"| {r['id']} {r['name_vn']} | {str(round(r['area'], 1)).replace('.', ',')} | "
                     f"{n(r['target'])} | {n(r['em_gen'])} | {r['st_gen']} | {n(r['em_all'])} ({r['st_all']}) | "
                     f"{n(r['lm_need'])} | {gtxt} |")
    lines += ["", "Kết luận: Đạt ≥ 90% mục tiêu, Thiếu < 90%, Dư > 150%. "
              "\"Bật hết\" cộng đèn nhấn theo tỉ lệ góp (đèn thả 0,6; đèn tường 0,5; spot 0,3)."]
    return "\n".join(lines) + "\n"


def main() -> int:
    dc.setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project_json")
    ap.add_argument("out_xlsx")
    ap.add_argument("--ldt", action="append", default=[], metavar="TYPE=PATH",
                    help="photometry file (.ldt or .ies) for a luminaire type; repeatable")
    ap.add_argument("--md", help="also write a short Vietnamese markdown table")
    ap.add_argument("--no-photometry-files", action="store_true",
                    help="ignore photometry_file paths stored in project.json")
    ap.add_argument("--force", action="store_true", help="run even if validation finds errors")
    a = ap.parse_args()

    p = dc.load_project_or_exit(a.project_json)
    res = validate(p)
    for e in res["errors"]:
        print("LỖI: " + e)
    if res["errors"] and not a.force:
        print(f"Dừng: {len(res['errors'])} lỗi trong project.json (chạy check_spec.py, hoặc dùng --force).")
        return 1
    try:
        phot = load_photometry(p, a.ldt, not a.no_photometry_files)
    except (OSError, ValueError, StopIteration, IndexError) as e:
        print(f"LỖI đọc file quang học: {e}")
        return 1
    rooms, lums = estimate(p, phot)
    write_xlsx(a.out_xlsx, p, rooms, lums)
    print(f"Đã ghi {a.out_xlsx}")
    if a.md:
        Path(a.md).parent.mkdir(parents=True, exist_ok=True)
        Path(a.md).write_text(to_markdown(p, rooms), encoding="utf-8")
        print(f"Đã ghi {a.md}")
    for r in rooms:
        g = r["grid"]
        gtxt = f" | lưới Em {g['em']:.0f} Emin {g['emin']:.0f} U0 {g['u0']:.2f}" if g else ""
        lm = f"{r['lm_need']:.0f}" if r["lm_need"] else "-"
        print(f"{r['id']} {r['name_vn']}: {r['area']:.1f} m2, K {r['k']:.2f}, UF {r['uf']:.2f} | mục tiêu "
              f"{r['target'] if r['target'] else '-'} | đèn chung {r['em_gen']:.0f} lx {r['st_gen']} | bật hết {r['em_all']:.0f} lx "
              f"{r['st_all']} | cần {lm} lm/đèn{gtxt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
