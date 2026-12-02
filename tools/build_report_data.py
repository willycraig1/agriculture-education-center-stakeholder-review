"""One register of the plan's figures, for the report, the sheets, and pricing.

Reads the generated site data and writes:
  drawings/data/report-data.json   every figure with its value, unit, status, and source
  docs/reference/figures.md        the same register as tables, for reading

Each figure carries a status (see docs/reference/report-data-framework.md):
  directed       given by the owner or the architect
  measured       taken from the survey or the drawings
  assumed        a planning assumption that civil still has to confirm
  estimate       calculated from the concept; rough until civil designs it
  needs-recheck  calculated before the stormwater concept and not yet updated for it

Run after build_stormwater_concept.py and build_capacity_data.py:  python tools/build_report_data.py
"""
import json, math, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def load_js(*path):
    text = open(os.path.join(ROOT, *path), encoding="utf8").read()
    if text.startswith("//"):
        text = text[text.index("\n") + 1:]
    return json.loads(text[text.index("=") + 1:].rstrip().rstrip(";"))


SW = load_js("drawings", "data", "stormwater-concept.js")
SM = load_js("slides", "data", "site-map.js")
OPT = load_js("drawings", "data", "stormwater-meander-option.js")        # the proposed concept's meandering channel (tools/build_meander_option.py)
_sp = os.path.join(ROOT, "drawings", "data", "pasture-seasons.json")
SEAS = json.load(open(_sp, encoding="utf8")) if os.path.exists(_sp) else None   # tools/build_pasture_seasons.py
CAP = load_js("slides", "data", "pasture-capacity.js")
FT = SM["ft_per_unit"]
E, A, Q = SW["elevations"], SW["areas_ac"], SW["earthwork_cy"]
CONCEPT = "drawings/data/stormwater-concept.js"
INPUTS = "tools/stormwater_inputs.py"
CHANNEL = "drawings/data/stormwater-meander-option.js"
SEASONS = "drawings/data/pasture-seasons.json"
CH, CHS = OPT["design"], OPT["stats"]


def length_ft(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:])) * FT


def area_ac(ring):
    twice = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:]))
    return abs(twice) / 2 * FT * FT / 43560


fill = Q["fill_in_basin"] + Q["fill_pad"] + Q["fill_high_ground"]
culvert_names = {"Path A": "Path A culvert", "Path B": "Path B culvert", "Path C": "Path C culvert", "Road": "Pond outlet under the road",
                 "Entry drive": "Entry drive culvert", "Outfall": "Link to the existing outfall"}
GROUPS = [
    ("Site", [
        ("site.parcel_published", "Main parcel, as published by the Property Appraiser", 60.83, "ac", "directed", "SCPA, per the architect"),
        ("site.parcel_measured", "Main parcel, as drawn", SM["site_acres_footprint"], "ac", "measured", "slides/data/site-map.js"),
        ("site.canopy", "Woods on the main parcel", SM["canopy_acres"], "ac", "measured", "slides/data/site-map.js"),
        ("site.pasture_fenced", "Fenced pasture", A["pasture_fenced"], "ac", "measured", CONCEPT),
    ]),
    ("Elevations", [
        ("el.bfe", "Base flood elevation, modelled 100-year", E["bfe"], "ft", "directed", INPUTS),
        ("el.pad", "Raised building pad, BFE + 1'", E["pad"], "ft", "directed", INPUTS),
        ("el.high_ground", "High ground, paths, and top of bank", E["high_ground"], "ft", "assumed", INPUTS),
        ("el.nwl", "Retention pond normal water level", E["nwl"], "ft", "assumed", INPUTS),
        ("el.shelf", "Littoral shelf", E["shelf"], "ft", "assumed", INPUTS),
        ("el.pond_bottom", "Retention pond bottom", E["pond_bottom"], "ft", "assumed", INPUTS),
        ("el.tri_nwl", "North triangle pond normal water level", E["tri_nwl"], "ft", "assumed", INPUTS),
        ("el.tri_bottom", "North triangle pond bottom", E["tri_bottom"], "ft", "assumed", INPUTS),
        ("el.outlet_invert", "Swale invert where the triangle pond discharges", SW["outlet_invert_at_bend"], "ft", "estimate", CONCEPT),
        ("slope.swale", "Typical swale bank, horizontal to 1 vertical", E["swale_side"], ":1", "assumed", INPUTS),
        ("slope.pond", "Pond bank, horizontal to 1 vertical", E["pond_side"], ":1", "assumed", INPUTS),
    ]),
    ("Areas", [
        ("area.open_pasture", "Open pasture", A["open_pasture"], "ac", "measured", CONCEPT),
        ("area.swale_in_open", "Open pasture that becomes swale", A["swale_in_open"], "ac", "estimate", CONCEPT),
        ("area.high_in_open", "Open pasture that stays high ground", A["high_ground_in_open"], "ac", "estimate", CONCEPT),
        ("area.swale_share", "Swale share of open pasture (owner's target: 70%)", round(SW["swale_share_of_open"] * 100), "%", "estimate", CONCEPT),
        ("area.swale_total", "Swale, all areas", A["swale_total"], "ac", "estimate", CONCEPT),
        ("area.pad", "Raised pad", A["pad"], "ac", "estimate", CONCEPT),
        ("area.pad_slopes", "Raised pad with its slopes", A["pad_with_slopes"], "ac", "estimate", CONCEPT),
        ("area.pond", "Retention pond", A["pond"], "ac", "estimate", CONCEPT),
        ("area.tri_pond", "North triangle pond", round(area_ac(SW["tri_pond"]["outer"]), 2), "ac", "estimate", CONCEPT),
        ("area.woods_trimmed", "Woods edge trimmed for the swale", SW["woods_cleared_ac"], "ac", "estimate", CONCEPT),
    ]),
    ("Paths", [(f"path.{p['name'][-1].lower()}", f"{p['name']}: {p['what']}", round(length_ft(p["line"]), -1), "ft", "estimate", CONCEPT) for p in SW["paths"]]),
    ("Culverts", [(f"culvert.{c['name'].lower().replace(' ', '_')}", culvert_names[c["name"]], c["ft"], "ft", "estimate", CONCEPT) for c in SW["culvert_check"]]),
    ("Earthwork", [
        ("earth.cut", "Cut, swales and ponds", Q["cut_swale_and_pond"], "cy", "estimate", CONCEPT),
        ("earth.fill_banks", "Fill, swale banks", Q["fill_in_basin"], "cy", "estimate", CONCEPT),
        ("earth.fill_pad", "Fill, raised pad", Q["fill_pad"], "cy", "estimate", CONCEPT),
        ("earth.fill_high", "Fill, high ground and paths", Q["fill_high_ground"], "cy", "estimate", CONCEPT),
        ("earth.fill_total", "Fill, total", fill, "cy", "estimate", CONCEPT),
        ("earth.import" if Q["net_cut"] < 0 else "earth.surplus", "Imported fill" if Q["net_cut"] < 0 else "Surplus cut, to place on site or haul off", abs(Q["net_cut"]), "cy", "estimate", CONCEPT),
        ("earth.storage_lost", "Floodplain storage lost", Q["storage_lost_below_bfe"], "cy", "estimate", CONCEPT),
        ("earth.storage_gained", "Floodplain storage gained", Q["storage_gained_below_bfe"], "cy", "estimate", CONCEPT),
        ("earth.unsurveyed", "Share of the swale with no survey spots", round(SW["survey_gap"]["share_of_swale_unsurveyed"] * 100), "%", "measured", CONCEPT),
    ]),
    ("Meandering channel, proposed concept (the figures above were built without it)", [
        ("channel.length", "Low-flow channel, length", CHS["channel_ft"], "ft", "estimate", CHANNEL),
        ("channel.straight", "Straight run it replaces", CHS["straight_run_ft"], "ft", "estimate", CHANNEL),
        ("channel.added", "Added length from the bends", CHS["added_ft"], "ft", "estimate", CHANNEL),
        ("channel.added_pct", "Added length, share of the straight run", CHS["added_pct"], "%", "estimate", CHANNEL),
        ("channel.bends", "Length with bends", CHS["axis_with_bends_ft"], "ft", "estimate", CHANNEL),
        ("channel.width", "Channel width", CH["width_ft"], "ft", "assumed", CHANNEL),
        ("channel.depth", "Channel depth below normal water", CH["depth_ft"], "ft", "assumed", CHANNEL),
        ("channel.radius", "Bend radius, design", CH["radius_ft"], "ft", "assumed", CHANNEL),
        ("channel.invert_main", "Channel invert, main swale", CH["invert_main"], "ft", "assumed", CHANNEL),
        ("channel.invert_triangle", "Channel invert, north triangle", CH["invert_triangle"], "ft", "assumed", CHANNEL),
        ("channel.wet_area", "Water surface of the channel", CHS["wet_ac"], "ac", "estimate", CHANNEL),
        ("earth.cut_channel", "Added cut, channel", CHS["cut_cy"], "cy", "estimate", CHANNEL),
        ("earth.cut_with_channel", "Cut, swales, ponds, and channel", Q["cut_swale_and_pond"] + CHS["cut_cy"], "cy", "estimate", CHANNEL),
        ("earth.surplus_with_channel" if Q["net_cut"] + CHS["cut_cy"] > 0 else "earth.import_with_channel", "Surplus cut with the channel, to place on site or haul off" if Q["net_cut"] + CHS["cut_cy"] > 0 else "Imported fill with the channel's spoil reused on site", abs(Q["net_cut"] + CHS["cut_cy"]), "cy", "estimate", CHANNEL),
    ]),
    ("Pasture capacity", [(f"capacity.level{L['level']}", f"{L['name']} herd, planning figure", L["ce_planning"], "CE", "needs-recheck", "slides/data/pasture-capacity.js") for L in CAP["levels"]]),
]

figures = [{"id": i, "group": g, "label": lab, "value": v, "unit": u, "status": st, "source": src} for g, rows in GROUPS for i, lab, v, u, st, src in rows]
if SEAS:
    _T = SEAS["total"]
    GROUPS.append(("Pasture by season, proposed concept with the channel", [
        ("season.wet_level", "Wet-season water level (assumed from rainfall and soils; civil to confirm)", SEAS["wet_season_el"], "ft", "assumed", SEASONS),
        ("season.dry", "Pasture usable in the dry season only (woods included)", _T["dry_ac"], "ac", "estimate", SEASONS),
        ("season.wet", "Pasture dry in the wet season (woods included)", _T["wet_ac"], "ac", "estimate", SEASONS),
        ("season.storm", "Pasture that stays dry in the 100-year storm (woods included)", _T["storm_ac"], "ac", "estimate", SEASONS),
        ("season.water", "Ground that is water all year (retention pond, shelf, triangle pond, channel)", _T["water_ac"], "ac", "estimate", SEASONS),
        ("condition.dry.water", "Dry season: water", _T["water_ac"], "ac", "estimate", SEASONS),
        ("condition.dry.pasture", "Dry season: pasture", round(_T["wet_ac"] + _T["dry_ac"] + _T["storm_ac"], 2), "ac", "estimate", SEASONS),
        ("condition.wet.water", "Wet season: water", round(_T["water_ac"] + _T["dry_ac"], 2), "ac", "estimate", SEASONS),
        ("condition.wet.pasture", "Wet season: pasture", round(_T["wet_ac"] + _T["storm_ac"], 2), "ac", "estimate", SEASONS),
        ("condition.storm.water", "100-year storm: water", round(_T["water_ac"] + _T["dry_ac"] + _T["wet_ac"], 2), "ac", "estimate", SEASONS),
        ("condition.storm.pasture", "100-year storm: pasture", _T["storm_ac"], "ac", "estimate", SEASONS),
    ]))
    figures = [{"id": i, "group": g, "label": lab, "value": v, "unit": u, "status": st, "source": src} for g, rows in GROUPS for i, lab, v, u, st, src in rows]
paddocks = [{"paddock_ac": p["acres"], "open_ac": p["open"], "high_ground_pct": p["high_pct"]} for p in SW["by_paddock"]]
json.dump({"note": "Generated by tools/build_report_data.py. Do not edit by hand.", "figures": figures, "paddocks": paddocks},
          open(os.path.join(ROOT, "drawings", "data", "report-data.json"), "w", encoding="utf8"), indent=1)


def show(v, unit):
    text = f"{v:,.0f}" if isinstance(v, (int, float)) and abs(v) >= 1000 else f"{v:g}"
    if unit == "ft" and isinstance(v, float) and abs(v) < 40:
        text = f"{v:.2f}'"
        return text
    return {"ac": f"{text} ac", "%": f"{text}%", ":1": f"{text}:1", "ft": f"{text} ft", "cy": f"{text} cy", "CE": f"{text} CE"}[unit]


out = ["# Figures register", "", "Generated by `tools/build_report_data.py`. Do not edit by hand. Status terms are defined in `report-data-framework.md`.", ""]
for g, rows in GROUPS:
    out += [f"## {g}", "", "| ID | Figure | Value | Status |", "|---|---|---|---|"]
    out += [f"| `{i}` | {lab} | {show(v, u)} | {st} |" for i, lab, v, u, st, _ in rows] + [""]
out += ["## High ground left in each paddock", "", "| Paddock | Open ground | Stays high |", "|---|---|---|"]
out += [f"| {p['paddock_ac']} ac | {p['open_ac']} ac | {p['high_ground_pct']}% |" for p in sorted(paddocks, key=lambda p: -p["paddock_ac"])] + [""]
if SEAS:
    T, ALT, EX, R = SEAS["total"], SEAS["alternative"], SEAS["existing_total"], SEAS["rainfall"]
    lvl = SEAS["wet_season_el"]
    out += ["## Pasture by season in each paddock", "",
            f"Proposed concept with the meandering channel. All of each paddock's ground is pasture, **woods included**, except the road, the pad's slopes, and the retention pond. Status: estimate.", "",
            f"- **Dry season only:** below the wet-season water level of {lvl:.2f}', above the normal water level of {SEAS['nwl']:.2f}'. Under water or saturated in the wet season.",
            f"- **Wet season:** from {lvl:.2f}' up to the base flood elevation of {SEAS['bfe']:.2f}'. Above the water, but the soils are saturated within about a foot of the surface. Under water in the 100-year storm.",
            f"- **100-year storm:** at or above {SEAS['bfe']:.2f}'. Stays dry through the 100-year storm, so it is where the animals go. It includes the top of the swale banks.",
            "- **Water:** the retention pond, the littoral shelf, the north triangle pond, and the channel. Not pasture.", "",
            "Ground elevation: the graded surface inside the swale, 22.00' on the filled high ground, and the survey's existing grade in the woods, which the concept leaves alone.", "",
            "| Paddock | Drawn area | Ground | Dry season only | Wet season | 100-year storm | Water | Woods, included |", "|---|---|---|---|---|---|---|---|"]
    out += [f"| {p['paddock']} ac | {p['paddock_ac']} ac | {p['ground_ac']} ac | {p['dry_ac']} ac | {p['wet_ac']} ac | {p['storm_ac']} ac | {p['water_ac']} ac | {p['woods_ac']} ac |" for p in SEAS["paddocks"]]
    out += [f"| **All paddocks** | {T['paddock_ac']} ac | {T['ground_ac']} ac | {T['dry_ac']} ac | {T['wet_ac']} ac | {T['storm_ac']} ac | {T['water_ac']} ac | {T['woods_ac']} ac |", "",
            "Paddocks are named by the acres on the sheets. The drawn area is the outline in the site data, up to 0.2 ac more than the sheet label. Ground is the drawn area less the road and the pad's slopes.", "",
            "### Water and pasture in each condition", "",
            "The same ground added up to 100% three ways. In each condition every acre is either water or pasture. The water grows as the water rises, and the pasture is what is left.", "",
            "- **Dry season:** water is the ponds, shelf, and channel; everything else is pasture.",
            f"- **Wet season:** water also takes the dry-season-only ground, under water or saturated below {lvl:.2f}'. Pasture is the wet-season and 100-year ground.",
            f"- **100-year storm:** water also takes everything below {SEAS['bfe']:.2f}'. Pasture is the ground at or above it.", "",
            "| Paddock | Ground | Dry season: water | Dry season: pasture | Wet season: water | Wet season: pasture | 100-year storm: water | 100-year storm: pasture |", "|---|---|---|---|---|---|---|---|"]
    def _cond(p):
        w, d, we, st = p["water_ac"], p["dry_ac"], p["wet_ac"], p["storm_ac"]
        g = round(w + d + we + st, 2) or 1
        pct = lambda a: f"{a:.2f} ac ({round(100 * a / g)}%)"
        return [pct(w), pct(d + we + st), pct(w + d), pct(we + st), pct(w + d + we), pct(st)], g
    for p in SEAS["paddocks"]:
        c, g = _cond(p)
        out.append(f"| {p['paddock']} ac | {g:.2f} ac | " + " | ".join(c) + " |")
    c, g = _cond(T)
    out += [f"| **All paddocks** | {g:.2f} ac | " + " | ".join(c) + " |", "",
            f"**Before the concept** (existing grade, same ground): {EX['dry_ac']} ac dry season only, {EX['wet_ac']} ac wet season, {EX['storm_ac']} ac 100-year storm. The concept raises the 100-year refuge to {T['storm_ac']} ac and turns the swale floors into dry-season-only grazing.", "",
            "### Basis for the wet-season level", "",
            f"- **Rainfall:** {R['station']} normals, {R['period']}: {R['annual_in']} in a year. {R['wet_months']} brings {R['wet_in']} in (60%); October to May averages about 2.4 in a month.",
            "- **Soils:** Delray fine sand (very poorly drained) and Holopaw fine sand (poorly drained). NRCS describes Delray with the water table within about 12 in of the surface for 6 to 9 months in most years, and Holopaw at about 6 to 12 in for 2 to 6 months. The NRCS pages did not load for this work, so those descriptions come from search summaries; check them against the official series descriptions.",
            f"- **Reading:** in the wet season the water table stands at or within a foot of the ground. The swale floor is graded at about 18.0' to 18.6' over a normal water level of 18.00', so a wet-season level about a foot over normal ({lvl:.2f}') is what these sources point to. It is a reasoned estimate, not a model. A seasonal high water elevation from civil replaces it.", "",
            f"**Sensitivity.** If the wet-season level were {ALT['wet_season_el']:.2f}' instead, the totals would be {ALT['dry_ac']} ac dry season only, {ALT['wet_ac']} ac wet season, {ALT['storm_ac']} ac 100-year storm, and {ALT['water_ac']} ac water. About {SEAS['lidar_ac']} ac of the paddock ground has no survey spots within 80 ft (the north triangle interior has none), so its existing grade is read from the county lidar contours (`tools/lidar_ground.py`), which match the survey spots to within 0.75 ft at {round(SEAS['lidar']['within_0.75ft'] * 100)}% of them (median {SEAS['lidar']['median_diff_ft']} ft, RMSE {SEAS['lidar']['rmse_ft']} ft) and are not a survey. The earthwork (cut, fill, and flood storage) reads the same lidar there.", ""]
out += ["## Earthwork sensitivity", "",
        "In the north triangle the existing grade is the county lidar, not a survey. Test runs with that ground moved 0.64 ft down and up (the lidar's stated vertical accuracy at 95%) give a surplus cut of about 3,900 cy and 20,900 cy, a cut of about 39,600 cy and 50,100 cy, and flood storage gained of about 29,700 cy and 38,200 cy against 20,800 cy and 15,400 cy lost. Either way the plan has surplus cut and gains more flood storage than it loses. A survey of the north triangle narrows this.", ""]
os.makedirs(os.path.join(ROOT, "docs", "reference"), exist_ok=True)
open(os.path.join(ROOT, "docs", "reference", "figures.md"), "w", encoding="utf8", newline="\n").write("\n".join(out))
print("figures", len(figures), "| statuses", {s: sum(f["status"] == s for f in figures) for s in sorted({f["status"] for f in figures})})
