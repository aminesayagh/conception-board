#!/usr/bin/env python3
"""Convert a .excalidraw file (canvas export, or an older board) into a body the
Excalidraw+ API accepts:  to-plus.py in.excalidraw out.json [--sharp]

Fixes, each one a rejection seen from the API:
- arrow bindings in the old focus/gap format -> fixedPoint (where the arrow end sits
  on the shape's box, 0..1) + mode "orbit"; a binding to a missing shape is dropped
- shapes listing an arrow that no longer binds to them -> reference removed
- missing `files` -> {};  arrows/lines without width/height -> computed from points
- --sharp: square corners on rectangles/diamonds (the local canvas forces rounded ones)
"""
import json, sys

src, dst = sys.argv[1], sys.argv[2]
sharp = "--sharp" in sys.argv[3:]
d = json.load(open(src))
els = d["elements"]
by = {e["id"]: e for e in els}

for e in els:
    if e.get("width") is None or e.get("height") is None:
        pts = e.get("points") or [[0, 0]]
        e["width"] = max(p[0] for p in pts) - min(p[0] for p in pts)
        e["height"] = max(p[1] for p in pts) - min(p[1] for p in pts)
    if sharp and e["type"] in ("rectangle", "diamond"):
        e["roundness"] = None
    pts = e.get("points") or []
    for key, end in (("startBinding", 0), ("endBinding", -1)):
        b = e.get(key)
        if not b or (b.get("fixedPoint") and b.get("mode") in ("inside", "orbit", "skip")):
            continue
        t = by.get(b.get("elementId"))
        if not t or not pts or not t.get("width") or not t.get("height"):
            e[key] = None
            continue
        px, py = e["x"] + pts[end][0], e["y"] + pts[end][1]
        clamp = lambda v: min(1.0, max(0.0, v))
        e[key] = {"elementId": t["id"], "mode": "orbit",
                  "fixedPoint": [clamp((px - t["x"]) / t["width"]), clamp((py - t["y"]) / t["height"])]}

for e in els:
    if e.get("boundElements"):
        keep = [r for r in e["boundElements"] if r.get("type") != "arrow" or any(
            ((by.get(r["id"]) or {}).get(k) or {}).get("elementId") == e["id"] for k in ("startBinding", "endBinding"))]
        e["boundElements"] = keep or None

d["files"] = d.get("files") or {}
json.dump(d, open(dst, "w"))
