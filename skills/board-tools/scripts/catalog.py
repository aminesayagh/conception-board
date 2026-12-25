#!/usr/bin/env python3
"""Read every widget state drawn on a board into a catalog, so other tools reuse the drawing
instead of retyping it.   catalog.py SCENE OUT.json [--used USED.json]

A state is an orange label "W53.1 · request-card.intro" just outside its card (under it, or above).
For each state: its widget title (blue), the card's box, its texts top to bottom, its clickables
(primary buttons, secondary buttons, underlined links) and its element ids.
--used: a demo report (OUT.demo.json); prints the states the demo never shows.

Library: states(els) -> {id: entry};  clone(entry, by_id, x, y, repl) -> (new elements, {label: [els]})"""
import copy, json, os, random, re, string, sys
sys.path.insert(0, os.path.dirname(__file__))
from scene import load, live, box, inside, is_phone

STATE = re.compile(r'^(W\d+\.\d+)\s*·\s*(.+)$')
WIDGET = re.compile(r'^(W\d+)\s*·\s*(.+)$')
BLACK = '#1e1e1e'


ICONS = {'lucide-arrow-left': 'back', 'lucide-ellipsis-vertical': '⋮', 'lucide-search': 'search', 'lucide-bell': 'bell',
         'lucide-contact-round': 'contact', 'lucide-plus-white': '+', 'lucide-arrow-up-white': 'send', 'lucide-x': 'close',
         'lucide-chevron-down': 'fold'}
GRAYS = {'#868e96', '#adb5bd', '#ced4da'}


def clickables(els):
    """What a person can tap in a drawing: {label: [elements]}. Buttons (a box of 48 px or less holding one
    text: filled black, outlined black, or an option with no field label above it), underlined links, the
    plain secondary button left of a black one, list rows (a wide box with an avatar), tabs (by their label), and icons."""
    texts = [e for e in els if e['type'] == 'text']
    rects = [e for e in els if e['type'] == 'rectangle']
    out, taken = {}, set()

    def put(k, v):
        if any(e['id'] in taken for e in v if e['type'] == 'text'):
            return
        taken.update(e['id'] for e in v)
        n, key = 2, k
        while key in out:
            key = '%s#%d' % (k, n); n += 1
        out[key] = v
    dark = []
    for r in rects:
        if not (34 < r['height'] <= 48) or r['width'] < 40:  # 32-ish boxes are chips, a choice not a way
            continue
        inn = [t for t in texts if inside(box(t), box(r), 2)]
        if len(inn) != 1 or len(inn[0]['text'].strip()) < 2 or inn[0]['strokeColor'] in GRAYS:
            continue
        labelled = any(t is not inn[0] and 0 <= r['y'] - (t['y'] + t['height']) < 14 and abs(t['x'] - r['x']) < 16 for t in texts)
        if r['backgroundColor'] == BLACK or r['strokeColor'] == BLACK or not labelled:
            icons = [e for e in els if r['backgroundColor'] == BLACK and e['type'] == 'image' and e.get('fileId') in ICONS and inside(box(e), box(r), 2)]
            put(inn[0]['text'], [r, inn[0]] + icons)  # an icon beside the label is part of the button ("+ Add event")
            if r['backgroundColor'] == BLACK:
                dark.append((r, inn[0]))
    for r, lab in dark:
        for t in texts:
            if t['strokeColor'] == BLACK and abs(t['y'] - lab['y']) < 3 and t['x'] < r['x'] and r['x'] - (t['x'] + t['width']) < 40:
                put(t['text'], [t])
    for ln in (e for e in els if e['type'] == 'line'):
        for t in texts:
            if abs(ln['y'] - (t['y'] + t['height'] + 1.5)) < 5 and abs(ln['x'] - t['x']) < 3 and ln['width'] < t['width'] * 1.2 + 10:  # a saved text can be ~10 % narrower than its underline (#45)
                put(t['text'], [t, ln])
    for r in rects:
        if 300 <= r['width'] < 380 and 48 < r['height'] <= 100:  # full-width bars are headers and footers
            av = [a for a in rects if a is not r and inside(box(a), box(r)) and a['width'] <= 48 and abs(a['width'] - a['height']) < 2]
            inn = sorted((t for t in texts if inside(box(t), box(r))), key=lambda t: (t['y'], t['x']))
            if av and inn:
                put('row:' + inn[0]['text'], [r])
    tabs = []  # tabs: two or more icons on one line, each with a short label right beside it; named by the label
    for i in (e for e in els if e['type'] == 'image' and e.get('fileId') not in ICONS):
        cy = i['y'] + i['height'] / 2
        lab = [t for t in texts if 0 <= t['x'] - (i['x'] + i['width']) <= 16 and abs(t['y'] + t['height'] / 2 - cy) < 6
               and '\n' not in t['text'] and len(t['text'].split()) <= 2]
        if lab:
            tabs.append((i, lab[0]))
    for i, t in tabs:
        if sum(abs(o['y'] - i['y']) < 3 for o, _ in tabs) >= 2:
            put(t['text'], [i, t])
    for e in els:
        if e['type'] == 'image' and e.get('fileId') in ICONS and e['id'] not in taken:
            put(ICONS[e['fileId']], [e])
    return out


def _card_for(label, rects):
    lx, ly = label['x'], label['y']
    lb = ly + label['height']
    near = [r for r in rects if abs(r['x'] - lx) < 24 and (0 <= ly - (r['y'] + r['height']) < 40 or 0 <= r['y'] - lb < 40)]
    return min(near, key=lambda r: min(abs(ly - r['y'] - r['height']), abs(r['y'] - lb)), default=None)


def states(els):
    els = live(els)
    rects = [e for e in els if e['type'] == 'rectangle' and e['width'] >= 150 and e['height'] >= 40
             and e['strokeStyle'] == 'solid']
    titles = [e for e in els if e['type'] == 'text' and e['strokeColor'] == '#1971c2' and WIDGET.match(e['text'])]
    boxes = [box(e) for e in els if e['type'] == 'rectangle' and e['strokeStyle'] == 'dashed' and e['strokeColor'] == '#1971c2']
    widgets = [(t, b) for b in boxes for t in titles if inside(box(t), b)]
    cat, missed = {}, []
    for t in els:
        m = t['type'] == 'text' and t['strokeColor'] == '#f08c00' and STATE.match(t['text'].split('\n')[0])
        if not m:
            continue
        c = _card_for(t, rects)
        if not c:
            missed.append(m.group(1))
            continue
        cb = box(c)
        inner = [e for e in els if e is not c and inside(box(e), cb)]
        texts = sorted((e for e in inner if e['type'] == 'text'), key=lambda e: (round(e['y'] / 6), e['x']))
        click = {k: [e['id'] for e in v] for k, v in clickables(inner).items()}
        w = min((wb for we, wb in widgets if inside(cb, wb)), key=lambda wb: (wb[2] - wb[0]) * (wb[3] - wb[1]), default=None)
        title = next((we['text'] for we, wb in widgets if wb == w), None)
        cat[m.group(1)] = {'name': m.group(2), 'widget': title, 'card': c['id'], 'box': [round(v) for v in cb],
                           'texts': [e['text'] for e in texts], 'clickables': click,
                           'elements': [c['id']] + [e['id'] for e in sorted(inner, key=lambda e: e.get('index') or '')]}
    # A legend may repeat a state label without its card.
    unresolved = [sid for sid in dict.fromkeys(missed) if sid not in cat]
    if unresolved:
        print('no card found for:', ', '.join(unresolved), file=sys.stderr)
    return cat


def screens(els):
    """Every phone screen titled "S04 · Sign in · …": its frame and content, without the board's labels
    and notes (hand-drawn font) or arrows, so a copy shows only what the person sees."""
    els = live(els)
    titles = [e for e in els if e['type'] == 'text' and re.match(r'S\d+ ·', e['text'])]
    out = {}
    for f in (e for e in els if is_phone(e) and not (e.get('customData') or {}).get('boardDemo')):
        t = min(titles, key=lambda e: abs(e['x'] - f['x']) + abs(e['y'] + e['height'] - f['y']), default=None)
        if not t or abs(t['x'] - f['x']) + abs(t['y'] + t['height'] - f['y']) > 40:
            continue
        fb = box(f)
        inner = [e for e in els if e is not f and inside(box(e), fb) and e['type'] != 'arrow'
                 and not (e['type'] == 'text' and e['fontFamily'] == 5)]
        sid = t['text'].split(' ')[0]
        out[sid] = {'name': t['text'].split('\n')[0], 'card': f['id'], 'box': [round(v) for v in fb],
                    'elements': [f['id']] + [e['id'] for e in sorted(inner, key=lambda e: e.get('index') or '')],  # drawing order
                    'clickables': {k: [e['id'] for e in v] for k, v in clickables(inner).items()}}
    return out


def _rid():
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(21))


def clone(entry, by_id, x, y, repl=None, measure=None, fit_w=None):
    """Copy a state's card to (x, y). repl swaps story data in the texts ({'Ana': 'Ben'});
    measure(text, size, fam) re-measures a changed text."""
    ids = {i: _rid() for i in entry['elements']}
    src = by_id[entry['card']]
    dx, dy = x - src['x'], y - src['y']
    out, made = [], {}
    for i in entry['elements']:
        e = copy.deepcopy(by_id[i])
        e['id'] = ids[i]; e['x'] += dx; e['y'] += dy
        e['groupIds'] = []; e['link'] = None; e['frameId'] = None
        if e.get('containerId'):
            e['containerId'] = ids.get(e['containerId'])
        if e.get('boundElements'):
            e['boundElements'] = [dict(b, id=ids[b['id']]) for b in e['boundElements'] if b['id'] in ids] or None
        if e['type'] == 'text' and repl:
            t = e['text']
            for a, b in repl.items():
                t = t.replace(a, b)
            if t != e['text']:
                e['text'] = e['originalText'] = t
                if measure:
                    e['width'] = round(measure(t, e['fontSize'], e['fontFamily']), 1)
        made[i] = e
        out.append(e)
    cw = src['width']
    if fit_w and cw > fit_w:  # narrow the card: what sits on the right moves left, texts rewrap
        d = cw - fit_w
        right = x + cw
        was = [dict(o) for o in out[1:]]  # rows are judged as drawn, not after earlier elements moved (#45)
        for e in out:
            if e['id'] == ids[src['id']]:
                e['width'] = fit_w
            elif e['type'] != 'text' and e['x'] <= x + cw / 4 and e['x'] + e['width'] > x + fit_w - 8:
                e['width'] -= d  # a wide box or field starting on the left: narrower
            elif e['x'] > x + cw / 4 and any(
                    o['x'] > x + cw / 4 and o['x'] + o['width'] > x + fit_w - 8
                    and o['y'] - 6 < e['y'] + e['height'] and e['y'] < o['y'] + o['height'] + 6 for o in was):
                e['x'] -= d  # a row running past the new edge moves as one; rows that fit stay
            elif e['type'] == 'text' and e['x'] + e['width'] > right - d - 16 and measure:
                from measure import wrap
                e['text'] = e['originalText'] = wrap(e['text'].replace('\n', ' '), right - d - 16 - e['x'], e['fontSize'], e['fontFamily'])
                e['width'] = round(measure(e['text'], e['fontSize'], e['fontFamily']), 1)
                old_h, e['height'] = e['height'], round(e['fontSize'] * 1.25 * (e['text'].count('\n') + 1))
                grow = e['height'] - old_h
                if grow > 0:  # a new line pushes the rest of the card down
                    for o in out:
                        if o is not e and o['y'] >= e['y'] + old_h - 1:
                            o['y'] += grow
                    out[0]['height'] += grow
        top = out[0]
        top['height'] = max(top['height'], max(o['y'] + o['height'] for o in out[1:]) - top['y'] + 16) if len(out) > 1 else top['height']
    if fit_w and cw > fit_w:  # buttons on one row keep a 16 px gap after the move (right-most stays)
        btns = [e for e in out[1:] if e['type'] == 'rectangle' and 34 < e['height'] <= 48]
        for row in {round(e['y']) for e in btns}:
            line_ = sorted((e for e in btns if abs(e['y'] - row) < 3), key=lambda e: -e['x'])
            for right, left in zip(line_, line_[1:]):
                over = left['x'] + left['width'] + 16 - right['x']
                if over > 0:
                    lb = (left['x'] - 1, left['y'] - 1, left['x'] + left['width'] + 1, left['y'] + left['height'] + 1)
                    for o in out[1:]:
                        if o is left or inside(box(o), lb):
                            o['x'] -= over
    reg = clickables(out[1:])
    return out, reg


if __name__ == '__main__':
    a = sys.argv[1:]
    cat = states(load(a[0])['elements'])
    json.dump(cat, open(a[1], 'w'), indent=1, ensure_ascii=False)
    no_click = [k for k, v in cat.items() if not v['clickables']]
    print('%d states, %d with no clickable' % (len(cat), len(no_click)))
    if '--used' in a:
        used = set(json.load(open(a[a.index('--used') + 1])).get('states_used', []))
        miss = sorted(set(cat) - used, key=lambda k: [int(n) for n in k[1:].split('.')])
        print('not in the demo (%d): %s' % (len(miss), ', '.join(miss)))
