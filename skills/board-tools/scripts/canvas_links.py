#!/usr/bin/env python3
"""Make element links jump on the local canvas, as they do on Excalidraw+.   canvas_links.py

The local canvas (npx mcp-excalidraw-server) gives Excalidraw no link handler: a click on
http://localhost:3000/?element=ID reloads the page instead of zooming to the element. This patches
the canvas's bundle so a click on any ?element= link whose element is on the canvas zooms to it.
It also adds ?go=NAME to the page: http://localhost:3000/?go=W09 (a box, W09.1 a state, S05 a page) opens
the canvas on the box labelled "W09 · …". Names survive a rebuild; element ids don't.
Idempotent; canvas.py runs it on every load (npx may download a fresh copy). Refresh the page after."""
import glob, os, re

MARK = '/*board-tools-jump*/'
ROOTS = ['~/.npm/_npx/*/node_modules/mcp-excalidraw-server/dist',  # npx copies
         '~/.local/share/excalidraw-mcp/node_modules/mcp-excalidraw-server/dist']  # the running server
REDIRECT = re.compile(r'!\((\w+)!=null&&\1\.defaultPrevented\)\)\{(let (\w+)=(\w+)\((\w+)\)\?"_self":"_blank")')


def jump(link_var):
    return (MARK + '{let u_;try{u_=new URL(%s,location.href)}catch(e_){}let i_=u_&&u_.searchParams.get("element"),'
            'e_=i_&&this.scene.getNonDeletedElementsMap().get(i_);if(e_){this.scrollToContent(e_,'
            '{fitToContent:!0,animate:!0});return}}' % link_var)


GO = """<script id="board-go">
(() => {
  const go = new URLSearchParams(location.search).get('go'); if (!go) return;
  let done = false; const real = window.fetch;
  window.fetch = (u, o) => { if (String(u).includes('/api/viewport/result') && JSON.parse(o.body).success) done = true; return real(u, o); };
  const find = els => {
    const t = els.find(e => e.type === 'text' && e.text.startsWith(go + ' ·')); if (!t) return;
    const near = els.filter(r => r.type === 'rectangle' && r.width > 100 && Math.abs(r.x - t.x) < 60 && (
      (t.y - r.y >= 0 && t.y - r.y < 60) || (t.y - r.y - r.height >= 0 && t.y - r.y - r.height < 25) || (r.y - t.y >= 0 && r.y - t.y < 45)));
    const big = near.sort((a, b) => b.width * b.height - a.width * a.height)[0];
    return big ? [t.id, big.id] : [t.id];
  };
  const tick = async () => {
    if (done) return;
    try {
      const ids = find((await (await real('/api/elements')).json()).elements);
      if (!ids) return console.warn('board-go: nothing named ' + go);
      real('/api/viewport', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ scrollToElementIds: ids, viewportZoomFactor: 0.9 }) });
    } catch (e) {}
    setTimeout(tick, 1500);
  };
  setTimeout(tick, 1000);
})();
</script>
"""  # ponytail: /api/viewport is broadcast, so every open tab of the canvas moves


def go_links(html):
    """index.html with the board-go script, replacing an older copy of it."""
    if '<script id="board-go">' in html:
        i = html.index('<script id="board-go">')
        html = html[:i] + html[html.index('</script>\n', i) + 10:]
    return html.replace('<script type="module"', GO + '<script type="module"', 1)


def patch():
    done = []
    for f in (f for d in ROOTS for f in glob.glob(os.path.expanduser(d + '/frontend/index.html'))):
        s = open(f).read()
        new = go_links(s)
        if new != s:
            open(f, 'w').write(new)
        done.append((f, 'go links'))
    for f in (f for d in ROOTS for f in glob.glob(os.path.expanduser(d + '/frontend/assets/index-*.js'))):
        s = open(f).read()
        if 'defaultPrevented' not in s or 'window.open(void 0' not in s:
            continue  # a code chunk without the link handler
        if MARK in s:
            done.append((f, 'already'))
            continue
        m = REDIRECT.search(s)
        if not m:
            done.append((f, 'pattern not found: links will reload the page'))
            continue
        s = s[:m.start(2)] + jump(m.group(5)) + s[m.start(2):]
        open(f, 'w').write(s)
        done.append((f, 'patched'))
    return done


if __name__ == '__main__':
    page = '<head><script type="module" src="a.js"></script>'
    once = go_links(page)
    assert once.count('<script id="board-go">') == 1 and go_links(once) == once and once.endswith(page[6:]), 'go_links'
    for f, r in patch() or [('-', 'no local canvas found')]:
        print(r, f)
