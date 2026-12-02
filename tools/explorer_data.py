"""Cell data for the pasture-by-season explorer (tools/build_pasture_explorer.py).

A 10' grid over the paddocks. Each cell carries: its paddock, whether it is woods, whether it is water (pond, shelf, or channel), the ground
elevation as the proposed concept leaves it, and the existing ground elevation. The explorer's slider then classifies the cells.

Ground as the concept leaves it: the graded surface inside the swale (source/site-edits/pasture-surface.npz, saved by
build_stormwater_concept.py), 22.00' on the filled high ground and the paths, and the existing ground in the woods, which the concept leaves alone.
Existing ground: the survey's spots, with the county lidar where there are none (tools/lidar_ground.py).
Needs shapely, numpy, scipy, ezdxf (lidar).
"""
import json, os, re, sys

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from shapely import contains_xy
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lidar_ground

CELL_FT = 10.0


def load_js(*path):
    text = open(os.path.join(ROOT, *path), encoding="utf8").read()
    if text.startswith("//"):
        text = text[text.index("\n") + 1:]
    return json.loads(text[text.index("=") + 1:].rstrip().rstrip(";"))


def build():
    SW = load_js("drawings", "data", "stormwater-concept.js")
    SM = load_js("slides", "data", "site-map.js")
    OPT = load_js("drawings", "data", "stormwater-meander-option.js")
    FT = SM["ft_per_unit"]
    shape = lambda g: Polygon(g["outer"], g["holes"]).buffer(0)
    svg = SM["svg"]

    def subpaths(d):
        return [list(zip(n[0::2], n[1::2])) for s in re.finditer(r"M([^MZ]*)Z?", d)
                for n in [[float(v) for v in re.findall(r"-?\d+\.?\d*", s.group(1))]] if len(n) >= 6]

    pads = {int(m.group(1)): Polygon(subpaths(m.group(2))[0]).buffer(0) for m in re.finditer(r'<path class="pad site" data-pad="(\d+)" d="([^"]+)"', svg)}
    tags = {int(m.group(1)): m.group(2) for m in re.finditer(r'<g class="tag site" data-pad="(\d+)"[^>]*>.*?>([\d.]+) ac</text>', svg, re.S)}
    labels = {int(m.group(1)): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r'<g class="tag site" data-pad="(\d+)" transform="translate\(([\d.]+) ([\d.]+)\)"', svg)}
    canopy = Polygon()
    for d in re.findall(r' d="([^"]+)"', re.search(r'<g id="canopy"[^>]*>(.*?)</g>', svg, re.S).group(1)):
        for q in subpaths(d):
            p = Polygon(q).buffer(0)
            if p.area > 0:
                canopy = canopy.symmetric_difference(p)
    canopy = canopy.buffer(0)
    road = unary_union([Polygon(r["outer"]).buffer(0) for r in json.load(open(os.path.join(ROOT, "drawings", "data", "fences.json")))["road_area"]])
    skip = unary_union([road, shape(SW["pad_toe"])])             # the retention pond counts as water
    swale_region = unary_union([shape(g) for g in SW["basin"]])
    high_region = unary_union([shape(g) for g in SW["high_ground"]])
    band = {b["el"]: unary_union([shape(a) for a in b["areas"]]) for b in SW["bands"]}
    water = unary_union([band[18], band[SW["elevations"]["tri_nwl"]], unary_union([shape(g) for g in OPT["water"]])])

    # the finished surface on its 4' grid, filled outward so every swale cell has a value
    S = np.load(os.path.join(ROOT, "source", "site-edits", "pasture-surface.npz"))
    zs = S["z"].copy()
    from scipy.ndimage import distance_transform_edt
    bad = np.isnan(zs)
    idx = distance_transform_edt(bad, return_distances=False, return_indices=True)
    zfill = zs[tuple(idx)]
    surf = RegularGridInterpolator((S["gys"], S["gxs"]), zfill, bounds_error=False, fill_value=None)

    allp = unary_union(list(pads.values()))
    x0, y0, x1, y1 = allp.bounds
    step = CELL_FT / FT
    xs, ys = np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step)
    gx, gy = np.meshgrid(xs, ys)
    xy = np.c_[gx.ravel(), gy.ravel()]
    pd = np.full(len(xy), 255, np.uint8)
    for i, p in pads.items():
        pd[contains_xy(p.difference(skip).buffer(0), xy[:, 0], xy[:, 1])] = i
    keep = pd != 255
    pts = xy[keep]
    in_swale = contains_xy(swale_region, pts[:, 0], pts[:, 1])
    in_high = contains_xy(high_region, pts[:, 0], pts[:, 1]) & ~in_swale
    woods = contains_xy(canopy, pts[:, 0], pts[:, 1])
    wet = contains_xy(water, pts[:, 0], pts[:, 1]) & in_swale
    exist = lidar_ground.existing_ground(pts)
    final = exist.copy()
    final[in_high] = 22.0
    final[in_swale] = surf(np.c_[pts[:, 1], pts[:, 0]][in_swale])
    z = np.full(len(xy), np.nan)
    ze = np.full(len(xy), np.nan)
    flags = np.zeros(len(xy), np.uint8)
    z[keep], ze[keep] = final, exist
    flags[np.where(keep)[0][woods]] |= 1
    flags[np.where(keep)[0][wet]] |= 2
    flags[np.where(keep)[0][in_swale]] |= 4
    q = lambda a: np.where(np.isfinite(a), np.round(a * 100), -32768).astype(np.int16)
    rings = []
    for i in sorted(pads):
        g = pads[i].simplify(step * 0.4)
        rings.append({"id": i, "tag": tags.get(i, "?"), "ring": [[round(a, 1), round(b, 1)] for a, b in g.exterior.coords],
                      "label": list(labels.get(i, g.representative_point().coords[0]))})
    basins = [[[round(a, 1), round(b, 1)] for a, b in p.exterior.coords] for p in (swale_region.geoms if hasattr(swale_region, "geoms") else [swale_region])]
    return {"x0": x0, "y0": y0, "step": step, "nx": len(xs), "ny": len(ys), "cell_ac": CELL_FT * CELL_FT / 43560, "ft": FT,
            "pd": pd, "flags": flags, "z": q(z), "ze": q(ze), "paddocks": rings, "basins": basins,
            "bfe": SW["elevations"]["bfe"], "nwl": SW["elevations"]["nwl"], "pad_el": SW["elevations"]["pad"],
            "lidar": lidar_ground.surface()[1] if lidar_ground.available() else None}


if __name__ == "__main__":
    d = build()
    pdv, fl, z = d["pd"], d["flags"], d["z"].astype(float) / 100
    keep = pdv != 255
    print("cells", keep.sum(), "ac", round(keep.sum() * d["cell_ac"], 2))
    for wet_el in (19.0, 20.0):
        zz = z[keep]
        water = (fl[keep] & 2) > 0
        dry = (~water) & (zz < wet_el)
        wetm = (~water) & (zz >= wet_el) & (zz < d["bfe"])
        storm = (~water) & (zz >= d["bfe"])
        ac = d["cell_ac"]
        print(wet_el, "dry", round(dry.sum() * ac, 2), "wet", round(wetm.sum() * ac, 2), "storm", round(storm.sum() * ac, 2), "water", round(water.sum() * ac, 2))
