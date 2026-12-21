#!/usr/bin/env python3
"""Check a board's links: one clickable, one link.   link_check.py SCENE [--demo-only] [--report R.demo.json]

  (a) same link on overlapping elements          -> two link icons for one thing    (error)
  (b) a linked element inside another linked element with the same target          (error)
  (c) a button (a box of 48 px or less holding one centred text and nothing else)
      whose text isn't bound to it               -> box and label move apart        (error)
  (e) a link to an element that doesn't exist                                       (error)
  (d) a header or footer icon of a phone screen with no link and not explained
      (the demo report's "explained": a system entry, or covered by a drawer)                         -> a design gap, reported, not an error
  (f) a link that doesn't point at the local canvas while previewing                (warning)
Exit status 1 when there are errors. Library: bind_buttons(els), is_button(box, inside), check(els, system)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from scene import load, live, box, inside, overlap, is_phone

LOCAL = re.compile(r'^https?://(localhost|127\.0\.0\.1)(:\d+)?/?\?element=')


def _target(link):
    m = re.search(r'[?&]element=([\w-]+)', link or '') or re.match(r'^\[\[[^\]#]*#\^([\w-]+)\]\]$', link or '')  # canvas/Excalidraw+, or Obsidian vault
    return m.group(1) if m else None


def is_button(b, contents):
    """b: a rectangle; contents: the elements inside it. One centred text and nothing else."""
    if not (b['type'] == 'rectangle' and b['height'] <= 48 and b['width'] >= 24):
        return None
    texts = [e for e in contents if e['type'] == 'text']
    if len(texts) != 1 or len(contents) != 1 or '\n' in texts[0]['text']:
        return None
    t = texts[0]
    if abs((t['x'] + t['width'] / 2) - (b['x'] + b['width'] / 2)) > 8:  # stored widths can be old estimates
        return None  # left-aligned: a field with its value, not a button
    return t


def _inside_map(els):
    """element id -> elements strictly inside its box (for boxes of 48 px or less)."""
    small = [e for e in els if e['type'] == 'rectangle' and e['height'] <= 48]
    pos = {id(e): i for i, e in enumerate(els)}  # drawing order: what was drawn before a box lies under it
    out = {}
    for b in small:
        bb = box(b)
        out[b['id']] = [e for e in els if e is not b and e.get('containerId') != b['id'] and e['type'] != 'arrow'
                        and pos[id(e)] > pos[id(b)]
                        and inside(box(e), bb, 1) and e['width'] * e['height'] < b['width'] * b['height']]
    return out


def bind_buttons(els, measure=None):
    """Attach each button's label to its box (Excalidraw bound text), centred. Returns how many."""
    n = 0
    for bid, contents in _inside_map(els).items():
        b = next(e for e in els if e['id'] == bid)
        if any(x['type'] == 'text' for x in (b.get('boundElements') or [])):
            continue  # it has its label: a drawer's button over it has its own box (Obsidian drops a 2nd label)
        t = is_button(b, [c for c in contents if not c.get('containerId')])
        if not t or t.get('containerId'):
            continue
        w = measure(t['text'], t['fontSize'], t['fontFamily']) if measure else t['width']
        h = t['fontSize'] * 1.25
        t.update(containerId=b['id'], textAlign='center', verticalAlign='middle', autoResize=False,
                 originalText=t['text'], width=round(w, 1), height=h,
                 x=b['x'] + (b['width'] - w) / 2, y=b['y'] + (b['height'] - h) / 2, link=None)
        b['boundElements'] = [x for x in (b.get('boundElements') or []) if x['id'] != t['id']] + [{'type': 'text', 'id': t['id']}]
        n += 1
    return n


def check(els, system=None, local=True):
    els = live(els)
    ids = {e['id'] for e in els}
    errors, gaps, warns = [], [], []
    linked = [e for e in els if _target(e.get('link'))]
    for e in linked:
        if _target(e['link']) not in ids:
            errors.append(('e', e['id'], 'link to missing element %s' % _target(e['link'])))
        if local and not LOCAL.match(e['link']):
            warns.append(('f', e['id'], 'link not on the local canvas: %s' % e['link'][:60]))
    by_link = {}
    for e in linked:
        by_link.setdefault(e['link'], []).append(e)
    for link, group in by_link.items():
        group.sort(key=lambda e: box(e)[0])
        for i, a in enumerate(group):
            ab = box(a)
            for b in group[i + 1:]:
                bb = box(b)
                if bb[0] >= ab[2]:
                    break
                if is_phone(a) or is_phone(b):
                    continue  # the dim behind a drawer closes it; the drawer's buttons above it are other things
                if overlap(ab, bb):
                    nested = inside(ab, bb) or inside(bb, ab)
                    errors.append(('b' if nested else 'a', a['id'], '%s and %s carry the same link%s'
                                   % (a['id'], b['id'], ', one inside the other' if nested else '')))
    for bid, contents in _inside_map(els).items():
        b = next(e for e in els if e['id'] == bid)
        if any(x['type'] == 'text' for x in (b.get('boundElements') or [])):
            continue  # it has its label: a drawer's button over it has its own box (Obsidian drops a 2nd label)
        t = is_button(b, [c for c in contents if not c.get('containerId')])
        if t and not t.get('containerId'):
            errors.append(('c', b['id'], 'button "%s": its text is not bound to its box' % t['text']))
    sys_names = set(system or ())
    for f in (e for e in els if is_phone(e)):
        fb = box(f)
        bars = ((fb[0], fb[1], fb[2], fb[1] + 64), (fb[0], fb[3] - 72, fb[2], fb[3]))
        for e in els:
            if e['type'] == 'image' and (e.get('fileId') or '').startswith('lucide-') and not e.get('link') \
                    and any(inside(box(e), bar, 1) for bar in bars):
                name = e['fileId'][7:]
                covered = any(inside(box(e), box(o), 1) and o.get('link') for o in linked)
                if not covered and name not in sys_names and e['id'] not in sys_names:
                    gaps.append(('d', e['id'], 'icon "%s" at (%d, %d) leads nowhere: a design gap' % (name, e['x'], e['y'])))
    return errors, gaps, warns


def _selfcheck():
    R = lambda i, x, y, w, h, **k: dict(dict(id=i, type='rectangle', x=x, y=y, width=w, height=h, isDeleted=False), **k)
    T = lambda i, x, y, s, **k: dict(dict(id=i, type='text', x=x, y=y, width=len(s) * 8, height=17.5, text=s,
                                          fontSize=14, fontFamily=8, isDeleted=False), **k)
    els = [R('b', 0, 0, 100, 36), T('t', 50 - 4 * 6, 9, 'Accept')]
    errs, _, _ = check(els)
    assert [e[0] for e in errs] == ['c'], errs
    assert bind_buttons(els) == 1 and els[1]['containerId'] == 'b'
    assert check(els)[0] == []
    L = 'http://localhost:3000/?element=b'
    two = [R('b', 0, 0, 100, 36, link=L), R('c', 10, 5, 20, 20, link=L)]
    assert [e[0] for e in check(two)[0]] == ['b']
    assert [e[0] for e in check([R('x', 0, 0, 10, 10, link='http://localhost:3000/?element=zz')])[0]] == ['e']
    print('ok')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        _selfcheck(); sys.exit()
    els = load(a[0])['elements']
    if '--demo-only' in a:
        els = [e for e in els if (e.get('customData') or {}).get('boardDemo')]
    system = None
    if '--report' in a:
        system = json.load(open(a[a.index('--report') + 1])).get('explained')
    errors, gaps, warns = check(els, system)
    for k, lst in (('error', errors), ('design gap', gaps), ('warning', warns)):
        for c, i, m in lst:
            print('%-10s (%s) %s' % (k, c, m))
    print('errors %d · design gaps %d · warnings %d' % (len(errors), len(gaps), len(warns)))
    sys.exit(1 if errors else 0)


def follow(els, x, y):
    """The link a click at (x, y) follows in view mode, as Excalidraw decides it: the topmost element
    hit at the point sets a floor; the first linked element from the top, at or above that floor,
    whose box holds the point, wins. A shape with no fill is hit only near its stroke."""
    order = sorted((e for e in els if not e.get('isDeleted')), key=lambda e: e['index'])

    def inb(e, pad=0):
        b = box(e)
        return b[0] - pad <= x <= b[2] + pad and b[1] - pad <= y <= b[3] + pad

    def hit(e):  # Excalidraw never hits a text bound to a box (the click goes to the box) or a locked element
        if (e['type'] == 'text' and e.get('containerId')) or e.get('locked') or not inb(e, 2):
            return False
        if e['type'] in ('text', 'image') or e.get('backgroundColor') not in (None, 'transparent'):
            return True
        if e.get('strokeColor') == 'transparent':
            return False
        b = box(e)
        return min(x - b[0], b[2] - x, y - b[1], b[3] - y) <= 6
    floor = next((i for i in range(len(order) - 1, -1, -1) if hit(order[i])), -1)
    for i in range(len(order) - 1, -1, -1):
        e = order[i]
        if e.get('link') and i >= floor and inb(e):
            return e['link']
    return None


def _test_follow():
    """The drawer case: a dim behind the drawer and a button above it, both going back to the page."""
    L = 'http://localhost:3000/?element=page'
    dim = dict(id='d', type='rectangle', x=0, y=0, width=390, height=844, index='a1', backgroundColor='#000', link=L)
    btn = dict(id='b', type='rectangle', x=200, y=780, width=120, height=36, index='a2', backgroundColor='#1e1e1e', link=L)
    lab = dict(id='t', type='text', x=210, y=789, width=100, height=18, index='a3', containerId='b', text='Save')
    assert follow([dim, btn, lab], 260, 798) == L          # the button, through its bound label
    assert follow([dim, dict(btn, link=None), lab], 260, 798) is None  # the bug: the button lost its link
    assert follow([dim, btn, lab], 50, 50) == L            # the dim closes the drawer


if __name__ == '__main__' and len(sys.argv) == 1:
    _test_follow()
    print('follow ok')
