"""Shared helpers for the DIALux skill scripts (standard library only).

Not meant to be run directly. Every script in this folder imports it with:

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import dlx_common as dc

so it also works under ``python -I`` (isolated mode does not add the script folder
to sys.path).

Contents: project.json loading, ASCII folding for STF, number formatting,
polygon geometry (area, perimeter, point-in-polygon, clipping, intersection area),
lux status thresholds and photometry readers (EULUMDAT .ldt and IES LM-63 .ies).
"""
from __future__ import annotations

import json
import math
import sys
import unicodedata
from pathlib import Path

SCHEMA = "lyk-dialux-project/1"
EPS = 1e-6

# Minimum uniformity U0 by room use (references/lux_targets.md). Default 0.4.
U0_MIN = {
    "loggia": 0.25, "outdoor_service": 0.25,
    "office": 0.6, "meeting_room": 0.6,
}
U0_DEFAULT = 0.4


def setup_console() -> None:
    """Make print() safe for Vietnamese text on a Windows console or a pipe."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def load_project(path: str | Path) -> dict:
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def load_project_or_exit(path: str | Path) -> dict:
    """load_project, but print a short Vietnamese message and exit 2 on a bad file."""
    try:
        return load_project(path)
    except (OSError, ValueError) as e:
        print(f"Không đọc được {path}: {e}", file=sys.stderr)
        raise SystemExit(2)


def u0_min(use: str | None) -> float:
    return U0_MIN.get(use or "", U0_DEFAULT)


def status(em: float | None, target: float | None) -> str:
    """Đạt (>= 90 % of target), Thiếu (< 90 %), Dư (> 150 %)."""
    if em is None or not target:
        return "-"
    r = em / target
    if r > 1.5:
        return "Dư"
    if r >= 0.9:
        return "Đạt"
    return "Thiếu"


# ---------------------------------------------------------------- text / numbers

def fold_ascii(text: str, max_len: int | None = None) -> str:
    """Vietnamese -> plain printable ASCII, safe for an STF value."""
    text = str(text or "").replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("=", "-").replace("[", "(").replace("]", ")")
    text = "".join(ch if 32 <= ord(ch) < 127 else " " for ch in text)
    text = " ".join(text.split())
    if max_len:
        text = text[:max_len].rstrip()
    return text


def is_stf_safe(text: str) -> bool:
    return all(32 <= ord(ch) < 127 for ch in text) and not any(c in text for c in "=[]")


def fmt(v: float, nd: int = 4) -> str:
    """Number without trailing zeros: 2.650 -> '2.65', 3.0 -> '3'."""
    s = f"{float(v):.{nd}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


# ---------------------------------------------------------------- polygons

def signed_area(poly) -> float:
    s = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return s / 2.0


def area(poly) -> float:
    return abs(signed_area(poly))


def perimeter(poly) -> float:
    n = len(poly)
    return sum(math.dist(poly[i], poly[(i + 1) % n]) for i in range(n))


def ccw(poly):
    """Return the polygon counter-clockwise (copy)."""
    poly = [tuple(map(float, p)) for p in poly]
    return poly if signed_area(poly) >= 0 else poly[::-1]


def bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def dist_point_segment(px, py, a, b) -> float:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def dist_to_boundary(px, py, poly) -> float:
    n = len(poly)
    return min(dist_point_segment(px, py, poly[i], poly[(i + 1) % n]) for i in range(n))


def point_in_polygon(px, py, poly, eps: float = EPS) -> bool:
    """True if inside or on the boundary (within eps)."""
    if dist_to_boundary(px, py, poly) <= eps:
        return True
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > py) != (y1 > py):
            xc = x0 + (py - y0) * (x1 - x0) / (y1 - y0)
            if px < xc:
                inside = not inside
    return inside


def _cross(o, a, b) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def drop_collinear(poly, eps: float = 1e-9):
    pts = list(poly)
    changed = True
    while changed and len(pts) > 3:
        changed = False
        for i in range(len(pts)):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
            if abs(_cross(a, b, c)) <= eps or math.dist(a, b) <= eps:
                pts.pop(i)
                changed = True
                break
    return pts


def is_convex(poly) -> bool:
    poly = ccw(drop_collinear(ccw(poly)))
    n = len(poly)
    return all(_cross(poly[i], poly[(i + 1) % n], poly[(i + 2) % n]) >= -1e-12 for i in range(n))


def triangulate(poly):
    """Ear clipping for a simple polygon. Returns a list of CCW triangles."""
    pts = drop_collinear(ccw(poly))
    tris = []
    guard = 0
    while len(pts) > 3 and guard < 10000:
        guard += 1
        n = len(pts)
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            if _cross(a, b, c) <= 1e-12:
                continue  # reflex corner
            if any(p not in (a, b, c) and _in_triangle(p, a, b, c) for p in pts):
                continue
            tris.append([a, b, c])
            pts.pop(i)
            break
        else:
            break  # not simple; give up with what we have
    if len(pts) == 3:
        tris.append(pts)
    return tris


def _in_triangle(p, a, b, c) -> bool:
    return _cross(a, b, p) >= -1e-12 and _cross(b, c, p) >= -1e-12 and _cross(c, a, p) >= -1e-12


def clip_convex(subject, clip):
    """Sutherland-Hodgman: subject (any simple polygon) clipped by a convex CCW polygon.
    The area of the result is exact even for a concave subject."""
    out = list(subject)
    n = len(clip)
    for i in range(n):
        if not out:
            break
        a, b = clip[i], clip[(i + 1) % n]
        inp, out = out, []
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            p_in, q_in = _cross(a, b, p) >= 0, _cross(a, b, q) >= 0
            if q_in:
                if not p_in:
                    out.append(_intersect(p, q, a, b))
                out.append(q)
            elif p_in:
                out.append(_intersect(p, q, a, b))
    return out


def _intersect(p, q, a, b):
    x1, y1 = p
    x2, y2 = q
    x3, y3 = a
    x4, y4 = b
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-15:
        return q
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def intersection_area(p, q) -> float:
    """Area shared by two simple polygons (rectangles, L-shapes, any simple polygon)."""
    p, q = ccw(p), ccw(q)
    pieces = [q] if is_convex(q) else triangulate(q)
    total = 0.0
    for piece in pieces:
        res = clip_convex(p, ccw(piece))
        if len(res) >= 3:
            total += area(res)
    return total


def segments_cross(a, b, c, d) -> bool:
    """Proper crossing of segments ab and cd (touching does not count)."""
    d1, d2 = _cross(c, d, a), _cross(c, d, b)
    d3, d4 = _cross(a, b, c), _cross(a, b, d)
    return d1 * d2 < -1e-12 and d3 * d4 < -1e-12


def self_intersects(poly) -> bool:
    n = len(poly)
    for i in range(n):
        for j in range(i + 1, n):
            if abs(i - j) <= 1 or (i == 0 and j == n - 1):
                continue
            if segments_cross(poly[i], poly[(i + 1) % n], poly[j], poly[(j + 1) % n]):
                return True
    return False


# ---------------------------------------------------------------- photometry

class Photometry:
    """Luminous intensity table in candela (already scaled to the luminaire).

    c_angles: the full set of C planes the table covers after symmetry handling,
    planes[i][j] = cd at c_angles[i], g_angles[j]. sym: 'full', 'rot', 'c0', 'c90', 'quad'.
    """

    def __init__(self, name, flux, watt, c_angles, g_angles, planes, sym, source):
        self.name, self.flux, self.watt = name, flux, watt
        self.c_angles, self.g_angles, self.planes = list(c_angles), list(g_angles), planes
        self.sym, self.source = sym, source

    def _reduce_c(self, c: float) -> float:
        c %= 360.0
        if self.sym == "rot":
            return 0.0
        if self.sym == "c0":  # symmetric about C0-C180
            return 360.0 - c if c > 180.0 else c
        if self.sym == "c90":  # symmetric about C90-C270, stored C90..C270
            if c < 90.0:
                return 180.0 - c
            if c > 270.0:
                return 540.0 - c
            return c
        if self.sym == "quad":
            if c > 180.0:
                c = 360.0 - c
            return 180.0 - c if c > 90.0 else c
        return c

    def intensity(self, c: float, g: float) -> float:
        """cd at C angle c, gamma g (degrees). Nearest C plane, linear in gamma."""
        c = self._reduce_c(c)
        ci = min(range(len(self.c_angles)),
                 key=lambda k: abs(((self.c_angles[k] - c + 180.0) % 360.0) - 180.0))
        G, row = self.g_angles, self.planes[ci]
        if g <= G[0]:
            return row[0] if g >= G[0] - 1e-9 else 0.0
        for j in range(len(G) - 1):
            if G[j] <= g <= G[j + 1]:
                t = (g - G[j]) / (G[j + 1] - G[j]) if G[j + 1] > G[j] else 0.0
                return row[j] * (1 - t) + row[j + 1] * t
        return 0.0

    def integrated_flux(self) -> float:
        """Flux from the table (lm), by numerical integration over the sphere."""
        n_c, n_g = 72, 180
        total = 0.0
        dg = math.pi / n_g
        for i in range(n_c):
            c = (i + 0.5) * 360.0 / n_c
            for j in range(n_g):
                g = (j + 0.5) * dg
                total += self.intensity(c, math.degrees(g)) * math.sin(g) * dg * (2 * math.pi / n_c)
        return total


def _floats(lines):
    return [float(x.replace(",", ".")) for x in lines]


def read_eulumdat(path) -> Photometry:
    raw = Path(path).read_bytes().decode("latin-1")
    L = [ln.strip() for ln in raw.splitlines()]
    company = L[0]
    isym, mc, ng = int(float(L[2])), int(float(L[3])), int(float(L[5]))
    name = L[8]
    lorl = float(L[22].replace(",", "."))
    conv = float(L[23].replace(",", ".") or 1) or 1.0
    n = int(float(L[25]))
    i = 26
    num_lamps = _floats(L[i:i + n]); i += n
    i += n  # lamp types
    lamp_flux = _floats(L[i:i + n]); i += n
    i += 2 * n  # colour temperature, CRI
    watts = _floats(L[i:i + n]); i += n
    i += 10  # direct ratios
    c_all = _floats(L[i:i + mc]); i += mc
    g = _floats(L[i:i + ng]); i += ng
    # abs(num_lamps): a negative count marks absolute photometry
    klm = sum(abs(k) * f for k, f in zip(num_lamps, lamp_flux)) / 1000.0
    flux = klm * 1000.0 * lorl / 100.0
    if isym == 1:
        c_idx, sym = [0], "rot"
    elif isym == 2:
        c_idx, sym = list(range(0, mc // 2 + 1)), "c0"
    elif isym == 3:
        c_idx, sym = list(range(mc // 4, mc // 4 + mc // 2 + 1)), "c90"
    elif isym == 4:
        c_idx, sym = list(range(0, mc // 4 + 1)), "quad"
    else:
        c_idx, sym = list(range(mc)), "full"
    vals = _floats([x for x in L[i:] if x][: len(c_idx) * ng])
    if len(vals) < len(c_idx) * ng:
        raise ValueError(f"{path}: intensity table too short")
    planes = [[v * klm * conv for v in vals[k * ng:(k + 1) * ng]] for k in range(len(c_idx))]
    c_angles = [c_all[k % mc] for k in c_idx]
    return Photometry(f"{company} {name}".strip(), flux, sum(watts), c_angles, g, planes, sym, str(path))


def read_ies(path) -> Photometry:
    raw = Path(path).read_bytes().decode("latin-1")
    lines = raw.splitlines()
    k = next(i for i, ln in enumerate(lines) if ln.strip().upper().startswith("TILT"))
    name = ""
    for ln in lines[:k]:
        if ln.upper().startswith(("[LUMINAIRE]", "[LUMCAT]")):
            name = (name + " " + ln.split("]", 1)[1].strip()).strip()
    tilt = lines[k].split("=", 1)[1].strip().upper()
    nums = " ".join(lines[k + 1:]).replace(",", " ").split()
    p = 0
    if tilt == "INCLUDE":
        p += 1
        n_t = int(float(nums[p])); p += 1 + 2 * n_t
    vals = [float(x) for x in nums[p:]]
    n_lamps, lm_lamp, mult, n_v, n_h, ptype, _units, _w, _l, _h, bf, _fut, watts = vals[:13]
    n_v, n_h = int(n_v), int(n_h)
    q = 13
    v_ang = vals[q:q + n_v]; q += n_v
    h_ang = vals[q:q + n_h]; q += n_h
    cand = vals[q:q + n_v * n_h]
    if int(ptype) != 1:
        raise ValueError(f"{path}: only type C photometry is supported")
    scale = mult * (bf or 1.0)
    planes = [[cand[i * n_v + j] * scale for j in range(n_v)] for i in range(n_h)]
    last, first = h_ang[-1], h_ang[0]
    if n_h == 1:
        sym = "rot"
    elif first >= 90 and last <= 270:
        sym = "c90"
    elif last <= 90:
        sym = "quad"
    elif last <= 180:
        sym = "c0"
    else:
        sym = "full"
    ph = Photometry(name or Path(path).stem, 0.0, watts, h_ang, v_ang, planes, sym, str(path))
    ph.flux = ph.integrated_flux()
    return ph


def read_photometry(path) -> Photometry:
    suffix = Path(path).suffix.lower()
    if suffix == ".ies":
        return read_ies(path)
    if suffix == ".ldt":
        return read_eulumdat(path)
    head = Path(path).read_bytes()[:200].decode("latin-1").upper()
    return read_ies(path) if "IESNA" in head or "TILT" in head else read_eulumdat(path)
