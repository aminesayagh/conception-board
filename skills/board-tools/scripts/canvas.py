#!/usr/bin/env python3
"""Load a rebuilt scene on the local canvas without losing what the user drew there.

  canvas.py load NEW --last LAST [--keep KEEP] [--now NOW]
      NEW   the scene just built; LAST the scene loaded on the canvas last time
      KEEP  the user's edits so far (default: user-edits.json beside NEW); grows with each run
      NOW   a canvas export already taken (default: export it now)
  canvas.py edits LAST [--now NOW]     only list what the user changed since LAST

An edit is an element added, changed (sig() differs: canvas noise is ignored) or deleted on the
canvas since LAST was loaded. Every edit is stored in KEEP and applied to every later build, so a
divider drawn once survives all rebuilds. To drop an edit, remove it from KEEP."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from scene import load, save, sig

CLI = ['npx', '-y', 'mcp-excalidraw-server']


def export():
    out = tempfile.mktemp(suffix='.excalidraw')
    subprocess.run(CLI + ['export', '--out', out], check=True, capture_output=True)
    return out


def edits(last, now):
    L = {e['id']: e for e in load(last)['elements']}
    N = {e['id']: e for e in load(now)['elements']}
    added = [e for i, e in N.items() if i not in L and not e.get('isDeleted')]
    changed = [e for i, e in N.items() if i in L and not e.get('isDeleted') and not L[i].get('isDeleted')
               and sig(e) != sig(L[i])]
    deleted = [i for i, e in L.items() if not e.get('isDeleted') and (i not in N or N[i].get('isDeleted'))]
    return added, changed, deleted


def arg(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def main(a):
    if a[0] == 'edits':
        ad, ch, de = edits(a[1], arg(a, '--now') or export())
        for e in ad: print('added  ', e['type'], e['id'], repr((e.get('text') or '')[:40]))
        for e in ch: print('changed', e['type'], e['id'], repr((e.get('text') or '')[:40]))
        for i in de: print('deleted', i)
        return
    new, last = a[1], arg(a, '--last')
    keep_path = arg(a, '--keep', os.path.join(os.path.dirname(os.path.abspath(new)), 'user-edits.json'))
    keep = json.load(open(keep_path)) if os.path.exists(keep_path) else {'elements': {}, 'deleted': []}
    ad, ch, de = edits(last, arg(a, '--now') or export())
    for e in ad + ch:
        keep['elements'][e['id']] = e
    keep['deleted'] = sorted(set(keep['deleted']) | set(de))
    json.dump(keep, open(keep_path, 'w'), ensure_ascii=False, indent=1)

    d = load(new)
    by = {e['id']: k for k, e in enumerate(d['elements'])}
    n_add = n_rep = n_del = 0
    for i, e in keep['elements'].items():
        if i in by:
            d['elements'][by[i]] = e; n_rep += 1
        else:
            d['elements'].append(e); n_add += 1
    gone = set(keep['deleted']) - set(keep['elements'])
    before = len(d['elements'])
    d['elements'] = [e for e in d['elements'] if e['id'] not in gone]
    n_del = before - len(d['elements'])
    save(d, new)
    import canvas_links  # element links jump on the canvas, not reload it
    canvas_links.patch()
    r = subprocess.run(CLI + ['import', new, '--replace'], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    print('new edits: %d added, %d changed, %d deleted · applied: %d kept, %d replaced, %d removed · loaded %s'
          % (len(ad), len(ch), len(de), n_add, n_rep, n_del, new))


if __name__ == '__main__':
    main(sys.argv[1:])
