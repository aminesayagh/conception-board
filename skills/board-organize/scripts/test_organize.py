"""Self-check: python3 test_organize.py  (no board needed)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import organize as O


def el(t, x, y, w, h, **kw):
    e = dict(id='%s%d%d' % (t, x, y), type=t, x=x, y=y, width=w, height=h, strokeColor='#1e1e1e', strokeStyle='solid',
             index='a%d%d' % (x, y), version=1)
    e.update(kw)
    return e


def board():
    els = []
    for i, n in enumerate(('Alpha', 'Beta')):
        x = i * 3000
        els += [el('rectangle', x, 0, 2000, 800, strokeColor='#868e96', strokeStyle='dashed'),
                el('text', x + 40, 30, 200, 45, fontSize=36, fontFamily=5, text=n, originalText=n),
                el('rectangle', x + 100, 200, 390, 400)]
    els.append(el('rectangle', x + 2300, 100, 300, 300))        # beside Beta: belongs to it
    els.append(el('rectangle', 2500, 0, 2, 9000))                 # a divider taller than any box: stays
    els.append(el('text', 0, 99999, 10, 10, text='d', customData={'boardDemo': True}))  # demo: untouched
    return {'elements': els, 'files': {}}


def run(scene):
    O.ELS.clear(); O.OLD.clear()
    plan = {'columns': [{'title': '1 · A', 'subtitle': '', 'items': [['Alpha', None]]},
                        {'title': '2 · B', 'subtitle': '', 'items': [['Beta', '2.1']]}]}
    return O.organize(copy.deepcopy(scene), plan)[0]


first = run(board())
second = run(first)
pos = lambda s: {e['id']: (e['x'], e['y'], e['width'], e['height'], e.get('text'), e.get('link')) for e in s['elements']}
assert pos(first) == pos(second), 'a re-run must change nothing'
f = {e['id']: e for e in first['elements']}
assert (f['rectangle25000']['x'], f['rectangle25000']['y']) == (2500, 0), 'the divider must stay'
assert f['text099999']['y'] == 99999, 'demo elements must stay'
beta = next(e for e in first['elements'] if e.get('text') == '2.1 · Beta')
assert f['rectangle5300100']['x'] - beta['x'] == 5300 - 3040, 'an element beside its box moves with it'
print('ok')
