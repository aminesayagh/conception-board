import json, os, sys, random, string, time, textwrap, base64

NOW = int(time.time() * 1000)
ELS = []
_idx = [0]
BLACK, GRAY, LG, BORDER, BLUE, ORANGE, GREEN = '#1e1e1e', '#868e96', '#ced4da', '#868e96', '#1971c2', '#f08c00', '#2f9e44'


def rid():
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(21))


def base(t, x, y, w, h, **kw):
    _idx[0] += 1
    e = dict(id=rid(), type=t, x=x, y=y, width=w, height=h, strokeColor=BLACK, backgroundColor='transparent',
             fillStyle='solid', strokeWidth=1, strokeStyle='solid', roundness=None, roughness=0, opacity=100,
             angle=0, seed=random.randint(1, 2**31 - 1), version=1, versionNonce=random.randint(1, 2**31 - 1),
             index='j%010d' % _idx[0], isDeleted=False, groupIds=[], frameId=None, boundElements=None,
             updated=NOW, link=None, locked=False)
    e.update(kw)
    ELS.append(e)
    return e


def rect(x, y, w, h, stroke=BORDER, bg='transparent', dashed=False):
    return base('rectangle', x, y, w, h, strokeColor=stroke, backgroundColor=bg,
                strokeStyle='dashed' if dashed else 'solid')


try:  # real widths from the app's fonts (board-tools); the table below is the old estimate
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'board-tools', 'scripts'))
    from measure import width as _measure
except ImportError:
    _measure = None


def tw(s, size, fam):
    if _measure and fam in (5, 8):
        return _measure(s, size, fam)
    per = {(14, 8): 8.4, (16, 8): 9.6, (16, 5): 8.6, (18, 5): 9.6, (22, 5): 11.8, (36, 5): 19, (72, 5): 38, (28, 5): 15, (24, 8): 14.4}[(size, fam)]
    return max(len(l) for l in s.split('\n')) * per


def text(x, y, s, size=14, fam=8, color=BLACK, opacity=100):
    lines = s.split('\n')
    return base('text', x, y, round(tw(s, size, fam), 1), round(size * 1.25 * len(lines)), strokeColor=color,
                opacity=opacity, fontSize=size, fontFamily=fam, text=s, originalText=s, textAlign='left',
                verticalAlign='top', containerId=None, autoResize=True, lineHeight=1.25)


def line(x, y, w, h=0, color=BLACK):
    return base('line', x, y, w, h, strokeColor=color, points=[[0, 0], [w, h]], startBinding=None,
                endBinding=None, startArrowhead=None, endArrowhead=None)


def icon(x, y, name, size=24):
    return base('image', x, y, size, size, strokeColor='transparent', fileId='lucide-' + name, status='saved',
                scale=[1, 1], crop=None)


def wrap(s, n):
    out = []
    for para in s.split('\n'):
        out += textwrap.wrap(para, n) or ['']
    return '\n'.join(out)


def _bind(e, aid):
    e['boundElements'] = (e['boundElements'] or []) + [{'id': aid, 'type': 'arrow'}]


SIDES = {'r': (1, .5), 'l': (0, .5), 't': (.5, 0), 'b': (.5, 1)}


def arrow(a, sa, b, sb, color=BLACK):
    fa, fb = SIDES[sa], SIDES[sb]
    x1, y1 = a['x'] + a['width'] * fa[0], a['y'] + a['height'] * fa[1]
    x2, y2 = b['x'] + b['width'] * fb[0], b['y'] + b['height'] * fb[1]
    ar = base('arrow', x1, y1, abs(x2 - x1), abs(y2 - y1), strokeColor=color, points=[[0, 0], [x2 - x1, y2 - y1]],
              startBinding={'elementId': a['id'], 'fixedPoint': list(fa), 'mode': 'orbit'},
              endBinding={'elementId': b['id'], 'fixedPoint': list(fb), 'mode': 'orbit'},
              startArrowhead=None, endArrowhead='arrow', elbowed=False)
    _bind(a, ar['id']); _bind(b, ar['id'])
    return ar


def button(rx, y, label, primary=True):
    """right edge rx; returns (rect_or_text, x_left)"""
    w = round(tw(label, 14, 8) + 32)
    if primary:
        r = rect(rx - w, y, w, 36, stroke=BLACK, bg=BLACK)
        text(rx - w + 16, y + 9, label, 14, 8, '#ffffff')
        return r, rx - w
    tx = rx - tw(label, 14, 8)
    t = text(tx, y + 9, label, 14, 8)
    line(tx, y + 28, tw(label, 14, 8))
    return t, tx


class Card:
    """A state card. kind: drawer | chat | menu | plain"""

    def __init__(self, x, y, rows, w=390, kind='drawer', label=None, note=None):
        self.x, self.y, self.w = x, y, w
        self.btn, self.items = {}, {}
        pad = 16
        cx, cw = x + pad, w - 2 * pad
        stroke, bg = (BORDER, '#ffffff') if kind in ('drawer', 'menu') else (LG, '#f8f9fa')
        self.r = rect(x, y, w, 10, stroke, bg)
        cy = y + (32 if kind == 'drawer' else (0 if kind == 'menu' else 16))
        if kind == 'drawer':
            rect(x + w / 2 - 20, y + 12, 40, 4, LG, LG)
        for row in rows:
            k = row[0]
            if k == 'h':
                t = wrap(row[1], int(cw / 9.6)); text(cx, cy, t, 16, 8); cy += 20 * t.count('\n') + 26
            elif k == 'sub':
                text(cx, cy - 4, row[1], 14, 8, GRAY); cy += 24
            elif k == 'p':
                t = wrap(row[1], int(cw / 8.4)); text(cx, cy, t, 14, 8, row[2] if len(row) > 2 else BLACK)
                cy += 18 * (t.count('\n') + 1) + 10
            elif k in ('ai', 'me'):
                bw = min(cw - 40, 290)
                t = wrap(row[1], int((bw - 24) / 8.4)); n = t.count('\n') + 1
                bx = cx if k == 'ai' else cx + cw - bw
                rect(bx, cy, bw, 18 * n + 20, BORDER if k == 'me' else '#e9ecef', '#ffffff' if k == 'me' else '#e9ecef')
                text(bx + 12, cy + 10, t, 14, 8); cy += 18 * n + 32
            elif k in ('field', 'select'):
                if row[1]:
                    text(cx, cy, row[1], 14, 8, GRAY); cy += 22
                val, ph = row[2], (row[3] if len(row) > 3 else False)
                t = wrap(val, int((cw - 44) / 9.6)); n = t.count('\n') + 1
                f = rect(cx, cy, cw, 20 * n + 20, BORDER, '#ffffff')
                text(cx + 12, cy + 10, t, 16, 8, GRAY if ph else BLACK)
                if k == 'select':
                    icon(cx + cw - 32, cy + 10, 'chevron-down', 20)
                self.items[row[1] or val] = f
                cy += 20 * n + 36
            elif k == 'chips':
                xx = cx
                for c, sel in row[1]:
                    w2 = round(tw(c, 14, 8) + 24)
                    if xx + w2 > cx + cw:
                        xx = cx; cy += 44
                    ch = rect(xx, cy, w2, 32, BLACK if sel else BORDER, BLACK if sel else '#ffffff')
                    text(xx + 12, cy + 7, c, 14, 8, '#ffffff' if sel else BLACK)
                    self.items[c] = ch
                    xx += w2 + 8
                cy += 48
            elif k == 'radio':
                for c, sel in row[1]:
                    rect(cx, cy + 1, 18, 18, BLACK, BLACK if sel else '#ffffff')
                    t = text(cx + 30, cy, c, 16, 8); self.items[c] = t
                    cy += 32
                cy += 6
            elif k == 'toggle':
                text(cx, cy, row[1], 16, 8)
                sub = wrap(row[2], int((cw - 60) / 8.4)) if row[2] else ''
                if sub:
                    text(cx, cy + 24, sub, 14, 8, GRAY)
                on = row[3]
                rect(cx + cw - 40, cy, 40, 22, BLACK, BLACK if on else '#ffffff')
                rect(cx + cw - (20 if on else 38), cy + 3, 16, 16, BLACK if not on else '#ffffff', '#ffffff' if on else BLACK)
                cy += 24 + (18 * (sub.count('\n') + 1) if sub else 0) + 16
            elif k == 'person':
                rect(cx, cy, 40, 40, BORDER, LG)
                text(cx + 52, cy + (2 if row[2] else 10), row[1], 16, 8, row[3] if len(row) > 3 else BLACK)
                if row[2]:
                    text(cx + 52, cy + 24, row[2], 14, 8, GRAY)
                cy += 56
            elif k == 'path':
                xx = cx
                for i, (lab, st) in enumerate(row[1]):
                    rect(xx, cy, 32, 32, BORDER, LG if st != 'off' else '#ffffff')
                    text(xx, cy + 38, lab, 14, 8, BLACK if st == 'on' else GRAY)
                    if i < len(row[1]) - 1:
                        line(xx + 36, cy + 16, 44, 0, BLACK if st == 'on' else LG)
                    xx += 84
                cy += 70
            elif k == 'qr':
                q = rect(cx, cy, 96, 96, BLACK, '#ffffff')
                for (a, b) in ((6, 6), (62, 6), (6, 62)):
                    rect(cx + a, cy + b, 28, 28, BLACK, BLACK)
                rect(cx + 44, cy + 44, 12, 12, BLACK, BLACK)
                if len(row) > 1:
                    text(cx + 112, cy + 8, wrap(row[1], int((cw - 112) / 8.4)), 14, 8)
                cy += 112
            elif k == 'link':
                t = text(cx, cy, row[1], 14, 8); line(cx, cy + 19, tw(row[1], 14, 8))
                self.btn[row[1]] = t; cy += 32
            elif k == 'buttons':
                sec, pri = row[1], row[2]
                rx = cx + cw
                if pri:
                    b, rx = button(rx, cy, pri, True); self.btn[pri] = b; rx -= 16
                if sec:
                    b, _ = button(rx, cy, sec, False); self.btn[sec] = b
                cy += 52
            elif k == 'menu':
                for i, it in enumerate(row[1]):
                    if it == '-':
                        line(x, cy, w, 0, LG); continue
                    t = text(cx, cy + 14, it, 16, 8); self.items[it] = t; cy += 48
            elif k == 'gap':
                cy += row[1]
        self.h = cy - y + (0 if kind == 'menu' else 8)
        self.r['height'] = self.h
        if label:
            text(x, y + self.h + 6, label, 16, 5, ORANGE, 50)
        if note:
            text(x, y + self.h + 30, wrap(note, int(w / 8.6)), 16, 5, GRAY)

    @property
    def bottom(self):
        return self.y + self.h


def wbox(x, y, w, h, title):
    r = rect(x, y, w, h, BLUE, dashed=True)
    text(x + 16, y + 12, title, 18, 5, BLUE)
    return r


def _unused_ensure_icon_files(files):
    import os
    d = os.path.dirname(os.path.abspath(__file__))
    for n, white in (('arrow-up', True), ('map-pin', False), ('building-2', False), ('target', False)):
        s = open(os.path.join(d, n + '.svg')).read()
        s = s.replace('currentColor', '#ffffff' if white else '#1e1e1e')
        fid = 'lucide-' + n + ('-white' if white else '')
        files[fid] = {'id': fid, 'mimeType': 'image/svg+xml', 'created': NOW,
                      'dataURL': 'data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode()}
