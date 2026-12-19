#!/usr/bin/env python3
"""Find layout faults on a board, with real text widths:  layout_check.py SCENE [--demo] [--json OUT]

  overflow   text running past the edge of the card, button or box it starts in
  text-text  two texts on top of each other
  overlap    two cards or boxes partly on top of each other (one inside the other is fine)
  note       a board note (hand-drawn font, not an orange or green label) inside a phone screen
  arrow      an arrow crossing a card or button that is neither its start nor its end
Demo screens (customData.boardDemo) are skipped unless --demo: their drawers lie over the page on purpose.
Run it with: uv run --with fonttools,brotli python."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from scene import load, live, box, inside, overlap, is_phone
from measure import width

LABELS = {'#2f9e44', '#f08c00', '#1971c2'}  # archetype, widget, link labels may sit on screens


def tbox(t):
    if t['fontFamily'] in (5, 8):
        w = width(t['text'], t['fontSize'], t['fontFamily'])
        x = t['x'] + {'center': (t['width'] - w) / 2, 'right': t['width'] - w}.get(t.get('textAlign'), 0)
        return x, t['y'], x + w, t['y'] + t['height']
    return box(t)


def seg_hits(p, q, b):
    """Segment p-q enters the inside of box b (Liang-Barsky)."""
    (x1, y1), (x2, y2) = p, q
    t0, t1, dx, dy = 0.0, 1.0, x2 - x1, y2 - y1
    for pp, qq in ((-dx, x1 - b[0] - 2), (dx, b[2] - 2 - x1), (-dy, y1 - b[1] - 2), (dy, b[3] - 2 - y1)):
        if pp == 0:
            if qq < 0: return False
        else:
            r = qq / pp
            if pp < 0: t0 = max(t0, r)
            else: t1 = min(t1, r)
    return t0 < t1


def check(els, demo=False):
    els = [e for e in live(els) if demo or not (e.get('customData') or {}).get('boardDemo')]
    rects = [e for e in els if e['type'] in ('rectangle', 'frame') and e['width'] > 20 and e['height'] > 20]
    texts = [e for e in els if e['type'] == 'text' and not e.get('containerId')]
    phones = [e for e in rects if is_phone(e)]
    out = []
    add = lambda kind, e, msg: out.append({'kind': kind, 'id': e['id'], 'x': round(e['x']), 'y': round(e['y']), 'msg': msg})
    name = lambda t: repr(t['text'].split('\n')[0][:40])

    for t in texts:
        tb = tbox(t)
        home = [r for r in rects if r['x'] - 1 <= tb[0] <= r['x'] + r['width'] and r['y'] - 1 <= tb[1] <= r['y'] + r['height']]
        if home:
            r = min(home, key=lambda r: r['width'] * r['height'])
            if not inside(tb, box(r), tol=1):
                add('overflow', t, '%s runs %d px past its %s' % (name(t), max(tb[2] - box(r)[2], tb[3] - box(r)[3]),
                                                                  'screen' if is_phone(r) else 'card'))
        if t['fontFamily'] == 5 and t['strokeColor'] not in LABELS and any(inside(tb, box(p)) for p in phones):
            add('note', t, '%s is a note inside a phone screen' % name(t))

    tbs = [(t, tbox(t)) for t in texts]
    tbs.sort(key=lambda p: p[1][0])
    for i, (a, ab) in enumerate(tbs):
        for b, bb in tbs[i + 1:]:
            if bb[0] >= ab[2]: break
            if overlap(ab, bb):
                add('text-text', a, '%s and %s overlap' % (name(a), name(b)))

    rb = sorted(((r, box(r)) for r in rects), key=lambda p: p[1][0])
    for i, (a, ab) in enumerate(rb):
        for b, bb in rb[i + 1:]:
            if bb[0] >= ab[2]: break
            if overlap(ab, bb) and not inside(ab, bb) and not inside(bb, ab):
                add('overlap', a, 'shape %s partly covers shape %s' % (a['id'], b['id']))

    for a in (e for e in els if e['type'] == 'arrow'):
        pts = [(a['x'] + p[0], a['y'] + p[1]) for p in a['points']]
        ends = {(a.get('startBinding') or {}).get('elementId'), (a.get('endBinding') or {}).get('elementId')}
        for r in rects:
            b = box(r)
            if r['id'] in ends or any(inside((x, y, x, y), b) for x, y in (pts[0], pts[-1])):
                continue
            if any(seg_hits(p, q, b) for p, q in zip(pts, pts[1:])):
                add('arrow', a, 'arrow crosses shape %s' % r['id'])
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    found = check(load(a[0])['elements'], '--demo' in a)
    if '--json' in a:
        json.dump(found, open(a[a.index('--json') + 1], 'w'), indent=1)
    from collections import Counter
    print(' · '.join('%s %d' % kv for kv in Counter(f['kind'] for f in found).items()) or 'nothing found')
    for f in found:
        print('  %-9s (%d, %d) %s' % (f['kind'], f['x'], f['y'], f['msg']))
