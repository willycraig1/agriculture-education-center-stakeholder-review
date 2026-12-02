"""Build the pasture-by-season explorer: exports/pasture-explorer/index.html and explorer-data.json (git-ignored).

A page with a wet-season water level slider that colours each paddock's ground by season and totals the acres live. The data comes from
tools/explorer_data.py. Open it from a local server, since the page fetches its data:
    cd exports/pasture-explorer && python -m http.server 8920
Needs shapely, numpy, scipy, ezdxf (lidar).  Run after build_stormwater_concept.py (it saves the finished surface) and build_meander_option.py.
"""
import base64, json, os, shutil, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import explorer_data

d = explorer_data.build()
b = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode("ascii")
out = {k: d[k] for k in ("x0", "y0", "step", "nx", "ny", "cell_ac", "ft", "paddocks", "basins", "bfe", "nwl", "pad_el", "lidar")}
out.update({"pd": b(d["pd"].astype(np.uint8)), "flags": b(d["flags"].astype(np.uint8)), "z": b(d["z"].astype("<i2")), "ze": b(d["ze"].astype("<i2"))})
dest = os.path.join(ROOT, "exports", "pasture-explorer")
os.makedirs(dest, exist_ok=True)
json.dump(out, open(os.path.join(dest, "explorer-data.json"), "w"), separators=(",", ":"))
shutil.copyfile(os.path.join(HERE, "pasture-explorer.html"), os.path.join(dest, "index.html"))
print("wrote", dest, round(os.path.getsize(os.path.join(dest, "explorer-data.json")) / 1e3), "KB data |", d["nx"], "x", d["ny"], "cells")
