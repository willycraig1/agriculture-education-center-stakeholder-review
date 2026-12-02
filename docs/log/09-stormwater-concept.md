# Stormwater concept, November 2026 (decision history; current state is in docs/reference/)

Moved verbatim from the original NOTES.md. `<!-- from line n -->` marks where each entry stood.

<!-- from line 1250 -->
## 2026-11-18: owner's stormwater direction on the site plan sheets (AS-1, AS-2)
Direction (via the architect): raise the holding pens, new barns, turnout yards, and working spaces to BFE + 1'; open the
retention pond into the historical slough bed (native predators for mosquito control, migratory bird habitat); expand the
bed with wide radii, leaving about 30% of the open pasture just above the BFE; connect under the road to a similar swale in
the north triangle pasture; add high-ground paths to the gates across the swale centerlines, on culverts.
- `tools/build_stormwater_concept.py` -> `drawings/data/stormwater-concept.js`, drawn by `tools/sheet.html` on AS-1 and AS-2
  only. The deck's slides and `site-map.js` are unchanged. `?stormwater=0` prints the sheets as they stood before.
- BFE +21.70', the modelled 100-year elevation (architect, 2026-11-18). Raised pad +22.70'. Civil's earlier 21.70' covered
  building floor now sits a foot below the pad. High ground +22.00' and swale average +18.50' are planning assumptions.
- Result: 20.2 ac of open pasture, 13.6 ac (67%) swale and 6.6 ac (33%) high ground. Pad 1.6 ac (2.0 ac with slopes). Three
  paths (A and B in the main pasture, C in the triangle), three path culverts, the road culvert (about 86 ft), and the entry
  culvert replaced. The swale takes about 1.9 ac of ragged woods edge so its banks can hold their radii.
- Earthwork from survey spots, rough: cut 37,800 cy, fill 29,400 cy, net cut 8,500 cy. Storage below the BFE: 22,900 cy lost,
  36,500 cy gained. About 35% of the swale has no survey spots (north triangle), so +19.9' is assumed there.
- For civil: confirm grades, culvert sizes, compensation, and permitting. Pasture capacity has not been rechecked.

## 2026-11-18: stormwater sheets, architect's review
- Path B rerouted off the fence line: from the road gate it crosses the swale centerline once, then curves past the wooded
  island in the 3.7 ac paddock to the hub gate (about 318 ft). Path A is unchanged. The route is my reading of "rerouted".
- The swale and pond are now one graded surface with 1' contours. Assumed for civil to confirm: NWL 18.00', littoral shelf
  17.50', pond bottom 12.00', swale banks 12:1, pond banks 4:1. The swale floor falls to the pond and works as its shelf.
- Pond limits (north is left on the sheets, so east is up and south is right): the east side holds the designed edge, and the
  south top of bank holds 10' off the fence. A pipe through that strip keeps the connection to the existing outfall.
- Earthwork, rough: cut 31,200 cy; fill 37,300 cy (basin banks 7,500, pad 9,500, high ground 20,300); about 6,000 cy imported.
  Floodplain storage above the NWL and below the BFE: 23,200 cy lost, 24,400 cy gained.

## 2026-11-18: stormwater sheets, architect's markup of AS-2
- Path A is cut straight on the centerline between the two cattle barns (x = 74 in the barnyard grid), hub gate to pad edge,
  about 322 ft. Path B now joins the high ground in the middle of the 4.8 ac paddock to that paddock's corner gate, about 210 ft.
  The gate between the pastures is no longer a path destination.
- Paths and the pad are drawn as the same ground plane as the high ground. Only contours and culverts show them.
- Pad outline is one clean L in the barnyard's grid: the notch west of cattle barn B and the angle north of Pen 5 are gone, and
  the handling yard is on the pad. Pad 1.9 ac (2.3 ac with slopes). One surveyed tree falls on the pad's slope, just east of
  Pen 1.
- Earthwork, rough: cut 31,400 cy; fill 38,400 cy (basin banks 7,500, pad 10,800, high ground 20,100); about 7,100 cy imported.
  Floodplain storage above the NWL and below the BFE: 24,000 cy lost, 24,500 cy gained.

## 2026-11-18: stormwater sheets, architect's second markup of AS-2
- Surveyed trees are drawn over the grading, and the grading runs beneath them (the architect's call, realistic or not). They no
  longer hold rings of high ground in the swale.
- Top of bank turns on rounded corners wherever it meets a path. Narrow swale arms stop short of the path in a rounded end.
- Path A leaves the pad on a gentle ramp: 22.70' to 22.00' over 70 ft (1%), shown by contours running out along the path.
- Culverts run out to the swale invert on both sides: Path A 52 ft, Path B 143 ft, Path C 71 ft, road 99 ft, entry drive 29 ft,
  outfall link 67 ft. A low-flow invert is graded along every swale centerline so the narrow arms reach it.
- Open pasture 20.4 ac: 13.6 ac (67%) swale, 6.8 ac (33%) high ground.
- Earthwork, rough: cut 33,800 cy; fill 36,700 cy (basin banks 5,200, pad 10,800, high ground 20,700); about 2,800 cy imported.
  Floodplain storage above the NWL and below the BFE: 24,500 cy lost, 26,800 cy gained.

## 2026-11-18: stormwater sheets, architect's third markup of AS-2
- The swale arm along the road fence is carried north to Path B, which shortens the Path B culvert from 143 ft to 73 ft.
- The swale bottom is rerouted wide of cattle barn B along the architect's line. At that corner and north of Pen 5 the banks are
  eased and the ground falls evenly from top of bank to the swale bottom. The pad shows one continuous 22' contour.
- All culverts are straight: Path A 52 ft, Path B 73 ft, Path C 71 ft, road 99 ft, entry drive 27 ft, outfall link 65 ft.
- Earthwork, rough: cut 32,900 cy; fill 37,200 cy (basin banks 5,600, pad 10,800, high ground 20,800); about 4,200 cy imported.
  Floodplain storage above the NWL and below the BFE: 24,500 cy lost, 25,900 cy gained. Swale 67%, high ground 33%.

## 2026-11-18: stormwater sheets, north triangle (architect's markup of AS-1)
- Path C now runs on from the triangle hub along the slough-side fence to the gate at the triangle's south tip, about 1,081 ft
  in all, its centerline 20 ft off the fence.
- A small retention pond (about 0.1 ac, 105 ft x 56 ft) collects the north triangle swale. Assumed: NWL 18.50', bottom 14.00'.
- The old road culvert is replaced by the pond's outlet: one straight pipe, about 125 ft, under the road to the bend in the main
  swale. The swale invert at the bend is 18.30', so the outlet has only about 0.2 ft of fall. Civil to confirm.
- Earthwork, rough: cut 32,300 cy; fill 36,900 cy (basin banks 5,500, pad 10,800, high ground 20,600); about 4,600 cy imported.
  Floodplain storage above the water levels and below the BFE: 24,400 cy lost, 25,200 cy gained. Swale 67%, high ground 33%.

## 2026-11-18: stormwater sheets, drafting clean-up
- Contours stay at 1' intervals: the 22.25' line on the Path A ramp is removed, and the ramp reads from the 22' contour running out
  along the path. The pad edge (22.70') and the pond water levels (18.00' and 18.50') are still drawn as edges, not as contours.
- The fence offset label and its dimension tick are off the retention pond. The 10' hold itself is unchanged.
- Pasture gates are drawn at half their earlier line weight on AS-1 and AS-2.

## 2026-11-18: stormwater sheets, contour spacing
- The pad edge line (22.70') is removed. It was not a 1' contour and it broke at Path A. The pad now reads from one continuous 22'
  contour that runs out along the ramp.
- Top of bank is 22.00' all the way around the swales, so every 21' contour runs as a closed line inside it. Swale banks are never
  steeper than 5:1: the 21' line stays at least 4 ft off the 22' line (about 3 ft at the steepest pond banks, which are 4:1).
- Typical swale banks change from 12:1 to 8:1 to hold floodplain storage with the higher top of bank.
- Culverts: Path A 73 ft, Path B 93 ft, Path C 85 ft, pond outlet under the road 125 ft, entry drive 57 ft, outfall link 66 ft.
- Earthwork, rough: cut 31,700 cy; fill 41,200 cy (basin banks 9,900, pad 10,800, high ground 20,500); about 9,600 cy imported.
  Floodplain storage above the water levels and below the BFE: 24,300 cy lost, 24,600 cy gained. Swale 67%, high ground 33%.

## 2026-11-18: stormwater sheets, final figures after the contour spacing pass (supersedes the entry above where they differ)
- Typical swale banks are 7:1. The north triangle pond's assumed water level is 18.40', so the triangle's pasture floor stays above it
  and only the pond and its shelf hold water. The outlet falls about 0.3 ft to the swale invert at the bend.

## 2026-12-01: existing site plan and civil comparison sheets (AS-1E, AS-2E, AS-1C)
- Owner asked for a comparison site plan of the civil engineer's proposed plan, with the individual compensation ponds in each pasture, and for an existing site plan in the same graphic style as AS-1 and AS-2.
- `tools/sheet.html` has three new sheets, exported by `tools/export_sheets.py existingplan existingcampus civil`: **AS-1E** (existing, 1" = 100'), **AS-2E** (existing campus, 1" = 40'), and **AS-1C** (civil Option 3, 1" = 100'). The existing sheets keep the plan style (no aerial) and show only the existing barn and pens, Red House, residence, drive, pond, Cowpen Slough, and trees. AS-0 is unchanged (existing site on the aerial).
- AS-1C is AS-1 as it stood before the stormwater concept, plus the civil engineer's seven "cow ponds" (about 6,600 sf each, one in each paddock except the 4.8 ac one, from the 2026-10-16 narrative exhibit). Pond positions are read off that exhibit, so they are approximate; the 12.4 ac pond sits about 50 ft north of where the exhibit drew it so it lies inside the paddock. The positions are in `source/civil/cow-ponds.js`, local only like the other civil drafts; the sheet prints a warning banner without it.
- The exhibit gives no depths or storage volumes, so AS-1C carries no compensation volume.

## 2026-11-18: meandering low-flow channel, drawn as a separate option
The Ag Ed consultant asked whether the swale basin could wiggle at a 10' to 20' radius to lengthen the run and improve
treatment. The architect asked for it as a new option, with the existing plans left alone.
- `tools/build_meander_option.py` reads `stormwater-concept.js` and writes `drawings/data/stormwater-meander-option.js`.
  `tools/sheet.html` draws it only with `?option=meander`. The base sheets, figures, and 11-18-26 pricing do not change.
- Channel: 6' wide, 1' below normal water (inverts 17.00' main, 17.40' north triangle), 15' design radius. Bends swing 75
  degrees where the floor allows and 60 or 45 degrees where it is narrower. Straight runs at culverts, junctions, and pools.
- Result: about 3,990 ft of channel, 420 ft (12%) longer than a straight channel, with bends on about 1,530 ft. About 910 cy
  of cut. The first estimate of 25% assumed more usable floor than the narrow arms and hold-backs leave.
- Paths A, B, and C and the entry drive culverts would need lower inverts. All values are assumed until civil confirms them.
- Consultant's position: cattle manure in the channel is not a concern, because the cattle do not drink this water and it
  has enough time for treatment before leaving the property. No fencing or buffers are shown along the channel.
## 2026-11-18: meandering channel option, architect's review
Supersedes the figures in the entry above.
- The 3.9 ac paddock's channel now goes around the tree island, at least 29' clear of it.
- The channel follows the midpoint between the banks through the tight swales.
- Wider bends at the two spots the architect named: the 4.8 ac paddock and the floor just east of Path A. Those use a 20' radius,
  with straight legs between bends in the 4.8 ac paddock.
- Result: about 4,320 ft of channel, 620 ft (17%) longer than a straight channel, with bends on about 1,690 ft. About 940 cy of cut.
  The tightest radius is about 10', where bends fall on a curving stretch of the swale.
## 2026-11-18: meandering channel option, 7.8 ac paddock as sketched
Supersedes the figures in the entry above. The branch north of the Path A culvert now follows the architect's sketch: a wide S on
the lower floor, then north through the neck into the upper floor of the 7.8 ac paddock. The alignment is held in `DRAWN` in
`tools/build_meander_option.py`. Result: about 4,590 ft of channel, 770 ft (20%) longer than a straight channel, with about 1,010 cy of cut.

## 2026-12-01: the meandering channel is the proposed stormwater concept
- The owner and architect now treat the meandering low-flow channel as the proposed concept, not an option. The sheets drawn with `?option=meander` drop the word "option": title "Site plan: stormwater concept" and sheets AS-1 and AS-2, as for the base plan. The page title and filenames still say meander.
- Not done: the figures register (`figures.md`), the pricing draft, and the cut quantities were built without the channel (about 1,010 cy more cut). They need updating before the channel is the basis for pricing.
- Figures register rebuilt with the channel: new group "Meandering channel" in `figures.md` (4,590 ft long, 1,010 cy added cut, imported fill 8,500 to 7,490 cy with the spoil reused). The cut and fill rows above it are unchanged.
- New `tools/build_pasture_seasons.py` writes `drawings/data/pasture-seasons.json`, and `figures.md` gets a table of each paddock's open ground split into dry season only, wet season, 100-year storm, and water. It needs shapely and the elevation bands in `stormwater-concept.js`. The wet-season water level is **assumed at 19.00'** (one foot over the normal water level) because the project has no seasonal high water data. Civil must confirm it. Result: 6.6 ac dry season only, 5.0 ac wet season, 7.4 ac 100-year storm, and 1.5 ac water, of 20.4 ac open ground; at 20.00' it would be 8.9, 2.7, 7.3, and 1.5.
- 2026-12-01, owner: the woods are usable pasture, so the pasture-by-season table now counts all paddock ground except the road, the pad's slopes, and the retention pond (44.3 ac, 23.9 ac of it woods). Woods outside the swale keep their existing grade from the survey spots. The wet-season level is now based on the NWS Sarasota-Bradenton normals (49.05 in a year, 29.55 in June to September) and the site soils (Delray and Holopaw, water within about a foot of the surface in the wet season): 19.00' kept, still assumed. About 16 ac of ground has no survey spots within 80 ft, so the totals move a lot at 20.00' (dry season only 26.7 ac). Survey the north triangle.
- 2026-12-01: existing ground where the survey has no spots now comes from the county lidar contours (`DWG/SitePlan_0294004000.dxf`, from the pid-site-plan tool; 1' contours, 2019 lidar, NAVD88; local only), through the new `tools/lidar_ground.py`, instead of the earthwork's median grade of 19.9'. The DXF's contours carry no elevations, so the module registers the DXF's parcel to the site map (3 ft median residual) and recovers the levels from the file order and the survey spots. Against the survey's 930 spots: median -0.1 ft, RMSE 1.0 ft, 72% within 0.75 ft (misses are on the road and canal embankments). Pasture by season now: 7.4 ac dry season only, 26.6 ac wet season, 8.6 ac 100-year storm, 1.7 ac water, of 44.3 ac; at a 20.00' wet-season level the dry-season-only share rises to 10.7 ac, not 26.7. Not changed: the earthwork and flood-storage figures still use the median grade in the north triangle; re-running them on the lidar would change the cut, fill, and import quantities.
- 2026-12-01: earthwork rerun on the lidar. `tools/build_stormwater_concept.py` now reads existing grade from `tools/lidar_ground.py` wherever no survey spot lies within 80 ft (before: a median grade of 19.9'). The rebuild first reproduced the old numbers exactly. Only `earthwork_cy` and `survey_gap` change in `stormwater-concept.js`; the sheets, contours, and channel are the same. Cut 32,200 to 44,700 cy; fill in the banks 9,400 to 7,500; fill in the high ground 20,500 to 14,000; pad fill 10,800 (same); net 8,500 cy to import becomes 12,400 cy of surplus cut (13,410 with the channel's 1,010 cy); flood storage lost 24,300 to 18,100 and gained 25,200 to 33,800. With the lidar moved 0.64 ft down and up: surplus 3,900 to 20,900 cy, cut 39,600 to 50,100. The sign holds either way. A survey of the north triangle would narrow it.
- 2026-12-02: pasture-by-season explorer. `tools/build_pasture_explorer.py` (data from `tools/explorer_data.py`, page `tools/pasture-explorer.html`) writes `exports/pasture-explorer/` (git-ignored): a page with a wet-season water level slider (and a flood level slider, proposed or existing ground, woods in or out) that colours a 10 ft grid of the paddocks and totals acres by paddock. At 19.00' it gives 7.37, 26.84, 8.45, and 1.65 ac (dry season only, wet season, 100-year storm, water), within 0.2 ac of the register. `build_stormwater_concept.py` now also saves the finished surface to `source/site-edits/pasture-surface.npz` for it; the concept data is unchanged.
- 2026-12-02, owner: the retention pond now counts as water (before, only the shelf, the triangle pond, and the channel did; the pond was left out of the ground). Ground is 45.2 ac and water 2.35 ac; dry season only 7.45, wet season 26.75, 100-year storm 8.61 at a 19.00' wet-season level. Added a second view that adds up to 100% in each condition: dry season (water and pasture), wet season (water also takes the dry-season-only ground), and 100-year storm (water takes everything below the BFE). Water and pasture: 2.35 and 42.81 ac dry season, 9.80 and 35.36 ac wet season, 36.55 and 8.61 ac 100-year storm. In `figures.md` and the explorer.
