# Site plan status

As of 2026-11-18. Values are in `figures.md`.

## What the plan shows today

Sheets AS-1 (overall, 1" = 100') and AS-2 (campus, 1" = 40') carry the owner's stormwater direction at Level 3.

- The working barnyard sits on one raised pad at BFE + 1'.
- The retention pond opens into an expanded slough-bed swale, which works as the pond's littoral shelf.
- The north triangle has its own swale and small retention pond, which discharges under the road to the bend in the main swale.
- Paths A, B, and C stay on high ground and cross the swale centerlines on culverts.

## Proposed: meandering low-flow channel

The proposed stormwater concept adds a wet channel to the swale floor (owner and architect, 2026-12-01). The sheets print with `?option=meander`, as AS-1 and AS-2. The figures register and the 11-18-26 pricing were built without the channel and do not yet include it.

| Item | As drawn (concept level) |
|---|---|
| Channel | 6' wide, 1' below normal water, about 4,590 ft long |
| Bends | 15' design radius, 20' in the 4.8 ac paddock, about 10' at the tightest, on about 1,870 ft of the run |
| Added length | About 770 ft, 20% longer than a straight channel |
| Added excavation | About 1,010 cy |
| Routing | Midway between the banks in tight swales, at least 29' clear of the tree island in the 3.9 ac paddock, and as sketched by the architect through the 7.8 ac paddock |
| Culverts set lower | Paths A, B, and C, and the entry drive |

The Ag Ed consultant advised that cattle manure in the channel is not a concern, because the cattle do not drink this water and it has enough time for treatment before leaving the property. The sheets therefore show no fencing or buffers along the channel.

## Not yet updated for this plan

| Item | Where | Note |
|---|---|---|
| Pasture capacity | `slides/data/pasture-capacity.js` | The worksheet predates the swales |
| Paddock acreage tags | Sheets AS-1 and AS-2 | They still show fenced acres |
| Study plan CAD | Project folder, `DWG/Clark Farm Study Plan.dwg` | Predates the stormwater direction |
| Deck, fact sheet, and 3D model | `slides/`, `factsheet/`, `massing/` | Still show the earlier plan |

## Open items

### For civil

1. Confirm every figure marked `assumed` in `figures.md`: water levels, the shelf, pond bottoms, and bank slopes.
2. Check drainage on the nearly flat swale floors.
3. Check the north triangle pond's outlet, which has very little fall to the swale invert.
4. Size the culverts. The sheets show their length and location only.
5. Replace the rough cut, fill, and floodplain storage figures with a design calculation.
6. Survey the north triangle interior. It has no spot elevations, so the county lidar stands in for it (stated accuracy 0.64 ft). A 0.64 ft error there moves the surplus cut between about 3,900 and 20,900 cy.
7. Review the 22.00' top of bank beside the woods, which sits above existing grade there and drives much of the fill.

### For the owner and the architect

1. Accept the swale share as drawn, or direct a change. The target was 70% swale and 30% high ground.
2. Accept three paths. The direction was one or two.
3. Accept the woods edge trimmed for the swale.
4. Review the paddocks that keep the least high ground. See the last table in `figures.md`.
5. Decide whether the north triangle can still serve as the silvopasture demonstration area.
6. Decide where the surplus cut goes (about 12,400 cy, or about 13,400 cy with the channel): placed on site or hauled off.

## Latest deliverables

- `exports/site-plan-AS-1.pdf` and `exports/site-plan-AS-2.pdf` (git-ignored)
- With the channel (proposed): `exports/site-plan-AS-1-option-meander.pdf` and `exports/site-plan-AS-2-option-meander.pdf` (git-ignored). They carry the sheet numbers AS-1 and AS-2.
- Pricing program and cover memo dated 11-18-26, in the project folder's `Task 2 - Program and Site Analysis` (local only)
- `tools/review.html`: both sheets on screen, with zoom and pan
