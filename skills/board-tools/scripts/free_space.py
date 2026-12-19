#!/usr/bin/env python3
"""Where the next drawing can go on a board, so coordinates are never guessed.

  free_space.py SCENE_ID|FILE --size WxH [--near FRAME_NAME|x,y] [--margin 200]

Reads the live board (read-only GET) or a local .excalidraw file. Tries, in order: right of the
anchor on its row, below it, then the end of its row, then below the whole board. Keeps the first
spot that overlaps no live element (margin included), snapped to 10 px. Prints one JSON line:
  {"x": .., "y": .., "width": .., "height": .., "beside": "..", "side": "right"}
Without --near, the anchor is the right-most frame of the top row of frames.
ponytail: checks the obvious spots only, not a packing search; a --in FRAME option can come later."""
import argparse, json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from scene import live


def boxes(els):
    out = []
    for e in live(els):
        if e.get('points'):  # arrows and lines: their points, not only x and y
            xs = [e['x'] + p[0] for p in e['points']]
            ys = [e['y'] + p[1] for p in e['points']]
            out.append((min(xs), min(ys), max(xs), max(ys)))
        else:
            out.append((e['x'], e['y'], e['x'] + e.get('width', 0), e['y'] + e.get('height', 0)))
    return out


def find(els, w, h, near=None, m=200):
    taken = boxes(els)
    frames = [e for e in live(els) if e['type'] == 'frame']
    snap = lambda v: math.ceil(v / 10) * 10  # up: never closer than the margin
    if near and ',' in near and not any(f.get('name') == near for f in frames):
        ax, ay = map(float, near.split(','))
        anchor = {'x': ax, 'y': ay, 'width': 0, 'height': 0, 'name': near}
    elif near:
        found = [f for f in frames if f.get('name') == near]
        if not found:
            sys.exit('No frame named %r. Frames: %s' % (near, ', '.join(sorted(f.get('name') or '?' for f in frames))))
        anchor = found[0]
    else:
        top = min(f['y'] for f in frames)
        anchor = max((f for f in frames if f['y'] == top), key=lambda f: f['x'] + f['width'])
    ax, ay, aw, ah = anchor['x'], anchor['y'], anchor['width'], anchor['height']
    row = [b for b in taken if b[1] < ay + max(ah, h) and b[3] > ay]  # what shares the anchor's row
    candidates = [
        ('right', ax + aw + m, ay),
        ('below', ax, ay + ah + m),
        ('end of row', max(b[2] for b in row) + m if row else ax + aw + m, ay),
        ('below the board', min(b[0] for b in taken), max(b[3] for b in taken) + m),
    ]
    for side, x, y in candidates:
        # A spot on the anchor's row keeps its exact top, so frames line up.
        x, y = snap(x), (y if side in ('right', 'end of row') else snap(y))
        if all(x + w + m <= a or x >= c + m or y + h + m <= b or y >= d + m for a, b, c, d in taken):
            return {'x': x, 'y': y, 'width': w, 'height': h, 'beside': anchor.get('name'), 'side': side}
    raise AssertionError('unreachable: below the board is always free')


def demo():
    els = [{'type': 'frame', 'name': 'A', 'x': 0, 'y': 0, 'width': 100, 'height': 100},
           {'type': 'rectangle', 'x': 250, 'y': 0, 'width': 50, 'height': 50}]
    assert find(els, 100, 100, 'A', 100)['side'] == 'below', 'something sits right of A'
    assert find(els[:1], 100, 100, 'A', 100) == {'x': 200, 'y': 0, 'width': 100, 'height': 100,
                                                  'beside': 'A', 'side': 'right'}
    arrow = {'type': 'arrow', 'x': 0, 'y': 150, 'points': [[0, 0], [150, 300]]}
    assert find(els + [arrow], 100, 100, 'A', 100)['side'] == 'end of row', 'an arrow takes room too'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('scene', nargs='?')
    p.add_argument('--size', help='WxH')
    p.add_argument('--near')
    p.add_argument('--margin', type=float, default=200)
    p.add_argument('--demo', action='store_true')
    a = p.parse_args()
    if a.demo:
        demo()
        return print('ok')
    w, h = map(float, a.size.lower().split('x'))
    if os.path.exists(a.scene):
        els = json.load(open(a.scene))['elements']
    else:
        from publish import call
        els = call(a.scene)['elements']
    print(json.dumps(find(els, w, h, a.near, a.margin)))


if __name__ == '__main__':
    main()
