#!/usr/bin/env python3
"""Publish a local preview to an Excalidraw+ board, safely, in two steps.

  publish.py SCENE_ID PREVIEW [--base BASE] [--delete-missing] [--apply]

Without --apply it only reads the live board and says what it would send (a dry run).
  1. Saves a dated backup of the live board (backups/ beside PREVIEW).
  2. Diffs PREVIEW against the live board: new, changed, unchanged (sig(), canvas noise ignored).
     --base: the live board the preview was built from. An element changed on Excalidraw+ since then,
     and changed in the preview too, is a conflict: it is not sent, and is listed.
     Live elements missing from the preview are listed; --delete-missing deletes them.
  3. PATCH: changed elements get the live version + 1, a new nonce and timestamp; square corners.
     A new frame is sent first, alone: the API refuses elements whose frame it doesn't hold yet.
  4. Reads the board back and matches each new element to the id the server gave it
     (by type, position and text), then rewrites every ?element= link to the new ids: second PATCH.
  Links to the local canvas (http://localhost:3000/?element=…) are rewritten to this board first.
  5. Checks the board: every link to this board, arrow binding, bound element and text container
     points to an element that exists. Writes PREVIEW.publish.json.
The API key is read from ~/.config/excalidraw/api-key and never printed."""
import copy, datetime, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from scene import load, save, sig, bump, live

API = 'https://api.excalidraw.com/api/v1/scenes/%s/content'
LOCAL = re.compile(r'^https?://(localhost|127\.0\.0\.1)(:\d+)?/?\?element=')
TO_PLUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'excalidraw-skill', 'scripts', 'to-plus.py')


def setting(name):  # env var EXCALIDRAW_<NAME> first, then ~/.config/excalidraw/<name>
    v = os.environ.get('EXCALIDRAW_' + name.upper().replace('-', '_'))
    return v.strip() if v else open(os.path.expanduser('~/.config/excalidraw/' + name)).read().strip()


def call(scene_id, method='GET', body=None):
    key = setting('api-key')
    req = urllib.request.Request(API % scene_id, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        sys.exit('Excalidraw+ refused the %s (%d): %s' % (method, e.code, e.read().decode()[:600]))


def plus(preview):
    """The preview as the API accepts it (bindings, sizes, files, square corners)."""
    out = tempfile.mktemp(suffix='.json')
    subprocess.run([sys.executable, TO_PLUS, preview, out, '--sharp'], check=True, capture_output=True)
    return load(out)


def key(e):
    return e['type'], round(e['x']), round(e['y']), (e.get('originalText') or e.get('text') or '')[:40]


def check(d, scene_id):
    els = {e['id']: e for e in live(d['elements'])}
    bad = []
    for e in els.values():
        for m in re.finditer(r'/%s\?element=([\w-]+)' % scene_id, e.get('link') or ''):
            if m.group(1) not in els: bad.append('link of %s to missing %s' % (e['id'], m.group(1)))
        for b in ('startBinding', 'endBinding'):
            t = (e.get(b) or {}).get('elementId')
            if t and t not in els: bad.append('%s of arrow %s to missing %s' % (b, e['id'], t))
        for b in e.get('boundElements') or []:
            if b['id'] not in els: bad.append('%s lists missing bound %s' % (e['id'], b['id']))
        if e.get('containerId') and e['containerId'] not in els:
            bad.append('text %s in missing container %s' % (e['id'], e['containerId']))
    return bad


def main(a):
    scene_id, preview = a[0], a[1]
    apply, del_missing = '--apply' in a, '--delete-missing' in a
    base = {e['id']: e for e in load(a[a.index('--base') + 1])['elements']} if '--base' in a else None

    now = call(scene_id)
    bdir = os.path.join(os.path.dirname(os.path.abspath(preview)), 'backups')
    os.makedirs(bdir, exist_ok=True)
    bfile = os.path.join(bdir, 'live-%s-%s.excalidraw' % (scene_id, datetime.datetime.now().strftime('%Y%m%d-%H%M%S')))
    save(now, bfile)

    L = {e['id']: e for e in now['elements']}
    P = plus(preview)
    ws = setting('workspace')
    board = 'https://app.excalidraw.com/s/%s/%s' % (ws, scene_id)
    for e in P['elements']:  # links to the local canvas become links to this board
        e['link'] = LOCAL.sub(board + '?element=', e['link']) if e.get('link') else e.get('link')
    for e in P['elements']:  # the API refuses customData: null
        if e.get('customData') is None:
            e.pop('customData', None)
        if e['type'] in ('line', 'arrow'):  # the API refuses a line or arrow without them (null is fine)
            e.setdefault('startBinding', None)
            e.setdefault('endBinding', None)
    new, changed, same, conflicts = [], [], 0, []
    for e in P['elements']:
        l = L.get(e['id'])
        if l is None:
            if not e.get('isDeleted'): new.append(e)
        elif sig(l) == sig(e):
            same += 1
        elif base is not None and e['id'] in base and sig(base[e['id']]) != sig(l):
            conflicts.append(e['id'])
        else:
            changed.append(bump(copy.deepcopy(e), l.get('version', 1)))
    pids = {e['id'] for e in P['elements']}
    missing = [e for e in live(now['elements']) if e['id'] not in pids and (base is None or e['id'] in base)]
    if del_missing:
        changed += [bump(dict(e, isDeleted=True)) for e in missing]
    for e in new:
        bump(e, 0)
    files = {k: v for k, v in P.get('files', {}).items() if k not in now.get('files', {})
             and any(e.get('fileId') == k for e in new + changed)}
    rep = {'backup': bfile, 'new': len(new), 'changed': len(changed), 'unchanged': same, 'conflicts': conflicts,
           'missing_from_preview': len(missing), 'deleted': len(missing) if del_missing else 0, 'files': len(files)}
    print('backup %s\nnew %d · changed %d · unchanged %d · conflicts %d · live-only %d%s · files %d'
          % (bfile, len(new), len(changed), same, len(conflicts), len(missing),
             ' (deleted)' if del_missing else ' (kept)', len(files)))
    if not apply:
        print('dry run: nothing sent. Add --apply to publish.')
        return
    # A new frame goes first, alone: the API refuses elements whose frameId it doesn't hold yet.
    frames = [e for e in new if e['type'] == 'frame']
    if frames:
        call(scene_id, 'PATCH', {'elements': frames, 'files': {}})
        held = {e['id'] for e in live(call(scene_id)['elements'])}
        if any(f['id'] not in held for f in frames):
            sys.exit('a new frame was not kept under its id: nothing else sent; publish again')
        new = [e for e in new if e['type'] != 'frame']
    if new or changed:
        try:
            call(scene_id, 'PATCH', {'elements': new + changed, 'files': files})
        except SystemExit:
            if frames:  # the frame is live, alone: say so, so the next build reuses it instead of adding another
                print('the new frame(s) %s are live but empty: rebuild on the live board, reusing them'
                      % ', '.join(f.get('name') or f['id'] for f in frames), file=sys.stderr)
            raise
    new = frames + new

    after = call(scene_id)
    A = {e['id']: e for e in live(after['elements'])}
    fresh = {}
    for e in A.values():
        if e['id'] not in L:
            fresh.setdefault(key(e), []).append(e['id'])
    idmap, lost = {}, []
    for e in new:
        if e['id'] in A:
            continue  # the server kept the id
        got = fresh.get(key(e))
        if got:
            idmap[e['id']] = got.pop(0)
        else:
            lost.append(e['id'])
    fix = []
    for e in A.values():
        link = e.get('link') or ''
        m = re.search(r'\?element=([\w-]+)', link)
        if m and m.group(1) in idmap:
            fix.append(bump(dict(e, link=link.replace(m.group(1), idmap[m.group(1)])), e.get('version', 1)))
    if fix:
        call(scene_id, 'PATCH', {'elements': fix, 'files': {}})
    if idmap:  # the preview takes the server's ids, so a later publish doesn't send them again
        d = load(preview)
        for e in d['elements']:
            e['id'] = idmap.get(e['id'], e['id'])
            for k in ('containerId', 'frameId'):
                if e.get(k):
                    e[k] = idmap.get(e[k], e[k])
            for k in ('startBinding', 'endBinding'):
                if e.get(k):
                    e[k]['elementId'] = idmap.get(e[k]['elementId'], e[k]['elementId'])
            for bnd in e.get('boundElements') or []:
                bnd['id'] = idmap.get(bnd['id'], bnd['id'])
            m = re.search(r'\?element=([\w-]+)', e.get('link') or '')
            if m and m.group(1) in idmap:
                e['link'] = e['link'].replace(m.group(1), idmap[m.group(1)])
        save(d, preview)
    final = call(scene_id)
    bad = check(final, scene_id)
    rep.update({'renamed': len(idmap), 'unmatched_new': lost, 'links_rewritten': len(fix), 'problems': bad})
    json.dump(rep, open(preview + '.publish.json', 'w'), indent=1)
    print('renamed %d · links rewritten %d · unmatched %d · problems %d' % (len(idmap), len(fix), len(lost), len(bad)))
    for b in bad[:20]:
        print('  ', b)


if __name__ == '__main__':
    main(sys.argv[1:])
