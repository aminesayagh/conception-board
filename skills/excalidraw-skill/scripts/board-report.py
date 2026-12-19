#!/usr/bin/env python3
"""Report on a .excalidraw board: labels, colors, texts by frame.

board-report.py board.excalidraw [--frame NAME]             print the report
board-report.py board.excalidraw --strip-labels out.excalidraw   copy without reference labels
board-report.py --test

A label is a hand-drawn text (fontFamily 5), 60% opacity, in a color.
ponytail: labels drawn another way are not seen; they show under "Colored, not a label".
"""
import json, sys, collections

def gray(c):
    if not c or c == "transparent": return True
    h = c.lstrip("#")
    if len(h) == 3: h = "".join(x * 2 for x in h)
    try: r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError: return False
    return max(r, g, b) - min(r, g, b) <= 16  # Excalidraw grays (#868e96) are slightly blue

def family(c):
    h = c.lstrip("#")
    if len(h) == 3: h = "".join(x * 2 for x in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if b > r and b >= g: return "component (blue)"
    if g > r and g > b: return "archetype (green)"
    if r >= g > b: return "widget (orange)"
    return "other color"

def live(board): return [e for e in board["elements"] if not e.get("isDeleted")]

def is_label(e):
    return (e["type"] == "text" and e.get("fontFamily") == 5
            and e.get("opacity") == 60 and not gray(e.get("strokeColor")))

def report(board, frame=None):
    els = live(board)
    names = {e["id"]: e.get("name") or "(unnamed frame)" for e in els if e["type"] in ("frame", "magicframe")}
    if frame:
        if frame not in names.values(): raise SystemExit(f"no frame named {frame!r}; frames: {sorted(names.values())}")
        ids = {i for i, n in names.items() if n == frame}
        els = [e for e in els if e.get("frameId") in ids]
    labels, texts, colored = collections.defaultdict(collections.Counter), collections.defaultdict(list), []
    for e in els:
        if is_label(e): labels[family(e["strokeColor"])][e["text"].strip()] += 1; continue
        for k in ("strokeColor", "backgroundColor"):
            if not gray(e.get(k)): colored.append((e["type"], e.get(k), (e.get("text") or "")[:40]))
        if e["type"] == "text": texts[names.get(e.get("frameId"), "(no frame)")].append((e.get("fontFamily"), e["text"]))
    return labels, texts, colored

def main(a):
    board = json.load(open(a[0]))
    if "--strip-labels" in a:
        out = a[a.index("--strip-labels") + 1]; n = len(board["elements"])
        board["elements"] = [e for e in board["elements"] if not is_label(e)]
        json.dump(board, open(out, "w")); print(f"removed {n - len(board['elements'])} labels -> {out}"); return
    labels, texts, colored = report(board, a[a.index("--frame") + 1] if "--frame" in a else None)
    print("# Labels")
    for f, c in sorted(labels.items()):
        print(f); [print(f"  {t}" + (f"  x{n}" if n > 1 else "")) for t, n in sorted(c.items())]
    print("# Colored, not a label")
    for (t, col, x), n in collections.Counter(colored).most_common(): print(f"  {t} {col} {x!r} x{n}")
    print("# Texts by frame (font 5 hand-drawn, 8 Comic Shanns)")
    for f, l in texts.items():
        print(f"{f}: {len(l)} texts, fonts {dict(collections.Counter(x for x, _ in l))}")
        for font, t in l: print(f"  [{font}] " + " / ".join(t.split("\n")))

def test():
    L = lambda **k: dict({"id": "a", "type": "text", "text": "button.primary", "fontFamily": 5, "opacity": 60, "strokeColor": "#1971c2"}, **k)
    b = {"elements": [L(), L(text="card.open", strokeColor="#f08c00"), L(text="header", strokeColor="#2f9e44"),
                      L(text="x", opacity=100), L(text="gone", isDeleted=True), L(text="plain", strokeColor="#1e1e1e", opacity=100)]}
    labels, texts, colored = report(b)
    assert {k: list(v) for k, v in labels.items()} == {"component (blue)": ["button.primary"], "widget (orange)": ["card.open"], "archetype (green)": ["header"]}
    assert colored == [("text", "#1971c2", "x")] and [t for _, t in texts["(no frame)"]] == ["x", "plain"]
    assert gray("#1e1e1e") and gray("#868e96") and gray("transparent") and not gray("#1971c2")
    print("ok")

test() if sys.argv[1:] == ["--test"] else main(sys.argv[1:]) if sys.argv[1:] else print(__doc__)
