"""Draw a clickable demo section under a conception board: full screens only, no labels, every clickable
element linked to the screen it leads to.

usage: demo.py SCENE STORY OUT

  SCENE  the board (.excalidraw), already organized (board-organize)
  STORY  a Python file that calls row() and screen() (see ../references/story-format.md)
  OUT    the board with the demo; OUT.demo.json holds the screens' ids, the links and the gaps

Everything drawn carries customData.boardDemo: a re-run replaces the previous demo.
"""
import json, os, runpy, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'board-tools', 'scripts'))
import catalog as CATALOG
import link_check as LC
import wireframe_lib as W
from wireframe_lib import Card, text, rect, icon, line, wrap, tw, BLACK, GRAY, LG, BORDER

TAG = {'boardDemo': True}
ROWS, SCREENS = [], []
SCR_W, SCR_H, PITCH = 390, 844, 470
LOCAL = 'http://localhost:3000/'  # the local canvas
CAT, SCR, BY_ID, USED = {}, {}, {}, set()
CLICKS = []  # (screen, clickable, centre, url): every click is simulated after the build
TABS = []  # the story's TABS: [(label, lucide icon)], drawn by a ('tabs', label) footer


def row(title):
    ROWS.append({'title': title, 'screens': []})


def screen(key, who, header=None, footer=None, blocks=(), drawer=None, menu=None, links=None, system=None, copy=None, repl=None, swap=(), hide=(),
           later=None, cond=None, scroll=0):
    """header: ('home', title) | ('back', title[, menu]) | ('icons', title)
    footer: ('tabs', label) | 'chat' | 'single' | 'single.action' | ('bar', rows) | None
    blocks: ('text', s[, size, color]) ('label', s) ('fold', s) ('chat', rows) ('card', rows) ('white', rows[, name])
            ('row', name, sub) ('status', s) ('gap', n)
    copy: 'S04' copies that wireframe screen (no labels, no notes) instead of header, blocks and footer;
          repl swaps story data in its texts; swap=[('W02.1', top)] puts a widget state on it at top px,
          in place of what was there (a 3rd value: the height to clear, a 4th: its left offset, 16 by default;
          at 0 or when it fits, the state keeps its width instead of being narrowed to 358); hide=['Remove contact'] removes a
          clickable the wireframe shows open. drawer may be ('state', 'W03.1'). scroll=120 scrolls the copy: what lies
          between its header and footer moves up 120 px; a box cut by that band is cropped to it, anything else it cuts or
          that leaves it is dropped (before swap).
    links: {clickable: screen key}; system: {clickable: what the phone does instead}; later: key reached by time"""
    if scroll and not copy:
        sys.exit('screen %s: scroll works on a copy (copy=...)' % key)
    s = dict(key=key, who=who, header=header, footer=footer, blocks=list(blocks), drawer=drawer, menu=menu,
             links=dict(links or {}), system=dict(system or {}), later=later, cond=cond, copy=copy,
             repl=repl, swap=list(swap), hide=list(hide), scroll=scroll)
    ROWS[-1]['screens'].append(s); SCREENS.append(s)
    return s


def _reg(reg, name, els):
    k, n = name, 2
    while k in reg:
        k = '%s#%d' % (name, n); n += 1
    reg[k] = els if isinstance(els, list) else [els]


def _card(reg, x, y, rows, kind, w=358):
    c = Card(x, y, rows, w, kind)
    for lab, el in c.btn.items():
        _reg(reg, lab, el)
    if kind == 'menu':
        for lab, el in c.items.items():
            _reg(reg, lab, el)
    return c


def _bottom(reg, x, y, rows, kind):
    mark = len(W.ELS)
    c = _card(reg, x, 0, rows, kind, SCR_W)
    dy = y + SCR_H - c.h
    for e in W.ELS[mark:]:
        e['y'] += dy
    c.y += dy
    return c


def draw(s, x, y, num):
    mark0 = len(W.ELS)
    reg = {}
    who = num + ' · ' + s['who'] + (' · ' + s['cond'] if s['cond'] else '')
    text(x, y - 34, who, 16, 5, GRAY)
    if s['later']:
        nx = text(x + tw(who, 16, 5) + 16, y - 34, 'later →', 16, 5, GRAY)
        _reg(reg, 'later', nx); s['links']['later'] = s['later']
    if s['copy']:
        new, clicks = CATALOG.clone(SCR[s['copy']], BY_ID, x, y, s['repl'], tw)
        W.ELS.extend(new); frame = new[0]; USED.add(s['copy'])
        for lab, els in clicks.items():
            _reg(reg, lab, els)
        for lab in s['hide']:  # a part the wireframe screen shows open (a menu): closed in the demo
            gone = {id(e) for e in reg.pop(lab)}
            W.ELS[:] = [e for e in W.ELS if id(e) not in gone]
        if s['scroll']:
            _scroll(s['scroll'], reg, new, x, y)
        for sw in s['swap']:
            sid, top = sw[0], sw[1]
            left = sw[3] if len(sw) > 3 else 16  # 4th value: where the state sits; 0 also clears the screen's full width
            st = CAT[sid]; h = max(st['box'][3] - st['box'][1], sw[2] if len(sw) > 2 else 0)
            sw_w = st['box'][2] - st['box'][0]
            if left == 16:
                fit = 358  # today's behaviour: a wider card is narrowed
            elif left + sw_w <= SCR_W:
                fit = None
            else:
                sys.exit('screen %s: swap %s is %d px wide, it does not fit at left=%d on a %d px screen'
                         % (s['key'], sid, sw_w, left, SCR_W))
            if left in (0, 16):
                pad = 1 if left else -1  # left 0 reaches past the edges to take full-width rectangles
                x1, x2 = x + pad, x + SCR_W - pad
            else:
                x1, x2 = x + left, x + left + sw_w
            band = (x1, y + top - 2, x2, y + top + h + 2)
            gone = {id(e) for e in new[1:] if CATALOG.inside(CATALOG.box(e), band)}
            W.ELS[:] = [e for e in W.ELS if id(e) not in gone]
            for k in [k for k, v in reg.items() if any(id(e) in gone for e in v)]:
                del reg[k]
            sn, sc = CATALOG.clone(st, BY_ID, x + left, y + top, s['repl'], tw, fit)
            W.ELS.extend(sn); USED.add(sid)
            for lab, els in sc.items():
                _reg(reg, lab, els)
    else:
        frame = _page(s, reg, x, y)
    LC.bind_buttons(W.ELS[mark0:], tw)  # the page's buttons, before a drawer may lie over them
    return _overlays(s, reg, x, y, frame)


def _scroll(n, reg, new, x, y):
    """Scroll a copied screen by n px: the content between its header and footer (full-width bars at its top and
    bottom) moves up. Excalidraw has no clip: a box cut by that band is cropped to it, anything else that leaves the
    band or is cut by it is dropped."""
    bars = [e for e in new[1:] if e['type'] == 'rectangle' and round(e['width']) == SCR_W]
    top = max([e['y'] + e['height'] for e in bars if abs(e['y'] - y) < 1], default=y)
    bottom = min([e['y'] for e in bars if abs(e['y'] + e['height'] - y - SCR_H) < 1], default=y + SCR_H)
    live = {id(e) for e in W.ELS}
    moved = [e for e in new[1:] if id(e) in live and (lambda b: b[3] > top + 0.5 and b[1] < bottom - 0.5
             and not (b[1] <= top and b[3] >= bottom))(CATALOG.box(e))]  # a box spanning the band is a background
    gone = set()
    for e in moved:
        e['y'] -= n
        y1, y2 = max(e['y'], top), min(e['y'] + e['height'], bottom)
        if y1 <= e['y'] and y2 >= e['y'] + e['height']:
            continue  # inside the band
        if e['type'] == 'rectangle' and not e.get('boundElements') and y2 - y1 >= 1:
            e['y'], e['height'] = y1, y2 - y1  # cut by the band: the part still in view
        else:
            gone.add(id(e))
    W.ELS[:] = [e for e in W.ELS if id(e) not in gone]
    for k in [k for k, v in reg.items() if any(id(e) in gone for e in v)]:
        del reg[k]


def _page(s, reg, x, y):
    frame = rect(x, y, SCR_W, SCR_H, BORDER, '#f8f9fa')
    rect(x, y, SCR_W, 64, BORDER, '#ffffff')
    h = s['header']
    if h[0] == 'home':
        text(x + 195 - tw(h[1], 16, 8) / 2, y + 22, h[1], 16, 8)
    elif h[0] == 'icons':
        _reg(reg, 'bell', icon(x + 16, y + 20, 'bell'))
        text(x + 195 - tw(h[1], 16, 8) / 2, y + 22, h[1], 16, 8)
        _reg(reg, 'contact', icon(x + 310, y + 20, 'contact-round'))
        _reg(reg, '⋮', icon(x + 350, y + 20, 'ellipsis-vertical'))
    else:
        _reg(reg, 'back', icon(x + 16, y + 20, 'arrow-left'))
        text(x + 56, y + 22, h[1], 16, 8)
        if len(h) > 2 and h[2]:
            _reg(reg, '⋮', icon(x + 350, y + 20, 'ellipsis-vertical'))
    cx, cy = x + 16, y + 80
    for b in s['blocks']:
        k = b[0]
        if k == 'text':
            size, col = (b[2] if len(b) > 2 else 16), (b[3] if len(b) > 3 else BLACK)
            text(cx, cy, b[1], size, 8, col); cy += round(size * 1.25 * (b[1].count('\n') + 1)) + 12
        elif k == 'label':
            text(cx, cy, b[1], 14, 8, GRAY); cy += 26
        elif k == 'fold':
            t = text(cx, cy, b[1], 14, 8, GRAY); i = icon(cx + 334, cy - 2, 'chevron-down')
            _reg(reg, 'fold', [t, i]); cy += 32
        elif k == 'status':
            t = wrap(b[1], 42); text(cx, cy, t, 14, 8, GRAY); cy += 18 * (t.count('\n') + 1) + 16
        elif k == 'gap':
            cy += b[1]
        elif k == 'row':
            c = Card(cx, cy, [('person', b[1], b[2])], 358, 'plain')
            c.r['strokeColor'], c.r['backgroundColor'] = LG, '#ffffff'
            _reg(reg, 'row:' + b[1], c.r); cy = c.bottom + 8
        elif k == 'state':  # a widget state copied from the wireframe, so the demo can't drift from it
            assert b[1] in CAT, 'no widget state %s on the board' % b[1]
            new, clicks = CATALOG.clone(CAT[b[1]], BY_ID, cx, cy, b[2] if len(b) > 2 else None, tw, 358)
            W.ELS.extend(new); USED.add(b[1])
            for lab, els in clicks.items():
                _reg(reg, lab, els)
            cy += CAT[b[1]]['box'][3] - CAT[b[1]]['box'][1] + 12
        else:
            kind = {'chat': 'plain', 'card': 'chat', 'white': 'plain'}[k]
            c = _card(reg, cx, cy, b[1], kind)
            if k == 'chat':
                c.r['strokeColor'] = c.r['backgroundColor'] = '#f8f9fa'
            if k == 'white':
                c.r['strokeColor'], c.r['backgroundColor'] = LG, '#ffffff'
                if len(b) > 2:
                    _reg(reg, 'card:' + b[2], c.r)
            cy = c.bottom + 12
    f, fy = s['footer'], y + SCR_H - 72
    tabs = isinstance(f, tuple) and f[0] == 'tabs'
    if f and f != 'bar' and (tabs or not isinstance(f, tuple)):
        rect(x, fy, SCR_W, 72, BORDER, '#ffffff')
    if tabs:
        if f[1] not in [n for n, _ in TABS]:
            sys.exit("screen %s: footer ('tabs', %r) needs that tab in the story's TABS = [(label, icon), ...]" % (s['key'], f[1]))
        for i, (n, ic) in enumerate(TABS):
            tx = x + 16 + i * 120
            _reg(reg, n, [icon(tx, fy + 24, ic), text(tx + 32, fy + 26, n, 16, 8, BLACK if n == f[1] else GRAY)])
        _reg(reg, '+', [rect(x + 334, fy + 16, 40, 40, BLACK, BLACK), icon(x + 342, fy + 24, 'plus-white')])
    elif f == 'chat':
        rect(x + 16, fy + 16, 302, 40, BORDER, '#ffffff'); text(x + 28, fy + 26, 'Write a message', 16, 8, GRAY)
        _reg(reg, 'send', [rect(x + 334, fy + 16, 40, 40, BLACK, BLACK), icon(x + 342, fy + 24, 'arrow-up-white')])
    elif f == 'single':
        _reg(reg, 'search', icon(x + 16, fy + 24, 'search'))
    elif f == 'single.action':
        _reg(reg, 'search', icon(x + 16, fy + 24, 'search'))
        _reg(reg, '+', [rect(x + 334, fy + 16, 40, 40, BLACK, BLACK), icon(x + 342, fy + 24, 'plus-white')])
    elif isinstance(f, tuple) and f[0] == 'bar':
        c = _bottom(reg, x, y, f[1], 'plain'); c.r['strokeColor'], c.r['backgroundColor'] = BORDER, '#ffffff'
    return frame


def _overlays(s, reg, x, y, frame):
    if s['menu']:
        _card(reg, x + SCR_W - 236, y + 56, [('menu', s['menu'])], 'menu', 220)
    if s['drawer']:
        for k in list(reg):  # the page behind an open drawer can't be clicked; its names go to the drawer
            reg['under:' + k] = reg.pop(k)
            s['system']['under:' + k] = 'covered by the drawer'
        _reg(reg, 'dim', W.base('rectangle', x, y, SCR_W, SCR_H, strokeColor='transparent', backgroundColor=BLACK,
                                opacity=30))
        if s['drawer'][0] == 'state':
            st = CAT[s['drawer'][1]]
            sn, sc = CATALOG.clone(st, BY_ID, x, y + SCR_H - (st['box'][3] - st['box'][1]), s['repl'], tw, SCR_W)
            W.ELS.extend(sn); USED.add(s['drawer'][1])
            for lab, els in sc.items():
                _reg(reg, lab, els)
        else:
            _bottom(reg, x, y, s['drawer'], 'drawer')
    if 'send' in reg:
        s['system'].setdefault('send', 'sends the message')
    return frame, reg


def _one(screen_els, els, lab):
    """The single element that carries a clickable's link, or a box for an invisible hit area."""
    byid = {e['id']: e for e in screen_els}
    parts = []
    for e in els:  # a bound label stands for its box
        e = byid.get(e.get('containerId'), e) if e.get('containerId') else e
        if e['type'] != 'line' and all(e is not p for p in parts):
            parts.append(e)
    pos = {id(e): i for i, e in enumerate(W.ELS)}  # drawing order: what was drawn before a box lies under it
    if lab == 'dim' or len(parts) == 1 and not (parts[0]['type'] == 'rectangle' and any(
            e is not parts[0] and not e.get('containerId') and pos.get(id(e), 0) > pos.get(id(parts[0]), 0)
            and CATALOG.inside(CATALOG.box(e), CATALOG.box(parts[0])) for e in screen_els)):
        return parts[0]
    bs = [CATALOG.box(e) for e in parts]
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))


def _hit_area(s, b, url, nested):
    """An invisible box over a row, a card or an icon with its label. It sits just above what it covers
    (so a click on its texts follows it) and below anything linked inside it (which keeps its own link)."""
    h = W.base('rectangle', b[0], b[1], b[2] - b[0], b[3] - b[1], strokeColor='transparent',
               backgroundColor='transparent', link=url)
    W.ELS.pop()
    pos = {id(e): i for i, e in enumerate(W.ELS)}
    under = [pos[id(e)] for e in s['els'] if id(e) in pos and CATALOG.inside(CATALOG.box(e), b)]
    at = max(under) + 1 if under else len(W.ELS)
    W.ELS.insert(at, h); s['els'].append(h)
    move = []
    for c, u, cb in nested:  # linked things inside it go above it
        if CATALOG.inside(cb, b) and pos.get(id(c), at) < at:
            move.append(c)
            move += [e for e in s['els'] if e.get('containerId') == c['id']]
    if move:
        ids = {id(e) for e in move}
        W.ELS[:] = [e for e in W.ELS if id(e) not in ids]
        at = next(i for i, e in enumerate(W.ELS) if e is h) + 1
        W.ELS[at:at] = move


def build(scene, story_path):
    CAT.update(CATALOG.states(scene['elements']))
    SCR.update(CATALOG.screens(scene['elements']))
    BY_ID.update({e['id']: e for e in scene['elements']})
    g = runpy.run_path(story_path, init_globals={'row': row, 'screen': screen, 'GRAY': GRAY})
    TABS[:] = g.get('TABS', [])
    scene_url = g.get('LOCAL_URL', LOCAL)  # links point at the local canvas; publish.py rewrites them
    keys = [s['key'] for s in SCREENS]
    assert len(set(keys)) == len(keys), 'a screen key is used twice'
    old = [e for e in scene['elements'] if not e.get('isDeleted') and not (e.get('customData') or {}).get('boardDemo')]
    y0 = max(e['y'] + max(e.get('height', 0), 0) for e in old) + 800
    text(0, y0, '4 · Demo', 72, 5)
    text(0, y0 + 110, 'Switch to view mode (Alt+R), then click: every screen is what the person sees. '
                      'The gray number above a screen is for talking about it.', 28, 5, GRAY)
    num = {k: 'D%02d' % (i + 1) for i, k in enumerate(keys)}
    y = y0 + 320
    for r in ROWS:
        text(0, y, r['title'], 36, 5)
        for i, s in enumerate(r['screens']):
            mark = len(W.ELS)
            s['frame'], s['reg'] = draw(s, i * PITCH, y + 120, num[s['key']])
            s['els'] = W.ELS[mark:]
        y += 120 + SCR_H + 220
    gaps, links, explained = [], [], set()
    for s in SCREENS:
        for l in list(s['links']) + list(s['system']):  # 'text:Lina Bennani' makes any visible text clickable
            if l.startswith('text:') and l not in s['reg']:
                hit = [e for e in s['els'] if e['type'] == 'text' and e['text'].split('\n')[0] == l[5:]]
                if hit:
                    s['reg'][l] = hit[-1:]
        unknown = [l for l in list(s['links']) + list(s['system']) if l not in s['reg']]
        assert not unknown, '%s: no clickable named %s (has %s)' % (s['key'], unknown, sorted(s['reg']))
        LC.bind_buttons(s['els'], tw)  # a button's label is bound to its box: one element
        els_first = {k: v[0] for k, v in s['reg'].items()}  # one report line per clickable
        chosen = []  # (element or hit-area box, url)
        for lab, els in s['reg'].items():
            tgt = s['links'].get(lab)
            if lab in s['system']:  # explained: what the phone does, or covered by a drawer
                explained.update(e['id'] for e in els)
            if s['system'].get(lab) == 'covered by the drawer':
                continue
            if tgt is None:
                if lab not in s['system'] and lab != 'dim':
                    gaps.append('%s (%s): "%s" leads nowhere drawn' % (num[s['key']], s['who'], lab.split('#')[0]))
                continue
            assert tgt in num, '%s: link to unknown screen %s' % (s['key'], tgt)
            url = scene_url + '?element=' + next(t for t in SCREENS if t['key'] == tgt)['frame']['id']
            one = _one(s['els'], els, lab)
            chosen.append((one, url))
            if lab != 'dim':
                cb = one if isinstance(one, tuple) else CATALOG.box(one)
                CLICKS.append((num[s['key']], lab.split('#')[0], ((cb[0] + cb[2]) / 2, (cb[1] + cb[3]) / 2), url))
            if els[0] is els_first.get(lab):
                links.append((num[s['key']], lab.split('#')[0], num[tgt]))
        # one link per thing: drop a linked element inside another one with the same link
        boxes = [(c, url, c if isinstance(c, tuple) else CATALOG.box(c)) for c, url in chosen]
        keep = [(c, url, b) for c, url, b in boxes
                if not any(o is not c and isinstance(o, tuple) and u == url and CATALOG.inside(b, ob) and b != ob
                           for o, u, ob in boxes)]  # only an invisible area lies above what it covers
        for c, url, b in sorted(keep, key=lambda k: -(k[2][2] - k[2][0]) * (k[2][3] - k[2][1])):
            if isinstance(c, tuple):
                _hit_area(s, b, url, [k for k in keep if not isinstance(k[0], tuple)])
            else:
                c['link'] = url
    reached = {t for _, _, t in links}
    orphans = ['%s (%s%s)' % (num[s['key']], s['who'], ', ' + s['cond'] if s['cond'] else '')
               for s in SCREENS[1:] if num[s['key']] not in reached]
    for e in W.ELS:  # copies keep their source's z-order key: renumber all in drawing order
        W._idx[0] += 1
        e['index'] = 'j%010d' % W._idx[0]
        e['customData'] = TAG
    out = dict(scene)
    out['elements'] = [e for e in scene['elements'] if not (e.get('customData') or {}).get('boardDemo')] + W.ELS
    errors, design_gaps, _ = LC.check(out['elements'], explained)
    errors = [x for x in errors if x[1] in {e['id'] for e in W.ELS}]  # the demo's own faults
    errors += [('click', None, '%s "%s": a click at its centre follows %s' % (n, lab, got or 'nothing'))
               for n, lab, (cx, cy), url in CLICKS
               for got in [LC.follow(W.ELS, cx, cy)] if got != url]
    if errors:
        sys.exit('link check failed:\n' + '\n'.join('  (%s) %s' % (c, m) for c, _, m in errors[:30]))
    return out, {'screens': {num[s['key']]: {'key': s['key'], 'frame': s['frame']['id']} for s in SCREENS},
                 'links': links, 'gaps': gaps, 'no_way_in': orphans,
           'states_used': sorted(USED), 'explained': sorted(explained),
           'design_gaps': [m for _, _, m in design_gaps],
           # typed by hand, not copied from the drawing: they can drift from it (the user wants 0, 2026-12-19)
           'typed': [num[s['key']] for s in SCREENS if _typed(s)]}


def _typed(s):
    """True when any visible part is typed by hand: a typed page (no copy=), a typed menu, a non-state drawer."""
    state = lambda p: isinstance(p, tuple) and p[:1] == ('state',)
    page = not s.get('copy') and bool(s.get('header') or s.get('footer') or not all(state(b) for b in s.get('blocks', [])))
    return page or bool(s.get('menu')) or bool(s.get('drawer') and not state(s['drawer']))


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    scene = json.load(open(sys.argv[1]))
    out, rep = build(scene, sys.argv[2])
    json.dump(out, open(sys.argv[3], 'w'))
    json.dump(rep, open(sys.argv[3] + '.demo.json', 'w'), indent=1)
    print('screens %d · links %d · gaps %d · no way in %d' % (len(rep['screens']), len(rep['links']),
                                                              len(rep['gaps']), len(rep['no_way_in'])))
    if rep['typed']:
        print('NOT IN SYNC: %d screens typed by hand, not copied from the drawing: %s'
              % (len(rep['typed']), ', '.join(rep['typed'])))
