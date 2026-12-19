"""Turn the demo of a board into one clickable HTML file, to try the app on a phone or a laptop.

  to_html.py BOARD.excalidraw DEMO.json OUT.html

BOARD is the board with its demo (built by board-demo), DEMO.json the report board-demo wrote
beside it ({"screens": {"D01": {"frame": id}}, ...}). Each demo screen becomes one page: every
element inside its phone frame, plus its number line above it, drawn at the same place. Every
link to a screen becomes a link to that page. Stdlib only; the fonts are embedded, so the file
works offline and can be sent as is.
"""
import base64, glob, html, json, os, sys

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
FAMILY = {5: 'Excalifont', 8: 'ComicShanns'}
BAND = 60  # px above the frame that holds the screen's number line (the feature title sits higher)


def font_faces():
    css, stacks = [], {}
    for fam, d in FAMILY.items():
        names = []
        for i, f in enumerate(sorted(glob.glob(os.path.join(FONTS, d, '*.woff2')))):
            # ponytail: each file is a subset, so each gets its own family and the stack falls through them
            n = '%s%d' % (d, i)
            names.append("'%s'" % n)
            b64 = base64.b64encode(open(f, 'rb').read()).decode()
            css.append('@font-face{font-family:"%s";src:url(data:font/woff2;base64,%s) format("woff2")}' % (n, b64))
        stacks[fam] = ','.join(names) + ',cursive'
    return '\n'.join(css), stacks


def color(c):
    return 'transparent' if not c or c == 'transparent' else c


def box(e, x0, y0):
    s = 'left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx;' % (e['x'] - x0, e['y'] - y0, e['width'], e['height'])
    if e.get('opacity', 100) != 100:
        s += 'opacity:%.2f;' % (e['opacity'] / 100)
    if e.get('angle'):
        s += 'transform:rotate(%.4frad);' % e['angle']
    return s


def element(e, x0, y0, files, stacks, target):
    t, s = e['type'], box(e, x0, y0)
    if t in ('rectangle', 'ellipse', 'diamond'):
        sc = color(e.get('strokeColor'))
        if sc != 'transparent':
            s += 'border:%spx %s %s;' % (e.get('strokeWidth', 1), e.get('strokeStyle', 'solid'), sc)
        s += 'background:%s;' % color(e.get('backgroundColor'))
        if t == 'ellipse':
            s += 'border-radius:50%;'
        elif e.get('roundness'):
            s += 'border-radius:%dpx;' % min(16, e['width'] / 4, e['height'] / 4)
        inner = ''
    elif t == 'text':
        s += 'font-size:%spx;line-height:%s;font-family:%s;color:%s;text-align:%s;white-space:pre;' % (
            e['fontSize'], e.get('lineHeight', 1.25), stacks.get(e.get('fontFamily'), 'sans-serif'),
            color(e.get('strokeColor')), e.get('textAlign', 'left'))
        inner = html.escape(e.get('text', ''))
    elif t == 'image':
        f = files.get(e.get('fileId'))
        inner = '<img src="%s" alt="">' % f['dataURL'] if f else ''
    elif t in ('line', 'arrow'):
        # ponytail: no arrowheads, the demo draws only plain lines; add them if a demo needs arrows
        pts = ' '.join('%.1f,%.1f' % (px, py) for px, py in e['points'])
        dash = {'dashed': '8 6', 'dotted': '2 4'}.get(e.get('strokeStyle'), '')
        inner = ('<svg><polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/></svg>'
                 % (pts, color(e.get('strokeColor')), e.get('strokeWidth', 1), dash))
    else:
        return ''
    if target:
        return '<a class="e" href="#%s" style="%s">%s</a>' % (target, s, inner)
    return '<div class="e" style="%s">%s</div>' % (s, inner)


def build(board, report):
    els = [e for e in board['elements'] if not e.get('isDeleted') and (e.get('customData') or {}).get('boardDemo')]
    E = {e['id']: e for e in board['elements'] if not e.get('isDeleted')}
    by_frame = {v['frame']: k for k, v in report['screens'].items()}
    files = board.get('files', {})
    faces, stacks = font_faces()
    pages, index = [], []
    for key, v in report['screens'].items():
        f = E[v['frame']]
        x0, y0, x1, y1 = f['x'], f['y'] - BAND, f['x'] + f['width'], f['y'] + f['height']
        inside = [e for e in els if x0 <= e['x'] + e['width'] / 2 <= x1 and y0 <= e['y'] + e['height'] / 2 <= y1]
        body = []
        for e in inside:  # board order is z-order
            link = e.get('link') or ''
            target = by_frame.get(link.split('element=')[-1]) if 'element=' in link else None
            body.append(element(e, x0, y0, files, stacks, target))
        cap = next((e['text'] for e in inside if e['type'] == 'text' and e['text'].startswith(key)), key)
        index.append('<li><a href="#%s">%s</a></li>' % (key, html.escape(cap)))
        pages.append('<section id="%s"><nav><a href="javascript:history.back()">← Back</a> <a href="#index">All screens</a></nav>'
                     '<div class="phone" style="width:%.0fpx;height:%.0fpx">%s</div></section>'
                     % (key, f['width'], f['height'] + BAND, ''.join(body)))
    first = next(iter(report['screens']))
    return TEMPLATE % {'faces': faces, 'pages': '\n'.join(pages), 'index': ''.join(index), 'first': first}


TEMPLATE = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Demo</title>
<style>
%(faces)s
body{margin:0;background:#fff;font-family:system-ui,sans-serif}
section{display:none;padding:8px 0}
section:target{display:block}
nav{text-align:center;font-size:14px;margin-bottom:4px}
nav a{color:#868e96;margin:0 8px;text-decoration:none}
.phone{position:relative;margin:0 auto;transform-origin:top center}
.e{position:absolute;box-sizing:border-box;display:block;text-decoration:none;color:inherit;overflow:visible}
a.e{cursor:pointer}
div.e{pointer-events:none}
.e img{width:100%%;height:100%%;display:block}
.e svg{position:absolute;left:0;top:0;width:1px;height:1px;overflow:visible}
#index ul{columns:16em;padding:16px 32px}
#index li{margin:4px 0}
</style></head><body>
<section id="index"><nav><b>All screens</b></nav><ul>%(index)s</ul></section>
%(pages)s
<script>
if(!location.hash)location.hash='%(first)s';
function fit(){document.querySelectorAll('.phone').forEach(p=>{const s=Math.min(1,(innerHeight-40)/p.offsetHeight,innerWidth/p.offsetWidth);p.style.transform='scale('+s+')'})}
addEventListener('resize',fit);addEventListener('hashchange',fit);fit();
</script>
</body></html>
'''

if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    board, report = (json.load(open(p)) for p in sys.argv[1:3])
    open(sys.argv[3], 'w').write(build(board, report))
    print('%s: %d screens' % (sys.argv[3], len(report['screens'])))
