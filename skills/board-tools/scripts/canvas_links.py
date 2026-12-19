#!/usr/bin/env python3
"""Make element links jump on the local canvas, as they do on Excalidraw+.   canvas_links.py

The local canvas (npx mcp-excalidraw-server) gives Excalidraw no link handler: a click on
http://localhost:3000/?element=ID reloads the page instead of zooming to the element. This patches
the canvas's bundle so a click on any ?element= link whose element is on the canvas zooms to it.
Idempotent; canvas.py runs it on every load (npx may download a fresh copy). Refresh the page after."""
import glob, os, re

MARK = '/*board-tools-jump*/'
REDIRECT = re.compile(r'!\((\w+)!=null&&\1\.defaultPrevented\)\)\{(let (\w+)=(\w+)\((\w+)\)\?"_self":"_blank")')


def jump(link_var):
    return (MARK + '{let u_;try{u_=new URL(%s,location.href)}catch(e_){}let i_=u_&&u_.searchParams.get("element"),'
            'e_=i_&&this.scene.getNonDeletedElementsMap().get(i_);if(e_){this.scrollToContent(e_,'
            '{fitToContent:!0,animate:!0});return}}' % link_var)


def patch():
    done = []
    pats = ['~/.npm/_npx/*/node_modules/mcp-excalidraw-server/dist/frontend/assets/index-*.js',  # npx copies
            '~/.local/share/excalidraw-mcp/node_modules/mcp-excalidraw-server/dist/frontend/assets/index-*.js']  # the running server
    for f in (f for p in pats for f in glob.glob(os.path.expanduser(p))):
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
    for f, r in patch() or [('-', 'no local canvas found')]:
        print(r, f)
