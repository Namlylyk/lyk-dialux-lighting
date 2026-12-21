"""Compare DIALux results (typed or extracted from the DIALux PDF) with the targets.

Usage:
    python qc_compare.py PROJECT_JSON --template OUT_CSV
        write an empty results CSV with one row per room (fill it from the DIALux PDF)
    python qc_compare.py PROJECT_JSON DIALUX_RESULTS_CSV OUT_MD [--force] [--strict]
        write a Vietnamese markdown QC report

Results CSV columns: room_id, em_lx, emin_lx, u0, optional calc_height_m, optional power_w
(extra columns such as room_name are ignored; comma or semicolon separated; decimal comma ok).

Checks per room:
  * Em vs target_lx: Đạt (>= 90 %), Thiếu (< 90 %), Dư (> 150 %)
  * U0 >= 0.4 (living, kitchen, bedroom, bathroom, corridor ...), >= 0.25 (loggia,
    outdoor_service), >= 0.6 (office, meeting_room); U0 is computed from Emin/Em when missing
  * DIALux Em vs lux_estimate "bật hết" (all luminaires on): flagged when they differ > 30 %
  * calc_height_m vs workplane_m (flag > 0.05 m); power_w vs sum of luminaire watts (flag > 10 %)
  * rooms missing from the results (e.g. kitchen without a calculation surface)
Exit code: 0 ok, 1 input/validation error, 3 with --strict when any room fails.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dlx_common as dc  # noqa: E402
from check_spec import validate  # noqa: E402
from lux_estimate import estimate  # noqa: E402

COLUMNS = ["room_id", "room_name", "em_lx", "emin_lx", "u0", "calc_height_m", "power_w"]
EST_DIFF = 0.30


def num(v):
    if v is None:
        return None
    v = str(v).strip().replace(" ", "")
    if not v:
        return None
    if "," in v and "." not in v:
        v = v.replace(",", ".")
    return float(v)


def read_results(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        text = f.read()
    first = text.splitlines()[0] if text else ""
    delim = ";" if first.count(";") > first.count(",") else ","
    rows = list(csv.DictReader(text.splitlines(), delimiter=delim))
    out = {}
    for i, r in enumerate(rows, 2):
        r = {(k or "").strip().lower(): v for k, v in r.items()}
        if "room_id" not in r:
            raise ValueError("thiếu cột room_id")
        rid = (r.get("room_id") or "").strip()
        if not rid:
            continue
        try:
            vals = {k: num(r.get(k)) for k in ("em_lx", "emin_lx", "u0", "calc_height_m", "power_w")}
        except ValueError as e:
            raise ValueError(f"dòng {i} ({rid}): số không hợp lệ ({e})")
        if vals["em_lx"] is None:
            continue  # row left empty (template)
        out[rid] = vals
    return out


def write_template(p, path) -> int:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for r in p["rooms"]:
            w.writerow([r["id"], r.get("name", ""), "", "", "", "", ""])
    print(f"Đã ghi mẫu {out} ({len(p['rooms'])} phòng). Điền em_lx, emin_lx, u0 từ PDF DIALux.")
    return 0


def fmt_n(v, nd=0):
    if v is None:
        return "-"
    s = f"{v:,.{nd}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return s


def compare(p, results):
    est_rooms, _ = estimate(p)
    est = {r["id"]: r for r in est_rooms}
    rows, issues, missing = [], [], []
    for room in p["rooms"]:
        rid = room["id"]
        e = est[rid]
        name = e["name_vn"]
        res = results.get(rid)
        if res is None:
            missing.append(f"{rid} {name}")
            continue
        target = room.get("target_lx")
        em, emin, u0 = res["em_lx"], res["emin_lx"], res["u0"]
        if u0 is None and emin is not None and em:
            u0 = emin / em
        st = dc.status(em, target)
        need_u0 = dc.u0_min(room.get("use"))
        u0_ok = None if u0 is None else u0 >= need_u0 - 1e-9
        ratio_est = em / e["em_all"] - 1 if e["em_all"] else None
        notes = []
        if st == "Thiếu":
            notes.append(f"Em {fmt_n(em)} lx < 90% mục tiêu {target} lx")
        elif st == "Dư":
            notes.append(f"Em {fmt_n(em)} lx > 150% mục tiêu: nên dim hoặc chọn gói lm nhỏ hơn")
        if u0_ok is False:
            notes.append(f"U0 {fmt_n(u0, 2)} < {fmt_n(need_u0, 2)}: đèn dồn một phía hoặc thiếu đèn")
        if u0 is None:
            notes.append("Chưa có U0/Emin")
        if ratio_est is not None and abs(ratio_est) > EST_DIFF:
            notes.append(f"Lệch {ratio_est:+.0%} so với ước tính ({fmt_n(e['em_all'])} lx): kiểm tra đèn đã "
                         "thay đúng file quang học, mặt tính, MF")
        ch = res["calc_height_m"]
        if ch is not None and abs(ch - float(room.get("workplane_m", 0))) > 0.05:
            notes.append(f"Mặt tính DIALux {fmt_n(ch, 2)} m khác project.json {fmt_n(room.get('workplane_m', 0), 2)} m")
        pw = res["power_w"]
        if pw is not None and e["watts"] and abs(pw / e["watts"] - 1) > 0.10:
            notes.append(f"Công suất DIALux {fmt_n(pw, 1)} W khác danh sách đèn {fmt_n(e['watts'], 1)} W "
                         "(thiếu/thừa đèn hoặc sai file?)")
        ok = st == "Đạt" and u0_ok is not False
        rows.append(dict(id=rid, name=name, target=target, em=em, emin=emin, u0=u0, need_u0=need_u0,
                         st=st, u0_ok=u0_ok, est=e["em_all"], ratio=ratio_est, ok=ok, notes=notes))
        for n in notes:
            issues.append(f"{rid} {name}: {n}")
    extra = sorted(set(results) - {r["id"] for r in p["rooms"]})
    return rows, issues, missing, extra


def to_markdown(p, rows, issues, missing, extra, csv_name) -> str:
    proj = p["project"]
    L = [f"# QC kết quả DIALux: {proj.get('name_vn') or proj.get('name')}", "",
         f"Nguồn số liệu: `{csv_name}` (nhập từ PDF DIALux). Ngưỡng: Đạt ≥ 90% mục tiêu, Thiếu < 90%, "
         "Dư > 150%. U0 tối thiểu 0,4 trong nhà; 0,25 lô-gia, sân phơi; 0,6 văn phòng.", "",
         "| Phòng | Mục tiêu (lx) | Em (lx) | Emin (lx) | U0 | U0 tối thiểu | Kết luận Em | U0 | "
         "Ước tính bật hết (lx) | Lệch ước tính |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        u0txt = "-" if r["u0_ok"] is None else ("Đạt" if r["u0_ok"] else "**Thấp**")
        st = r["st"] if r["st"] == "Đạt" else f"**{r['st']}**"
        ratio = "-" if r["ratio"] is None else f"{r['ratio']:+.0%}"
        if r["ratio"] is not None and abs(r["ratio"]) > EST_DIFF:
            ratio = f"**{ratio}**"
        L.append(f"| {r['id']} {r['name']} | {fmt_n(r['target'])} | {fmt_n(r['em'])} | {fmt_n(r['emin'])} | "
                 f"{fmt_n(r['u0'], 2)} | {fmt_n(r['need_u0'], 2)} | {st} | {u0txt} | {fmt_n(r['est'])} | {ratio} |")
    n_ok = sum(r["ok"] for r in rows)
    n_lux = sum(r["st"] in ("Đạt", "Dư") for r in rows)
    L += ["", f"**Tổng:** {n_lux}/{len(rows)} phòng đủ lux (Đạt hoặc Dư); {n_ok}/{len(rows)} phòng đạt cả lux (không dư) và U0; "
          f"{len(missing)} phòng chưa có kết quả.", ""]
    L += ["## Phòng chưa có kết quả DIALux", ""]
    L += [f"- {m}: chưa có mặt tính hoặc chưa nhập số (ví dụ bếp cần thêm mặt tính bằng tay)" for m in missing] \
        or ["- Không có"]
    if extra:
        L += ["", "## Mã phòng trong CSV nhưng không có trong project.json", ""]
        L += [f"- {x}" for x in extra]
    L += ["", "## Việc cần xem", ""]
    L += [f"- {i}" for i in issues] or ["- Không có"]
    L += ["", "Ghi chú: \"Ước tính bật hết\" lấy từ lux_estimate.py (phương pháp quang thông, mọi đèn bật, đèn "
          "nhấn tính theo tỉ lệ góp). Lệch trên 30% không chắc là lỗi, nhưng nên kiểm tra. Mức lux nhà ở là "
          "thực hành thiết kế, không phải số bắt buộc của tiêu chuẩn."]
    return "\n".join(L) + "\n"


def main() -> int:
    dc.setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project_json")
    ap.add_argument("results_csv", nargs="?")
    ap.add_argument("out_md", nargs="?")
    ap.add_argument("--template", metavar="OUT_CSV", help="write an empty results CSV and stop")
    ap.add_argument("--force", action="store_true", help="run even if project.json has validation errors")
    ap.add_argument("--strict", action="store_true", help="exit 3 when any room fails or is missing")
    a = ap.parse_args()

    p = dc.load_project_or_exit(a.project_json)
    if a.template:
        return write_template(p, a.template)
    if not (a.results_csv and a.out_md):
        ap.error("cần DIALUX_RESULTS_CSV và OUT_MD (hoặc --template OUT_CSV)")
    res = validate(p)
    if res["errors"] and not a.force:
        for e in res["errors"]:
            print("LỖI: " + e)
        print("Dừng: project.json có lỗi (chạy check_spec.py, hoặc dùng --force).")
        return 1
    try:
        results = read_results(a.results_csv)
    except (OSError, ValueError) as e:
        print(f"LỖI đọc {a.results_csv}: {e}")
        return 1
    rows, issues, missing, extra = compare(p, results)
    out = Path(a.out_md)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(to_markdown(p, rows, issues, missing, extra, Path(a.results_csv).name), encoding="utf-8")
    n_ok = sum(r["ok"] for r in rows)
    n_lux = sum(r["st"] in ("Đạt", "Dư") for r in rows)
    print(f"Đã ghi {out}: {n_lux}/{len(rows)} phòng đủ lux; {n_ok}/{len(rows)} phòng đạt cả lux và U0; thiếu kết quả: "
          f"{', '.join(missing) if missing else 'không'}; {len(issues)} việc cần xem")
    for r in rows:
        print(f"  {r['id']}: Em {fmt_n(r['em'])} / {r['target']} lx {r['st']}, U0 {fmt_n(r['u0'], 2)}"
              f"{'' if r['u0_ok'] is not False else ' THẤP'}")
    if a.strict and (missing or n_ok < len(rows)):
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
