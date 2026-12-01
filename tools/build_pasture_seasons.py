"""Pasture by season in each paddock, for the proposed stormwater concept (with the meandering channel).

Splits each paddock's open ground into what the animals can use when:
  dry season only    ground below the wet-season water level (swale floors): grazed only when the swales are dry
  wet season         ground above the wet-season level but below the 100-year flood (BFE): dry in the wet season, under water in the 100-year storm
  100-year storm     ground at or above the BFE: stays dry through the 100-year storm, the animals' refuge
  water              the ponds, the littoral shelf, and the low-flow channel: not pasture
The four add up to the paddock's open ground, the same open ground the figures register counts.

Reads drawings/data/stormwater-concept.js (the elevation bands), stormwater-meander-option.js (the channel),
slides/data/site-map.js (paddocks and woods), and drawings/data/fences.json (the road).
Writes drawings/data/pasture-seasons.json, which tools/build_report_data.py puts in docs/reference/figures.md.
Needs shapely.  Run after build_stormwater_concept.py and build_meander_option.py:  python tools/build_pasture_seasons.py

The wet-season water level is an assumption (WET_SEASON_EL): the project has no seasonal high water data yet, so civil
must replace it. The elevation bands on the concept are 1' apart (19', 20', 21'), so it can be 19.0 or 20.0.
"""
import json, os, re

from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
WET_SEASON_EL = 19.0          # assumed: one foot over the normal water level (18.00'); alternative 20.0
ALT_EL = 20.0                 # shown for the totals, to give a sense of how much the assumption matters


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


# ---- the same open ground build_stormwater_concept.py counts: paddocks less woods, road, the pad's slopes, and the pond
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
road = unary_union([Polygon(r["outer"]).buffer(0) for r in json.load(open(os.path.join(ROOT, "drawings", "data", "fences.json")))["road_area"]])
open_pasture = unary_union(list(pads.values())).difference(unary_union([canopy, road, shape(SW["pad_toe"]), shape(SW["pond"])])).buffer(0)

# ---- ground by elevation. A band is the finished ground below one elevation.
band = {b["el"]: unary_union([shape(a) for a in b["areas"]]) for b in SW["bands"]}
basin = unary_union([shape(g) for g in SW["basin"]])
below_bfe = band[21].buffer(U(0.7 * E["swale_side"])).intersection(basin).union(band[21])   # 21.00' to 21.70' is 0.7 of the 7:1 bank above the 21' line
permanent = unary_union([band[18], band[E["tri_nwl"]]])                                        # the pond, the shelf, and the triangle pond
channel = unary_union([shape(g) for g in OPT["water"]])


def split(wet_el, domain):
    wet_line = band[wet_el]
    water = unary_union([permanent, channel]).intersection(domain)
    dry = wet_line.difference(unary_union([permanent, channel])).intersection(domain)
    wet = below_bfe.difference(wet_line).difference(channel).intersection(domain)
    storm = domain.difference(below_bfe).difference(channel)
    return {"dry_ac": acres(dry), "wet_ac": acres(wet), "storm_ac": acres(storm), "water_ac": acres(water)}


rows = []
for i in sorted(pads):
    pd = pads[i]
    dom = pd.intersection(open_pasture)
    s = split(WET_SEASON_EL, dom)
    rows.append({"paddock": tags.get(i, "?"), "paddock_ac": round(acres(pd), 1), "woods_ac": round(acres(pd.intersection(canopy)), 1),
                 "open_ac": round(acres(dom), 2), **{k: round(v, 2) for k, v in s.items()}})
tot = {k: round(sum(r[k] for r in rows), 2) for k in ("paddock_ac", "woods_ac", "open_ac", "dry_ac", "wet_ac", "storm_ac", "water_ac")}
alt = {k: round(v, 2) for k, v in split(ALT_EL, open_pasture).items()}
for r in rows:
    gap = round(r["open_ac"] - (r["dry_ac"] + r["wet_ac"] + r["storm_ac"] + r["water_ac"]), 2)
    assert abs(gap) <= 0.03, (r["paddock"], gap)      # the four parts must add up to the open ground (rounding only)
rows.sort(key=lambda r: -float(r["paddock"]))
out = {"note": "Generated by tools/build_pasture_seasons.py. Do not edit by hand.", "wet_season_el": WET_SEASON_EL, "bfe": E["bfe"], "nwl": E["nwl"],
       "channel_ac": round(acres(channel.intersection(open_pasture)), 2), "paddocks": rows, "total": tot,
       "alternative": {"wet_season_el": ALT_EL, **alt}}
json.dump(out, open(os.path.join(ROOT, "drawings", "data", "pasture-seasons.json"), "w", encoding="utf8"), indent=1)
print("open pasture", tot["open_ac"], "ac (register: %s)" % SW["areas_ac"]["open_pasture"], "| wet-season level", WET_SEASON_EL)
for r in rows:
    print(r)
print("total", tot)
print("alt", alt)
