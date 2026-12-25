"""Tests for demo.py: swap placement and the typed-screen count. Builds in memory, writes no file.
run: uv run --offline --no-project --with fonttools,brotli python -B test_demo.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demo

BOARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'board.excalidraw')


def build(story, scene=None):
    for d in (demo.ROWS, demo.SCREENS, demo.CAT, demo.SCR, demo.BY_ID):
        d.clear()
    demo.USED.clear(); demo.W.ELS.clear()
    if scene is None:
        scene = json.load(open(BOARD))
    with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as f:
        f.write("row('t')\n" + story)
    try:
        return demo.build(scene, f.name)
    finally:
        os.unlink(f.name)


def frame(out):  # the screen's frame, drawn first among the demo's elements
    return next(e for e in out['elements'] if (e.get('customData') or {}).get('boardDemo') and e['type'] == 'rectangle'
                and e['width'] == demo.SCR_W and e['height'] == demo.SCR_H)


def demo_els(out):
    return [e for e in out['elements'] if (e.get('customData') or {}).get('boardDemo')]


# left=0: the bar sits at the screen's x, not narrowed, and nothing full-width of S22 survives in the band
out, _ = build("screen('a', 'User', copy='S22', swap=[('W50.4', 722, 122, 0)])\n")
fr = frame(out)
x0, y0 = fr['x'], fr['y']
bar = [e for e in demo_els(out) if e['type'] == 'rectangle' and e['x'] == x0 and e['width'] == demo.SCR_W and e is not fr
       and e['y'] >= y0 + 700]
assert len(bar) == 1, 'bar at x offset 0, 390 wide: %r' % [(e['x'] - x0, e['width']) for e in bar]
band = (x0 - 1, y0 + 722 - 2, x0 + demo.SCR_W + 1, y0 + 722 + 122 + 2)
inband = [e for e in demo_els(out) if e is not fr and e is not bar[0] and demo.CATALOG.inside(demo.CATALOG.box(e), band)
          and e['y'] < bar[0]['y']]
assert not inband, 'S22 elements left in the widened band: %d' % len(inband)

# default 3-tuple: the state still lands at x + 16
out, _ = build("screen('a', 'User', copy='S22', swap=[('W14.2', 594)])\n")
fr = frame(out)
st = [e for e in demo_els(out) if e['x'] == fr['x'] + 16 and e['y'] == fr['y'] + 594 and e['type'] == 'rectangle']
assert st, 'the state is at x + 16, top + 594'

# A custom left offset clears only the old content under the state, not its neighbors.
demo.W.ELS.clear()
demo.W.rect(0, 0, 390, 844)
demo.W.text(0, -20, 'S01 · Sample', 16, 5)
demo.W.text(18, 130, 'Left remains')
demo.W.text(320, 130, 'Right')
demo.W.text(170, 130, 'Replace this')
demo.W.rect(500, 0, 160, 80)
demo.W.text(514, 14, 'New menu')
demo.W.text(500, 82, 'W01.1 · menu', 16, 5, demo.W.ORANGE)
out, _ = build("screen('a', 'User', copy='S01', swap=[('W01.1', 100, 80, 140)])\n",
               {'elements': list(demo.W.ELS)})
labels = {e['text'] for e in demo_els(out) if e['type'] == 'text'}
assert {'Left remains', 'Right', 'New menu'} <= labels, labels
assert 'Replace this' not in labels, labels

# a state too wide for another left is an error naming the screen
try:
    build("screen('a', 'User', copy='S22', swap=[('W50.4', 722, 122, 100)])\n")
    raise AssertionError('no error for an overflowing left')
except SystemExit as e:
    assert 'screen a' in str(e) and 'W50.4' in str(e), e

# A board rebuilds from its own saved state (#45). A saved board can hold each text at its real font width,
# narrower than the drawn estimate ("Send a reminder": 126.4 -> 115.5 px): the narrowed state keeps its buttons.
STORY = "screen('a', 'User', copy='S22', swap=[('W14.2', 594)])\n"
build(STORY)
first = sorted(demo.SCREENS[0]['reg'])
saved = json.load(open(BOARD))
for e in saved['elements']:
    if e['type'] == 'text':
        e['width'] = round(demo.tw(e['text'], e['fontSize'], e['fontFamily']), 1)
out, _ = build(STORY, saved)
build(STORY, out)
again = sorted(demo.SCREENS[0]['reg'])
assert 'Send a reminder' in first and again == first, 'clickables %r, after a re-measured save %r' % (first, again)

# scroll (#40): content between the header (top 64) and the footer (bottom 72) moves up; a box cut by that band is
# cropped to it, anything else it cuts is dropped; the header and the footer stay as drawn
def rel(out):
    fr = frame(out)
    return fr, sorted((e['type'], round(e['x'] - fr['x']), round(e['y'] - fr['y']), round(e['width']), round(e['height']),
                       e.get('text', '').split('\n')[0])
                      for e in demo_els(out) if e is not fr and e['y'] >= fr['y'])
fr0, flat = rel(build("screen('a', 'User', copy='S22')\n")[0])
fr1, scrolled = rel(build("screen('a', 'User', copy='S22', scroll=40)\n")[0])
bars = lambda els: [e for e in els if e[2] + e[4] <= 64 or e[2] >= 844 - 72]
assert bars(scrolled) == bars(flat) and bars(flat), 'header and footer unchanged'
content = [e for e in scrolled if e not in bars(scrolled)]
assert content and all(64 <= e[2] and e[2] + e[4] <= 844 - 72 for e in content), content
assert ('text', 84, 2217 - 1988 - 40, 244, 52, 'Hello! I am Ana.') in content, content  # 40 px higher
assert ('rectangle', 16, 64, 358, 506) == content[0][:5], 'the 510 px background, cut by 4 px, is cropped: %r' % (content[0],)
assert ('text', 44, 2114 - 1988 - 40, 270, 70, 'Welcome to Example! Ana') in content
_, more = rel(build("screen('a', 'User', copy='S22', scroll=70)\n")[0])
assert not [e for e in more if e[5].startswith('Welcome')], 'a text cut by the band is dropped'
assert ('rectangle', 32, 64, 286, 73) in [e[:5] for e in more], 'its bubble is cropped'

# tabs come from the story (#41): two invented tabs, the named one in black, each clickable by its label,
# on the typed footer and in the catalog that copied screens use
out, rep = build("TABS = [('Projects', 'folder'), ('Tasks', 'list-checks')]\n"
                 "screen('a', 'User', ('home', 'Tasks'), ('tabs', 'Tasks'), links={'Projects': 'b', 'Tasks': 'a', '+': 'b'})\n"
                 "screen('b', 'User', ('home', 'Projects'), ('tabs', 'Projects'), links={'Tasks': 'a', 'Projects': 'b', '+': 'a'})\n")
assert ('D01', 'Projects', 'D02') in rep['links'] and ('D02', 'Tasks', 'D01') in rep['links'], rep['links']
tab = {(e['text'], e['strokeColor']) for e in demo.SCREENS[0]['els'] if e['type'] == 'text' and e['text'] in ('Projects', 'Tasks')}
assert {('Tasks', demo.BLACK), ('Projects', demo.GRAY)} <= tab, tab
assert {'lucide-folder', 'lucide-list-checks'} <= {e.get('fileId') for e in demo.SCREENS[0]['els']}
found = demo.CATALOG.clickables(demo.SCREENS[0]['els'])
assert {'Projects', 'Tasks'} <= set(found) and all(len(found[k]) == 2 for k in ('Projects', 'Tasks')), sorted(found)

# _typed: a typed page with a state drawer is typed; a copy is not; a typed menu on a copy is typed
assert demo._typed(dict(copy=None, header=('home', 'x'), footer=None, blocks=[], drawer=('state', 'W13.1'), menu=None))
assert not demo._typed(dict(copy='S22', header=None, footer=None, blocks=[], drawer=('state', 'W13.1'), menu=None))
assert demo._typed(dict(copy=None, header=('home', 'x'), footer=None, blocks=[('state', 'W53.1')], drawer=None, menu=['a']))
assert demo._typed(dict(copy='S22', header=None, footer=None, blocks=[], drawer=None, menu=['a']))
print('ok')
