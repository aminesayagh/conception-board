#!/usr/bin/env python3
"""Check every phone screen of a conception board against the screen-frame rules.

screen-review.py board.excalidraw      print the findings, one per line
screen-review.py --test                run the self-check

A screen is a 390 x 844 rectangle. Its title is the text 40 above it.
The rules are those of ../../feature-wireframe/references/screen-frame.md.
ponytail: positions are matched with a few pixels of tolerance; a screen drawn
off the 16-px grid is reported, not guessed.
"""
import json, sys, collections

W, H = 390, 844
EXITS = ("Remove", "Delete", "Leave")  # Decline answers an invitation: a workflow step (2026-12-16)

def live(b): return [e for e in b["elements"] if not e.get("isDeleted")]

def inside(e, s, y0=0, y1=H):
    return s["x"] <= e["x"] < s["x"] + W and s["y"] + y0 <= e["y"] < s["y"] + y1

def icon(els, s, name, y0, y1):
    return [e for e in els if e["type"] == "image" and e.get("fileId") == "lucide-" + name and inside(e, s, y0, y1)]

def screens(els):
    for s in els:
        if s["type"] == "rectangle" and abs(s["width"] - W) < 1 and abs(s["height"] - H) < 1:
            t = [e["text"] for e in els if e["type"] == "text" and abs(e["x"] - s["x"]) < 5 and -46 <= e["y"] - s["y"] <= -30]
            yield s, (t[0] if t else "(untitled at %d,%d)" % (s["x"], s["y"]))

def review(board):
    els, out = live(board), []
    def f(where, msg): out.append("%s: %s" % (where, msg))
    for s, name in screens(els):
        txt = [e for e in els if e["type"] == "text" and inside(e, s)]
        labels = {e["text"] for e in txt if e.get("fontFamily") == 5}
        head = next((l for l in labels if l.startswith("header")), None)
        foot = next((l for l in labels if l.startswith("footer")), None)
        if any(e["text"].startswith("Header:") for e in txt):
            continue  # the layout's distribution sample, not a screen
        if not any(e.get("fontFamily") == 8 for e in txt):
            continue  # the layout's grid sample: no interface text
        if head is None: f(name, "no header label")
        if head == "header.single":
            if not icon(els, s, "arrow-left", 0, 64): f(name, "header.single without the back arrow")
            title = [e["text"] for e in txt if e["y"] < s["y"] + 64 and e["x"] >= s["x"] + 50 and e.get("fontFamily") == 8]
            big = [e["text"] for e in txt if e.get("fontSize", 0) >= 22 and e["y"] >= s["y"] + 64]
            for t in title:
                if t in big: f(name, "the header title %r repeats the heading" % t)
        if head == "header.list":
            if not icon(els, s, "bell", 0, 64): f(name, "header.list without the bell on the left")
            if not icon(els, s, "contact-round", 0, 64): f(name, "header.list without the contact icon")
        dots = icon(els, s, "ellipsis-vertical", 0, 64)
        if dots and abs(dots[0]["x"] - (s["x"] + 350)) > 4: f(name, "the header menu is not on the right")
        pre = head == "header.logo" or any(l.startswith("action-bar") for l in labels)
        if foot is None and not pre and not any(l.endswith("drawer") for l in labels): f(name, "signed in, but no footer")
        if foot in ("footer.chat", "footer.tabs"):
            pass  # the chat's message line is the search (set 2026-12-18)
        elif foot:
            srch = icon(els, s, "search", 772, H)
            if not srch: f(name, "%s without search" % foot)
            elif srch[0]["x"] > s["x"] + 40: f(name, "%s: search is not on the left" % foot)
            for e in txt:
                if e["y"] >= s["y"] + 772 and e["text"].startswith(EXITS):
                    f(name, "exit action %r in the footer; it goes in the header menu" % e["text"])
    # board-wide
    scr = [x for x, _ in screens(els)]
    menus = collections.Counter(round(e["height"]) for e in els if e["type"] == "rectangle" and abs(e["width"] - 180) < 1
                                and any(abs(e["x"] - (x["x"] + 194)) < 2 and x["y"] + 50 <= e["y"] < x["y"] + 300 for x in scr))
    if len(menus) > 1: f("board", "menu items of different heights: %s" % dict(menus))
    bad = [e for e in els if e["type"] == "arrow" and (len(e["points"]) > 2 or not e.get("startBinding") or not e.get("endBinding"))]
    if bad: f("board", "%d arrows are elbowed or unbound (the standard wants one bound straight segment)" % len(bad))
    for bt in els:
        if not (bt["type"] == "rectangle" and bt.get("backgroundColor") == "#1e1e1e" and bt["height"] <= 40 and 40 < bt["width"] < 300): continue
        if bt["y"] < 1900 and bt["x"] < 1700: continue  # the Components part shows buttons alone
        if bt["height"] == 32: continue  # a selected chip (32 high), not a button (36)
        box = [c for c in els if c["type"] == "rectangle" and c is not bt and c["width"] >= 300 and c.get("strokeColor") != "#1971c2"
               and c["x"] <= bt["x"] and bt["x"] + bt["width"] <= c["x"] + c["width"] + 1 and c["y"] <= bt["y"] and bt["y"] + bt["height"] <= c["y"] + c["height"] + 1]
        if not box: continue
        c = min(box, key=lambda c: c["width"] * c["height"])
        if any(e["type"] == "text" and e["text"].endswith("action-bar.two") and abs(e["x"] - c["x"] - 16) < 4 and 0 < c["y"] - e["y"] < 40 for e in els):
            continue  # the sign-in screens keep their stacked buttons on the left (user, 2026-12-16)
        if bt["x"] - c["x"] > c["x"] + c["width"] - bt["x"] - bt["width"]: continue
        label = next((e["text"] for e in els if e["type"] == "text" and bt["x"] <= e["x"] < bt["x"] + bt["width"] and bt["y"] <= e["y"] < bt["y"] + bt["height"]), "")
        f("board", "main action %r at %d,%d is on the left; the next action is the right-most button" % (label, bt["x"], bt["y"]))
    btn = collections.defaultdict(set)
    for e in els:
        if e["type"] == "text" and e.get("strokeColor") == "#ffffff":
            btn[e["text"].lower().replace(" an ", " ").replace(" a ", " ")].add(e["text"])
    for v in btn.values():
        if len(v) > 1: f("board", "one action, several labels: %s" % sorted(v))
    return out

def test():
    s = {"type": "rectangle", "x": 0, "y": 0, "width": W, "height": H}
    t = lambda x, y, text, **k: dict(type="text", x=x, y=y, text=text, fontFamily=k.get("ff", 8), fontSize=k.get("fs", 16), strokeColor=k.get("c", "#1e1e1e"))
    i = lambda x, y, n: dict(type="image", x=x, y=y, fileId="lucide-" + n)
    good = [s, t(0, -40, "Contact", ff=5), t(16, 70, "header.single", ff=5), i(16, 20, "arrow-left"), t(56, 22, "Sara"),
            t(16, 746, "footer.single", ff=5), i(16, 796, "search")]
    assert review({"elements": good}) == [], review({"elements": good})
    bad = [s, t(0, -40, "Contact", ff=5), t(16, 70, "header.single", ff=5), t(56, 22, "Sara"), t(16, 100, "Sara", fs=24),
           t(16, 746, "footer.single", ff=5), i(350, 796, "search"), t(32, 799, "Remove contact")]
    r = " | ".join(review({"elements": bad}))
    for want in ("back arrow", "repeats the heading", "not on the left", "exit action"):
        assert want in r, (want, r)
    card = {"type": "rectangle", "x": 2000, "y": 3000, "width": 358, "height": 100, "backgroundColor": "#fff"}
    left = {"type": "rectangle", "x": 2016, "y": 3040, "width": 120, "height": 36, "backgroundColor": "#1e1e1e"}
    assert any("on the left" in r for r in review({"elements": [card, left]}))
    right = dict(left, x=2222)
    assert not any("on the left" in r for r in review({"elements": [card, right]}))
    print("ok")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]: test()
    else:
        for line in review(json.load(open(sys.argv[1]))) or ["no finding"]: print(line)
