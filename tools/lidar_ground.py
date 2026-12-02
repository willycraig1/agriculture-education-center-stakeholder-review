"""Existing ground from the county lidar contours (DWG/SitePlan_0294004000.dxf, from the pid-site-plan tool), in the site map's frame.

The DXF is GIS-derived, not a survey: 1' contours from the Sarasota County 2019 lidar DEM (2.5' cells, NVA 0.64' at 95%), NAD83 Florida
West US survey feet, NAVD88. Its contour polylines carry no elevation, so the elevations are recovered here:
  registration  the DXF's subject parcel (60.8 ac) is fitted to the main parcel's property lines in slides/data/site-map.js, by rotation
                and shift only (the scale stays 2.59 ft a map unit). Median residual about 3 ft, 99% of the line within 15 ft.
  index lines   written in order of elevation, labelled 15, 20, 25 in the DXF: the file order gives each index polyline its elevation
  other lines   also written in order of elevation, so one monotone fit puts each on an integer elevation (not a multiple of 5) that best
                matches the survey spots within 30' of it (robust to outliers)
  surface       a triangulated surface through all the contour vertices; sample it with ground_at()
Checked against the survey's 930 spot elevations: median difference -0.1', RMSE about 1.0', 72% within 0.75'. The misses are on the
embankments (State Road 72 and the canal levee); on the flat ground that matters for the pasture the fit is better.

    from lidar_ground import ground_at      # ground_at(map_xy) -> elevations in feet, NaN outside the contours
    python tools/lidar_ground.py            # prints the registration and the check against the survey
Needs ezdxf, numpy, scipy.
"""
import json, os, re

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DXF = os.path.join(ROOT, "..", "DWG", "SitePlan_0294004000.dxf")
FT = 2.59                                   # feet per map unit
LEVELS = [11, 12, 13, 14, 16, 17, 18, 19, 21, 22, 23, 24, 26, 27, 28, 29]    # the non-index contour levels the fit may choose from
BIAS = -0.13                                # survey spot minus lidar, from the index lines


def available():
    return os.path.exists(DXF)


def _dens(pts, step):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(int(np.hypot(*(b - a)) / step), 1)
        out += [a + (b - a) * t / n for t in range(n)]
    return np.array(out)


def _load():
    import ezdxf
    msp = ezdxf.readfile(DXF).modelspace()
    poly = lambda lay: [np.array([(v.dxf.location.x, v.dxf.location.y) for v in e.vertices]) for e in msp.query(f'POLYLINE[layer=="{lay}"]')]
    return poly("C-PROP-SUBJ")[0], poly("C-TOPO-MAJR"), poly("C-TOPO-MINR")


def _registration(ring):
    s = open(os.path.join(ROOT, "slides", "data", "site-map.js"), encoding="utf8").read()
    svg = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["svg"]
    pl = {m.group(1): np.array([[float(v) for v in q.split(",")] for q in m.group(2).split()])
          for m in re.finditer(r'<polyline id="(pl-0[1-6])" points="([^"]+)"', svg)}
    B = _dens(np.vstack([pl["pl-01"][:2], pl["pl-04"], pl["pl-02"]]), 3)         # the main parcel's own lines, in map units
    A = _dens(ring, 8)
    tree = cKDTree(A)

    def tf(par, P):
        th, tx, ty = par
        e, n = -P[:, 1] * FT, -P[:, 0] * FT                  # north is to the left on the sheets, east is up
        c, s_ = np.cos(th), np.sin(th)
        return np.c_[c * e - s_ * n + tx, s_ * e + c * n + ty]

    res = lambda par: tree.query(tf(par, B))[0]
    cB, cA = B.mean(0), A.mean(0)
    best = None
    for th0 in np.deg2rad(np.arange(-180, 180, 10)):
        t0 = tf([th0, 0, 0], cB[None, :])[0]
        r = least_squares(res, [th0, cA[0] - t0[0], cA[1] - t0[1]], loss="soft_l1", f_scale=10, x_scale=[0.01, 20, 20])
        c = float(np.median(res(r.x)))
        if best is None or c < best[0]:
            best = (c, r.x)
    r = res(best[1])
    return best[1], tf, {"median_residual_ft": round(best[0], 1), "rotation_deg": round(float(np.rad2deg(best[1][0])), 2), "within_15ft": round(float((r < 15).mean()), 2)}


def _levels(minors, sp_xy, sp_z):
    """One monotone fit of the non-index lines (written in order of elevation) to the survey spots near them."""
    tree = cKDTree(sp_xy)
    est = []
    for p in minors:
        idx = set()
        for q in p[::3]:
            idx.update(tree.query_ball_point(q, 30))
        est.append(np.median(sp_z[list(idx)]) if idx else np.nan)
    est = np.array(est)
    n, L = len(minors), len(LEVELS)
    cost = np.zeros((n, L))
    for j, l in enumerate(LEVELS):
        cost[:, j] = np.where(np.isfinite(est), np.minimum(np.abs(est - (l + BIAS)), 2.0), 0.0)
    D, Bk = np.zeros((n, L)), np.zeros((n, L), int)
    D[0] = cost[0]
    for i in range(1, n):
        m, a = np.inf, 0
        for j in range(L):
            if D[i - 1, j] < m:
                m, a = D[i - 1, j], j
            D[i, j] = m + cost[i, j]
            Bk[i, j] = a
    j = int(np.argmin(D[-1]))
    path = [j]
    for i in range(n - 1, 0, -1):
        j = Bk[i, j]
        path.append(j)
    return np.array([LEVELS[j] for j in path[::-1]])


_cache = {}


def surface():
    """The interpolated ground, built once: (interpolator in state plane, registration transform, registration report)."""
    if _cache:
        return _cache["v"]
    ring, major, minor = _load()
    par, tf, report = _registration(ring)
    spots = json.load(open(os.path.join(ROOT, "drawings", "data", "survey-spots.json")))["spots"]
    sp_xy = tf(par, np.array([s["map"] for s in spots]))
    sp_z = np.array([s["z"] for s in spots])
    maj_level = np.array([15] * 3 + [20] * 134 + [25] * (len(major) - 137))       # file order; the labels 15, 20, 25 sit on these lines
    assert len(major) == 181, "the index-line order was read from a file with 181 index lines"
    lv = _levels(minor, sp_xy, sp_z)
    X = np.vstack(major + minor)
    Z = np.r_[np.concatenate([np.full(len(p), l) for p, l in zip(major, maj_level)]), np.concatenate([np.full(len(p), l) for p, l in zip(minor, lv)])]
    f = LinearNDInterpolator(X, Z)
    d = sp_z - f(sp_xy)
    d = d[np.isfinite(d)]
    report.update({"spots_compared": int(len(d)), "median_diff_ft": round(float(np.median(d)), 2), "rmse_ft": round(float(np.sqrt((d ** 2).mean())), 2),
                   "within_0.75ft": round(float((np.abs(d) < 0.75).mean()), 2)})
    _cache["v"] = (lambda P: f(tf(par, np.asarray(P, float))), report)
    return _cache["v"]


def ground_at(map_xy):
    """Lidar ground elevation (ft, NAVD88) at points in the site map's frame."""
    return surface()[0](map_xy)


def existing_ground(map_xy):
    """Existing ground (ft) at points in the site map's frame, as the earthwork reads it: the survey's spot elevations interpolated, where a spot lies
    within 80 ft; the lidar elsewhere; the median grade of the spots only where the lidar has none."""
    from scipy.interpolate import griddata
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    xy = np.asarray(map_xy, float)
    road = unary_union([Polygon(r["outer"]).buffer(0) for r in json.load(open(os.path.join(ROOT, "drawings", "data", "fences.json")))["road_area"]])
    spots = [s for s in json.load(open(os.path.join(ROOT, "drawings", "data", "survey-spots.json")))["spots"] if not road.buffer(12 / FT).contains(Point(s["map"]))]
    P, Z = np.array([s["map"] for s in spots]), np.array([s["z"] for s in spots])
    g = griddata(P, Z, xy, method="linear")
    gap = np.isnan(g)
    g[gap] = griddata(P, Z, xy[gap], method="nearest")
    far = cKDTree(P).query(xy)[0] > 80 / FT
    g[far] = float(np.median(Z[Z < 23]))
    if available() and far.any():
        L = ground_at(xy[far])
        i = np.where(far)[0]
        g[i[np.isfinite(L)]] = L[np.isfinite(L)]
    return g


if __name__ == "__main__":
    print(json.dumps(surface()[1], indent=1))
