"""Pasture by season in each paddock, for the proposed stormwater concept (with the meandering channel).

Every acre of each paddock's ground is counted, woods included (the owner counts the woods), except the road and the raised pad's
slopes. The retention pond counts as water. It is split by when the ground is usable:
  dry season only    below the wet-season water level: under water or saturated in the wet season
  wet season         above the wet-season level but below the 100-year flood (BFE): dry in the wet season, under water in the 100-year storm
  100-year storm     at or above the BFE: stays dry through the 100-year storm, the animals' refuge
  water              the retention pond, the littoral shelf, the north triangle pond, and the low-flow channel: not pasture

Ground elevation comes from three places:
  inside the swale        the graded surface: the 1' elevation bands on the concept (stormwater-concept.js)
  filled high ground      22.00' (open pasture outside the swale, and the paths)
  everything else         the woods, left as they are: existing grade. From the survey's spot elevations (survey-spots.json), interpolated on a 5'
                          grid, where a spot lies within 80'; elsewhere (the north triangle interior) from the county lidar contours
                          (tools/lidar_ground.py, DWG/SitePlan_0294004000.dxf); the earthwork's median grade only if that file is missing

Wet-season water level (WET_SEASON_EL = 19.00', assumed, civil to confirm). The basis, from sources, not a model:
  rainfall   NWS Sarasota-Bradenton normals, 1991-2020: 49.05 in a year; June to September 29.55 in (60%), October to May 19.50 in
             (about 2.4 in a month, with November the driest at 1.81 in)
  soils      the site's soils are Delray fine sand (very poorly drained) and Holopaw fine sand (poorly drained). NRCS describes Delray with the
             water table within about 12 in of the surface for 6 to 9 months in most years, and Holopaw at about 6 to 12 in for 2 to 6 months
  so         in the wet season the water table stands at or within a foot of the ground. The swale floor is graded at about 18.0' to 18.6'
             over a normal water level of 18.00', so a wet-season level about one foot over normal (19.00') is what those sources point to.
             The tiers are sensitive to it, so the totals are also given at 20.00'. A seasonal high water elevation from civil replaces this.

Reads drawings/data/stormwater-concept.js, stormwater-meander-option.js, survey-spots.json, fences.json, and slides/data/site-map.js.
Writes drawings/data/pasture-seasons.json, which tools/build_report_data.py puts in docs/reference/figures.md.
Needs shapely, numpy, scipy, and ezdxf (for the lidar).  Run after build_stormwater_concept.py and build_meander_option.py:  python tools/build_pasture_seasons.py
"""
import json, os, re, sys

import numpy as np
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
from shapely import contains_xy
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA = os.path.join(ROOT, "drawings", "data")
WET_SEASON_EL = 19.0          # assumed: one foot over the normal water level (18.00'); see the basis above
ALT_EL = 20.0                 # shown for the totals, to give a sense of how much the assumption matters
RAIN = {"station": "NWS Sarasota-Bradenton", "period": "1991-2020", "annual_in": 49.05, "wet_months": "June to September", "wet_in": 29.55,
        "monthly_in": [2.79, 1.92, 2.85, 2.46, 2.58, 7.05, 7.39, 9.11, 6.00, 2.76, 1.81, 2.33]}


def load_js(*path):
    text = open(os.path.join(ROOT, *path), encoding="utf8").read()
    if text.startswith("//"):
        text = text[text.index("\n") + 1:]
    return json.loads(text[text.index("=") + 1:].rstrip().rstrip(";"))


SW = load_js("drawings", "data", "stormwater-concept.js")
SM = load_js("slides", "data", "site-map.js")
OPT = load_js("drawings", "data", "stormwater-meander-option.js")
FT = SM["ft_per_unit"]
E = SW["elevations"]
U = lambda ft: ft / FT
acres = lambda g: g.area * FT * FT / 43560
shape = lambda g: Polygon(g["outer"], g["holes"]).buffer(0)
svg = SM["svg"]


def subpaths(d):
    return [list(zip(n[0::2], n[1::2])) for s in re.finditer(r"M([^MZ]*)Z?", d)
            for n in [[float(v) for v in re.findall(r"-?\d+\.?\d*", s.group(1))]] if len(n) >= 6]


pads = {}
for x in re.finditer(r'<path class="pad site" data-pad="(\d+)" d="([^"]+)"', svg):
    pads[int(x.group(1))] = Polygon(subpaths(x.group(2))[0]).buffer(0)
tags = {int(m.group(1)): m.group(2) for m in re.finditer(r'<g class="tag site" data-pad="(\d+)"[^>]*>.*?>([\d.]+) ac</text>', svg, re.S)}
canopy = Polygon()
for d in re.findall(r' d="([^"]+)"', re.search(r'<g id="canopy"[^>]*>(.*?)</g>', svg, re.S).group(1)):
    for q in subpaths(d):
        p = Polygon(q).buffer(0)
        if p.area > 0:
            canopy = canopy.symmetric_difference(p)
canopy = canopy.buffer(0)
road = unary_union([Polygon(r["outer"]).buffer(0) for r in json.load(open(os.path.join(DATA, "fences.json")))["road_area"]])
pad_toe, pond = shape(SW["pad_toe"]), shape(SW["pond"])
skip = unary_union([road, pad_toe])                           # not pasture; the woods are, and the retention pond counts as water

# ---- elevation bands (finished grade below each elevation), the swale, the filled high ground, and the channel
band = {b["el"]: unary_union([shape(a) for a in b["areas"]]) for b in SW["bands"]}
swale_region = unary_union([shape(g) for g in SW["basin"]])
high_region = unary_union([shape(g) for g in SW["high_ground"]])
below_bfe = band[21].buffer(U(0.7 * E["swale_side"])).intersection(swale_region).union(band[21])   # 21.00' to 21.70' is 0.7 of the 7:1 bank above the 21' line
permanent = unary_union([band[18], band[E["tri_nwl"]]])                                              # the pond, the shelf, and the triangle pond
channel = unary_union([shape(g) for g in OPT["water"]])
wet_water = unary_union([permanent, channel])

# ---- existing grade on a 5' grid, as the earthwork reads it
spots = [s for s in json.load(open(os.path.join(DATA, "survey-spots.json")))["spots"] if not road.buffer(U(12)).contains(Point(s["map"]))]
P, Z = np.array([s["map"] for s in spots]), np.array([s["z"] for s in spots])
x0, y0, x1, y1 = unary_union(list(pads.values())).bounds
gx, gy = np.meshgrid(np.arange(x0, x1, U(5)), np.arange(y0, y1, U(5)))
xy = np.c_[gx.ravel(), gy.ravel()]
ground = griddata(P, Z, xy, method="linear")
gap = np.isnan(ground)
ground[gap] = griddata(P, Z, xy[gap], method="nearest")
unsurveyed = cKDTree(P).query(xy)[0] > U(80)
MEDIAN = float(np.median(Z[Z < 23]))
on_median = unsurveyed.copy()                                 # cells that rest on the assumed median grade
LIDAR = None
if os.path.exists(os.path.join(ROOT, "tools", "lidar_ground.py")):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import lidar_ground
    if lidar_ground.available():                              # the county lidar contours fill in where the survey has no spots
        _L = lidar_ground.ground_at(xy[unsurveyed])
        _use = np.isfinite(_L)
        ground[np.where(unsurveyed)[0][_use]] = _L[_use]
        on_median[np.where(unsurveyed)[0][_use]] = False
        LIDAR = lidar_ground.surface()[1]
ground[on_median] = MEDIAN
CELL = 25.0 / 43560                                           # acres in a 5' x 5' cell


def by_grade(region, wet_el):
    """Acres of a region left as it is, by existing grade; and how many of them rest on the assumed median grade."""
    m = contains_xy(region, xy[:, 0], xy[:, 1]) if not region.is_empty else np.zeros(len(xy), bool)
    z = ground[m]
    return ({"dry": float((z < wet_el).sum() * CELL), "wet": float(((z >= wet_el) & (z < E["bfe"])).sum() * CELL), "storm": float((z >= E["bfe"]).sum() * CELL)},
            float(on_median[m].sum() * CELL))


def tiers(domain, wet_el):
    """The four parts of a piece of pasture, as the concept would leave it."""
    swale = domain.intersection(swale_region)
    filled = domain.intersection(high_region).difference(swale)
    rest = domain.difference(swale).difference(filled)          # the woods and any ground the concept does not touch
    wet_line = band[wet_el]
    g, _ = by_grade(rest, wet_el)
    water = wet_water.intersection(swale)
    return {"dry": acres(wet_line.difference(wet_water).intersection(swale)) + g["dry"],
            "wet": acres(below_bfe.difference(wet_line).difference(channel).intersection(swale)) + g["wet"],
            "storm": acres(swale.difference(below_bfe).difference(channel)) + acres(filled) + g["storm"],
            "water": acres(water)}


rows, tot, tot_ex = [], {}, {"dry": 0.0, "wet": 0.0, "storm": 0.0}
unsur = 0.0
for i in sorted(pads):
    pd = pads[i]
    dom = pd.difference(skip).buffer(0)
    t = tiers(dom, WET_SEASON_EL)
    wd = tiers(dom.intersection(canopy), WET_SEASON_EL)                       # the woods' share of each part
    ex, _ = by_grade(dom, WET_SEASON_EL)                                       # the paddock as it stands, before the concept
    _, un = by_grade(dom.difference(swale_region).difference(high_region), WET_SEASON_EL)
    unsur += un
    for k in tot_ex:
        tot_ex[k] += ex[k]
    rows.append({"paddock": tags.get(i, "?"), "paddock_ac": round(acres(pd), 1), "ground_ac": round(acres(dom), 2),
                 **{f"{k}_ac": round(v, 2) for k, v in t.items()}, "woods_ac": round(sum(wd.values()), 2),
                 "existing": {f"{k}_ac": round(v, 2) for k, v in ex.items()}})
    gap_ac = round(acres(dom) - sum(t.values()), 2)
    assert abs(gap_ac) <= 0.05, (tags.get(i), gap_ac)           # the four parts add up to the paddock's pasture (the 5' grid rounds)
keys = ("paddock_ac", "ground_ac", "dry_ac", "wet_ac", "storm_ac", "water_ac", "woods_ac")
tot = {k: round(sum(r[k] for r in rows), 2) for k in keys}
alt = {f"{k}_ac": round(v, 2) for k, v in
       {k: sum(tiers(pads[i].difference(skip).buffer(0), ALT_EL)[k] for i in pads) for k in ("dry", "wet", "storm", "water")}.items()}
rows.sort(key=lambda r: -float(r["paddock"]))
out = {"note": "Generated by tools/build_pasture_seasons.py. Do not edit by hand.", "wet_season_el": WET_SEASON_EL, "bfe": E["bfe"], "nwl": E["nwl"],
       "rainfall": RAIN, "soils": ["Delray fine sand (very poorly drained)", "Holopaw fine sand (poorly drained)"],
       "paddocks": rows, "total": tot, "existing_total": {f"{k}_ac": round(v, 2) for k, v in tot_ex.items()},
       "alternative": {"wet_season_el": ALT_EL, **alt}, "median_grade": round(MEDIAN, 1), "assumed_grade_ac": round(unsur, 1),
       "lidar": LIDAR, "lidar_ac": round(float((unsurveyed & ~on_median & contains_xy(unary_union([p.difference(skip) for p in pads.values()]), xy[:, 0], xy[:, 1])).sum() * CELL), 1)}
json.dump(out, open(os.path.join(DATA, "pasture-seasons.json"), "w", encoding="utf8"), indent=1)
print("lidar", LIDAR, "| acres on lidar ground", out["lidar_ac"])
print("ground", tot["ground_ac"], "ac | wet-season level", WET_SEASON_EL, "| median grade", out["median_grade"], "| acres on the median grade", out["assumed_grade_ac"])
for r in rows:
    print(r["paddock"], {k: r[k] for k in ("ground_ac", "dry_ac", "wet_ac", "storm_ac", "water_ac", "woods_ac")}, "existing", r["existing"])
print("total", tot)
print("existing total", out["existing_total"])
print("alt", alt)
