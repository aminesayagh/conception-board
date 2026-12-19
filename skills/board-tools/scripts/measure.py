"""Real text width for Excalidraw text, from the fonts the app uses (Excalifont = 5, Comic Shanns = 8).
Library: from measure import width, wrap, size.  CLI: measure.py FAMILY SIZE "text"
Runs with: uv run --with fonttools,brotli python (fontTools + brotli)."""
import glob, os, sys
from functools import lru_cache
from fontTools.ttLib import TTFont

FONTS = os.path.join(os.path.dirname(__file__), '..', 'fonts')
DIRS = {5: 'Excalifont', 8: 'ComicShanns'}
LINE = {5: 1.25, 8: 1.25}  # Excalidraw line height per family


@lru_cache(None)
def _advances(fam):
    """char -> advance in em. The app splits each font into files by character range."""
    adv = {}
    for f in sorted(glob.glob(os.path.join(FONTS, DIRS[fam], '*.woff2'))):
        t = TTFont(f)
        upm, hm = t['head'].unitsPerEm, t['hmtx'].metrics
        for cp, g in t.getBestCmap().items():
            adv.setdefault(chr(cp), hm[g][0] / upm)
    return adv


def width(text, size, fam=5):
    """Width in px of the widest line."""
    a = _advances(fam)
    fallback = a.get('M', 0.6)  # ponytail: unknown glyph (emoji) counted as an M
    return max(sum(a.get(c, fallback) for c in line) for line in text.split('\n')) * size


def size(text, size_, fam=5):
    """(width, height) as Excalidraw stores them."""
    return width(text, size_, fam), len(text.split('\n')) * size_ * LINE[fam]


def wrap(text, max_w, size_, fam=5):
    """Wrap at spaces so no line is wider than max_w; keeps explicit line breaks."""
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split(' '):
            t = (line + ' ' + w) if line else w
            if line and width(t, size_, fam) > max_w:
                out.append(line); line = w
            else:
                line = t
        out.append(line)
    return '\n'.join(out)


if __name__ == '__main__':
    if len(sys.argv) == 4:
        print(round(width(sys.argv[3], float(sys.argv[2]), int(sys.argv[1])), 1))
    else:  # self-check
        assert width('ab', 16) > width('a', 16) > 0
        assert width('a\nabc', 16) == width('abc', 16)
        assert wrap('one two three', width('one two', 16) + 1, 16) == 'one two\nthree'
        print('ok')
