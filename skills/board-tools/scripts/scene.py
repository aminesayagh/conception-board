"""Shared helpers for the board tools: load and save scenes, compare elements, boxes."""
import json, random, time


def load(path):
    d = json.load(open(path))
    d.setdefault('files', {})
    return d


def save(d, path):
    json.dump(d, open(path, 'w'), ensure_ascii=False)


def live(els):
    return [e for e in els if not e.get('isDeleted')]


def sig(e):
    """What a person would call a change. Ignores what the local canvas or the server rewrites on
    its own: versions, nonces, z-index keys, corner rounding, text widths, binding details, wraps."""
    r = lambda v: round(v or 0)
    s = [e['type'], r(e.get('x')), r(e.get('y')), r(e.get('angle', 0) * 100), e.get('strokeColor'),
         e.get('backgroundColor'), e.get('fillStyle'), e.get('strokeWidth'), e.get('strokeStyle'),
         e.get('opacity'), e.get('link') or None, bool(e.get('isDeleted')), e.get('fileId'),
         tuple(e.get('groupIds') or ())]
    if e['type'] == 'text':
        s += [e.get('originalText') or e.get('text'), e.get('fontSize'), e.get('fontFamily'), e.get('containerId')]
    elif not e.get('points'):  # a line's size is its points
        s += [r(e.get('width')), r(e.get('height'))]
    if e.get('points'):
        s.append(tuple((r(p[0]), r(p[1])) for p in e['points']))
    return tuple(s)


def bump(e, version=None):
    """Mark an element as changed so the higher version wins the server's merge."""
    e['version'] = (version if version is not None else e.get('version', 1)) + 1
    e['versionNonce'] = random.randint(1, 2 ** 31 - 1)
    e['updated'] = int(time.time() * 1000)
    return e


def box(e):
    """(x1, y1, x2, y2), arrows and lines included."""
    if e.get('points'):
        xs = [e['x'] + p[0] for p in e['points']]; ys = [e['y'] + p[1] for p in e['points']]
        return min(xs), min(ys), max(xs), max(ys)
    return e['x'], e['y'], e['x'] + e['width'], e['y'] + e['height']


def inside(a, b, tol=0.5):
    """Box a is inside box b."""
    return a[0] >= b[0] - tol and a[1] >= b[1] - tol and a[2] <= b[2] + tol and a[3] <= b[3] + tol


def overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 0.5 and min(a[3], b[3]) - max(a[1], b[1]) > 0.5


def is_phone(e):
    return e['type'] == 'rectangle' and round(e['width']) == 390 and round(e['height']) == 844
