#!/usr/bin/env python3
"""Render one part of a board to PNG, whole elements only (nothing cut at the edge), in the app's z-order.

  render.py SCENE OUT.png --demo D17[,D18,...]   demo screens by number, side by side, with their number line
  render.py SCENE OUT.png --row "2.7 · Add"      a demo row; long rows split into OUT-1.png, OUT-2.png... (8 screens each)
  render.py SCENE OUT.png --box "Intro"          a feature box, by its title with or without its number
  render.py SCENE OUT.png --area x,y,w,h         every element touching that area

Uses the local renderer (npx -y mcp-excalidraw-server render). Prints the files written."""
import json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from scene import load, live, box, is_phone

PER_ROW_PART = 8


def _render(d, els, out):
    tmp = tempfile.mktemp(suffix='.excalidraw')
    json.dump(dict(d, elements=sorted(els, key=lambda e: e.get('index') or '')), open(tmp, 'w'))
    r = subprocess.run(['npx', '-y', 'mcp-excalidraw-server', 'render', tmp, '--out', out], capture_output=True, text=True)
    os.unlink(tmp)
    if r.returncode or not os.path.exists(out):
        sys.exit('render failed: ' + (r.stderr or r.stdout)[-400:])
    print(out)


def touching(els, area):
    # Edges count: a flat arrow (height 0) touches the area too, unlike overlap() in layout_check.
    def meets(a, b):
        return min(a[2], b[2]) >= max(a[0], b[0]) and min(a[3], b[3]) >= max(a[1], b[1])
    return [e for e in els if meets(box(e), area)]


def demo_screens(els):
    """{'D17': (number line, frame)} for the demo section."""
    out = {}
    lines = [e for e in els if e['type'] == 'text' and re.match(r'^D\d+\b', e.get('text', ''))]
    frames = [e for e in els if is_phone(e)]
    for t in lines:
        f = next((f for f in frames if abs(f['x'] - t['x']) < 4 and 0 < f['y'] - t['y'] < 50), None)
        if f:
            out[t['text'].split(' ')[0]] = (t, f)
    return out


def screen_area(t, f):
    return f['x'] - 2, t['y'] - 2, f['x'] + f['width'] + 2, f['y'] + f['height'] + 2


def main(a):
    d = load(a[0]); out = a[1]
    els = live(d['elements'])
    if '--demo' in a:
        scr = demo_screens(els)
        nums = a[a.index('--demo') + 1].split(',')
        missing = [n for n in nums if n not in scr]
        if missing:
            sys.exit('no demo screen %s' % missing)
        laid, x = [], 0
        for n in nums:  # side by side, in the order asked
            t, f = scr[n]
            area = screen_area(t, f)
            dx, dy = x - area[0], -area[1]
            for e in touching(els, area):
                laid.append(dict(e, x=e['x'] + dx, y=e['y'] + dy))
            x += area[2] - area[0] + 80
        _render(d, laid, out)
    elif '--row' in a:
        title = a[a.index('--row') + 1]
        t = next((e for e in els if e['type'] == 'text' and e.get('text') == title and (e.get('customData') or {}).get('boardDemo')), None)
        if not t:
            sys.exit('no demo row titled %r' % title)
        row = sorted((v for v in demo_screens(els).values() if 0 < v[1]['y'] - t['y'] < 300), key=lambda v: v[1]['x'])
        parts = [row[i:i + PER_ROW_PART] for i in range(0, len(row), PER_ROW_PART)]
        stem, ext = os.path.splitext(out)
        for k, part in enumerate(parts, 1):
            x1 = part[0][1]['x'] - 2; x2 = part[-1][1]['x'] + 392
            y1 = t['y'] - 2 if k == 1 else part[0][0]['y'] - 2
            name = out if len(parts) == 1 else '%s-%d%s' % (stem, k, ext)
            _render(d, touching(els, (x1, y1, x2, max(f['y'] + f['height'] for _, f in part) + 2)), name)
    elif '--box' in a:
        name = a[a.index('--box') + 1]
        titles = [e for e in els if e['type'] == 'text' and e.get('fontSize') == 36
                  and re.sub(r'^\d+(\.\d+)* · ', '', e.get('text', '')) in (name, re.sub(r'^\d+(\.\d+)* · ', '', name))]
        b = next((r for t in titles for r in els if r['type'] == 'rectangle' and r.get('strokeStyle') == 'dashed'
                  and abs(t['x'] - r['x'] - 40) < 5 and abs(t['y'] - r['y'] - 30) < 5), None)
        if not b:
            sys.exit('no box titled %r' % name)
        _render(d, touching(els, box(b)), out)
    elif '--area' in a:
        x, y, w, h = map(float, a[a.index('--area') + 1].split(','))
        _render(d, touching(els, (x, y, x + w, y + h)), out)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
