"""Arrange a conception board into columns, with a Start here column (legend + linked table of contents).

usage: organize.py SCENE PLAN OUT [--canvas NOW --last LAST]

  SCENE   the board to arrange (.excalidraw): the live board, or a preview built on it
  PLAN    plan.json (see ../assets/plan.example.json)
  OUT     the arranged scene; OUT.moved.json lists the ids of SCENE elements that changed (to PATCH)
  --canvas/--last  the local canvas as exported now, and the scene last loaded into it: whatever the
          user drew in between (in NOW, not in LAST) is kept as drawn.

Boxes are the dashed gray rectangles (>= 1500 x 500) with a 36 px title 40 px in and 30 px down.
Everything this script draws carries customData.boardOrganize, so a re-run replaces it instead of piling up.
Elements tagged customData.boardDemo (the board-demo section) pass through untouched.
"""
import json, random, re, string, sys, time

NOW = int(time.time() * 1000)
BLACK, GRAY, BORDER, BLUE, ORANGE, GREEN = '#1e1e1e', '#868e96', '#868e96', '#1971c2', '#f08c00', '#2f9e44'
TAG = {'boardOrganize': True}
ELS = []
OLD = {}  # what a past run drew, by (type, text): reused, so a re-run keeps the same ids
PER = {(16, 5): 8.6, (16, 8): 9.6, (22, 5): 11.8, (28, 5): 15, (36, 5): 19, (72, 5): 38}  # px per character


def tw(s, size, fam):
    return round(max(len(l) for l in s.split('\n')) * PER[(size, fam)], 1)


def base(t, x, y, w, h, **kw):
    e = dict(id=''.join(random.choice(string.ascii_letters + string.digits) for _ in range(21)), type=t, x=x, y=y,
             width=w, height=h, strokeColor=BLACK, backgroundColor='transparent', fillStyle='solid', strokeWidth=1,
             strokeStyle='solid', roundness=None, roughness=0, opacity=100, angle=0, seed=random.randint(1, 2**31 - 1),
             version=1, versionNonce=random.randint(1, 2**31 - 1), index='k%011d' % len(ELS), isDeleted=False,
             groupIds=[], frameId=None, boundElements=None, updated=NOW, link=None, locked=False, customData=TAG)
    e.update(kw)
    prev = OLD.get((t, kw.get('text')))
    if prev:
        p = prev.pop(0)
        same = {k: e[k] for k in e if k not in ('id', 'seed', 'version', 'versionNonce', 'updated')} == \
               {k: p.get(k) for k in e if k not in ('id', 'seed', 'version', 'versionNonce', 'updated')}
        e.update(id=p['id'], seed=p.get('seed', e['seed']))
        if same:  # unchanged: keep it exactly as it was
            e.update(version=p.get('version', 1), versionNonce=p.get('versionNonce'), updated=p.get('updated'))
    ELS.append(e)
    return e


def rect(x, y, w, h):
    return base('rectangle', x, y, w, h, strokeColor=BORDER, strokeStyle='dashed')


def text(x, y, s, size, fam=5, color=BLACK, opacity=100):
    return base('text', x, y, tw(s, size, fam), round(size * 1.25 * len(s.split('\n'))), strokeColor=color,
                opacity=opacity, fontSize=size, fontFamily=fam, text=s, originalText=s, textAlign='left',
                verticalAlign='top', containerId=None, autoResize=True, lineHeight=1.25)


def organize(scene, plan, keep=()):
    cd = lambda e: e.get('customData') or {}
    demo = [e for e in scene['elements'] if not e.get('isDeleted') and cd(e).get('boardDemo')]  # board-demo's: untouched
    for e in sorted((e for e in scene['elements'] if not e.get('isDeleted') and cd(e).get('boardOrganize')),
                    key=lambda e: e.get('index') or ''):
        OLD.setdefault((e['type'], e.get('text')), []).append(e)
    els = [e for e in scene['elements'] if not e.get('isDeleted') and not cd(e).get('boardOrganize') and not cd(e).get('boardDemo')]
    texts = [t for t in els if t['type'] == 'text' and t.get('fontSize') == 36]
    boxes, name = [], {}
    for b in els:
        if b['type'] == 'rectangle' and b.get('strokeStyle') == 'dashed' and b.get('strokeColor') == BORDER \
                and b['width'] >= 1500 and b['height'] >= 500:
            t = next((t for t in texts if abs(t['x'] - b['x'] - 40) < 5 and abs(t['y'] - b['y'] - 30) < 5), None)
            if t:
                boxes.append(b)
                name[b['id']] = (re.sub(r'^\d+(\.\d+)* · ', '', t['text']), t)  # a past run's number is not the name
    by_name = {n: k for k, (n, _) in name.items()}
    planned = [n for c in plan['columns'] for n, _ in c['items']]
    missing = [n for n in planned if n not in by_name]
    left_out = [n for n in by_name if n not in planned]
    if missing or left_out:
        sys.exit('plan and board differ: not on the board %s, not in the plan %s' % (missing, left_out))

    groups = {b['id']: [] for b in boxes}
    loose = []  # taller than any box (the user's dividers): stays where it is
    for e in els:  # each element goes to the smallest box holding its centre, else the nearest box at its height
        cx, cy = e['x'] + e.get('width', 0) / 2, e['y'] + e.get('height', 0) / 2
        inside = [b for b in boxes if b['x'] <= cx <= b['x'] + b['width'] and b['y'] <= cy <= b['y'] + b['height']]
        if inside:
            groups[min(inside, key=lambda b: b['width'] * b['height'])['id']].append(e)
            continue
        h = max(e.get('height', 0), 0)
        fits = [b for b in boxes if h <= b['height']]  # taller than the box: a divider across the board, not its content
        band = [b for b in fits if b['y'] <= cy <= b['y'] + b['height']]
        if not fits:
            loose.append(e)
            continue
        k = min(band or fits, key=lambda b: min(abs(cx - b['x']), abs(cx - b['x'] - b['width']))
                + (0 if band else abs(cy - b['y'])))['id']
        groups[k].append(e)

    changed = set()
    for b in boxes:  # a box covers its content; boxes named in "fit" shrink to it
        content = [e for e in groups[b['id']] if e is not b]
        right = max(e['x'] + max(e.get('width', 0), 0) for e in content) + 40
        bottom = max(e['y'] + max(e.get('height', 0), 0) for e in content) + 40
        w = right - b['x'] + 80 if name[b['id']][0] in plan.get('fit', []) else max(b['width'], right - b['x'])
        h = max(b['height'], bottom - b['y'])
        if (round(w), round(h)) != (round(b['width']), round(b['height'])):
            b['width'], b['height'] = round(w), round(h); changed.add(b['id'])

    GAP, TOP, VGAP, W0 = 800, 400, 160, 2000
    x = W0 + GAP
    for col in plan['columns']:
        text(x, 40, col['title'], 72); text(x, 150, col['subtitle'], 28, 5, GRAY)
        y, wmax = TOP, 0
        for n, num in col['items']:
            k = by_name[n]
            b = next(e for e in boxes if e['id'] == k)
            dx, dy = x - b['x'], y - b['y']
            if dx or dy:
                for e in groups[k]:
                    e['x'] += dx; e['y'] += dy; changed.add(e['id'])
            t = name[k][1]
            label = (num + ' · ' if num else '') + n
            if t['text'] != label:
                t['text'] = t['originalText'] = label; t['width'] = tw(label, 36, 5); changed.add(t['id'])
            y += b['height'] + VGAP
            wmax = max(wmax, b['width'])
        x += wmax + GAP

    # column 0: Start here
    text(0, 40, '0 · Start here', 72); text(0, 150, 'Read this first.', 28, 5, GRAY)
    y = TOP
    legend = plan.get('legend', [
        ['header.list', 16, 5, GREEN, 50, 'Green: the archetype of a page frame (its header, its footer)'],
        ['W41.1 · intro-card.planned', 16, 5, ORANGE, 50, 'Orange: one state of a widget, with its id'],
        ['W41 · intro-card · UC-102', 16, 5, BLUE, 100, 'Blue: a box holding every state of one widget; a blue arrow links a screen to it'],
        ['the email shows only the first time', 16, 5, GRAY, 100, 'Gray handwriting: a note for the team, never interface text'],
        ['Accept intro', 16, 8, BLACK, 100, 'Typewriter text: the real interface text']])
    text(40, y + 30, 'How to read the board', 36)
    yy = y + 120
    for s, size, fam, col, op, expl in legend:
        text(80, yy, s, size, fam, col, op); text(720, yy - 4, expl, 22); yy += 80
    text(80, yy + 20, 'Ids: S screen · W widget · C component · L layout pattern · UC use case.\n'
                      'An id never changes and is never reused.', 22)
    rect(0, y, W0, yy + 120 - y)
    y = yy + 120 + VGAP
    text(40, y + 30, 'Table of contents', 36)
    yy = y + 120
    for col in plan['columns']:
        text(80, yy, col['title'], 28); yy += 56
        for n, num in col['items']:
            e = text(120, yy, (num + ' · ' if num else '') + n, 22, 5, BLUE)
            e['link'] = plan.get('local_url', 'http://localhost:3000/') + '?element=' + by_name[n]  # zooms to the box; publish.py rewrites it
            yy += 40
        yy += 30
    text(80, yy, 'Click a line to jump to its box. Read the columns from left to right, each one from top to bottom.',
         22, 5, GRAY)
    rect(0, y, W0, yy + 80 - y)

    out = dict(scene)
    out['elements'] = els + ELS + list(keep) + demo
    return out, sorted(changed), {n: by_name[n] for n in planned}


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    scene, plan = json.load(open(a[0])), json.load(open(a[1]))
    keep = []
    if '--canvas' in a:
        now = json.load(open(a[a.index('--canvas') + 1]))['elements']
        last = {e['id'] for e in json.load(open(a[a.index('--last') + 1]))['elements']}
        try:  # what an earlier run kept is still the user's
            before = set(json.load(open(a[a.index('--last') + 1] + '.moved.json'))['kept_user_elements'])
        except (OSError, KeyError, ValueError):
            before = set()
        keep = [e for e in now if (e['id'] not in last or e['id'] in before) and not e.get('isDeleted')
                and not (e.get('customData') or {}).get('boardOrganize') and not (e.get('customData') or {}).get('boardDemo')]
    out, changed, ids = organize(scene, plan, keep)
    json.dump(out, open(a[2], 'w'))
    json.dump({'changed': changed, 'boxes': ids, 'kept_user_elements': [e['id'] for e in keep]},
              open(a[2] + '.moved.json', 'w'), indent=1)
    print('boxes %d · changed %d · drawn %d · kept from the canvas %d' % (len(ids), len(changed), len(ELS), len(keep)))
