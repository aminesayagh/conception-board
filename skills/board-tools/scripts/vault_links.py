#!/usr/bin/env python3
"""Rewrite a board's element links for an Obsidian vault copy, or back for the local canvas.

  vault_links.py FILE            ?element=ID links (local canvas or Excalidraw+), or vault links to another name -> [[FILE_NAME#^ID]]
                                 (run it on the vault file itself: the name used is FILE's own)
  vault_links.py FILE --local    [[...#^ID]] -> http://localhost:3000/?element=ID (before loading on the canvas)

The Obsidian Excalidraw plugin follows [[file#^ID]] by zooming to element ID of that drawing.
FILE is rewritten in place; a copy is kept as FILE.bak first. Prints the count of links rewritten."""
import json, os, re, shutil, sys

ELEMENT = re.compile(r'[?&]element=([\w-]+)')
VAULT = re.compile(r'^\[\[[^\]#]*#\^([\w-]+)\]\]$')
LOCAL = 'http://localhost:3000/?element=%s'


def rewrite(els, name, local=False):
    n = 0
    for e in els:
        link = e.get('link') or ''
        m = VAULT.match(link) if local else (ELEMENT.search(link) or VAULT.match(link))  # vault links get this file's name
        if m:
            e['link'] = LOCAL % m.group(1) if local else '[[%s#^%s]]' % (name, m.group(1))
            n += 1
    return n


def main(a):
    path, local = a[0], '--local' in a
    d = json.load(open(path))
    n = rewrite(d['elements'], os.path.basename(path), local)
    shutil.copy2(path, path + '.bak')
    json.dump(d, open(path, 'w'), ensure_ascii=False)
    print('%d links rewritten (%s), backup %s.bak' % (n, 'local' if local else 'vault', path))


if __name__ == '__main__':
    if a := sys.argv[1:]:
        main(a)
    else:  # self-check
        els = [{'link': 'http://localhost:3000/?element=abc'}, {'link': 'https://app.excalidraw.com/s/W/S?element=x-1'}, {'link': 'https://site.com'}]
        assert rewrite(els, 'b.excalidraw') == 2 and els[0]['link'] == '[[b.excalidraw#^abc]]' and els[1]['link'] == '[[b.excalidraw#^x-1]]'
        assert rewrite([{'link': '[[old.excalidraw#^q]]'}], 'b.excalidraw') == 1
        assert rewrite(els, 'b.excalidraw', local=True) == 2 and els[0]['link'] == LOCAL % 'abc' and els[2]['link'] == 'https://site.com'
        print('ok')
