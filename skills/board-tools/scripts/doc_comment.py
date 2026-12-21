#!/usr/bin/env python3
"""Margin comments of the Obsidian "Document Comments" plugin (v0.1.19), in its own inline format:
  <!--c:ID-->quoted text<!--/c:ID-->   ...end of the block...   <!--co:ID by:Claude at:ISO status:open quote:"..."
  Claude (ISO): text
  Ana (ISO): an answer
  -->
  doc_comment.py list FILE...                          open threads: answered (waits for Claude), waiting for the user
  doc_comment.py add FILE --quote Q --text T           a new question on the words Q (once in the file)
  doc_comment.py reply FILE ID --text T [--resolve]    a reply; --resolve sets status:resolved
  doc_comment.py [--check]                             self-check
Library: add(s, quote, text), threads(s), reply(s, id, text, resolve=False)."""
import argparse, datetime, random, re, string, sys

ALPHA = string.ascii_lowercase + string.digits
BLOCK = re.compile(r'<!--co:([a-z0-9]+) ([^\n]*)\n(.*?)\n?-->', re.S)
MESSAGE = re.compile(r'^(.+?) \((\d{4}-\d\d-\d\dT[^)]*)\): (.*)$')
ZWS = '--\u200b>'


def _end_of_block(s, i):  # the plugin's ir(): the end of the paragraph or list that holds position i
    n = s.find('\n', i)
    if n < 0:
        return len(s)
    while True:
        j = s.find('\n', n + 1)
        j = len(s) if j < 0 else j
        if s[n + 1:j].strip() == '':
            return n
        n = j
        if n == len(s):
            return n


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def _esc(t):
    return t.replace('-->', ZWS).replace('\\', '\\\\').replace('\r', '\\r').replace('\n', '\\n')


def _unesc(t):
    t = re.sub(r'\\(.)', lambda m: {'n': '\n', 'r': '\r'}.get(m.group(1), m.group(1)), t)
    return t.replace(ZWS, '-->')


def add(s, quote, text, author='Claude'):
    # Comment blocks repeat their quote in the header: search the document text only, outside them.
    text_only = re.sub(r'<!--co:.*?-->', lambda m: '\0' * len(m.group()), s, flags=re.S)
    assert text_only.count(quote) == 1, 'quote must occur once: %r (%d)' % (quote, text_only.count(quote))
    used = set(re.findall(r'<!--c:([a-z0-9]+)-->', s))
    cid = next(c for c in (''.join(random.choice(ALPHA) for _ in range(5)) for _ in range(1000)) if c not in used)
    at = _now()
    i = text_only.index(quote)
    s = s[:i] + '<!--c:%s-->' % cid + quote + '<!--/c:%s-->' % cid + s[i + len(quote):]
    end = _end_of_block(s, s.index('<!--/c:%s-->' % cid))
    q = re.sub(r'\s+', ' ', quote).replace('"', "'").replace('-->', ZWS).strip()
    block = '\n<!--co:%s by:%s at:%s status:open quote:"%s"\n%s (%s): %s\n-->' % (cid, author, at, q, author, at, _esc(text))
    return s[:end] + block + s[end:]


def threads(s):
    out = []
    for m in BLOCK.finditer(s):
        status = re.search(r'\bstatus:(\S+)', m.group(2))
        quote = re.search(r'\bquote:"([^"]*)"', m.group(2))
        msgs = [MESSAGE.match(line) for line in m.group(3).split('\n') if line.strip()]
        out.append(dict(id=m.group(1), status=status.group(1) if status else 'open',
                        quote=quote.group(1).replace(ZWS, '-->') if quote else '',
                        messages=[(g.group(1), g.group(2), _unesc(g.group(3))) for g in msgs if g]))
    return out


def reply(s, cid, text, author='Claude', resolve=False):
    m = next((m for m in BLOCK.finditer(s) if m.group(1) == cid), None)
    assert m, 'no comment %r' % cid
    head = re.sub(r'\bstatus:\S+', 'status:resolved', m.group(2)) if resolve else m.group(2)
    body = m.group(3).rstrip('\n')
    block = '<!--co:%s %s\n%s\n%s (%s): %s\n-->' % (cid, head, body, author, _now(), _esc(text))
    return s[:m.start()] + block + s[m.end():]


def answered(t):  # the user wrote last: the thread waits for Claude
    return bool(t['messages']) and t['messages'][-1][0] != 'Claude'


def _selfcheck():
    doc = 'Intro.\n\n* UC-1 — one\n* UC-2 — two "x"\n\nNext.\n'
    out = add(doc, 'two "x"', 'Q1 — why?')
    assert out.count('<!--c:') == 1 and '\n<!--co:' in out
    assert out.index('<!--co:') < out.index('Next.') and out.index('<!--co:') > out.index('UC-2')
    text = 'Q2 — a\\b\nline two --> end'
    out = add(out, 'one', text)
    t1, t2 = threads(out)
    assert t1['quote'] == "two 'x'" and t1['status'] == 'open' and t1['messages'][0][0] == 'Claude'
    assert t2['messages'][0][2] == text and '-->' not in out.split('<!--co:')[2].split('\n-->')[0]
    assert not answered(t2)
    out = reply(out, t2['id'], 'Yes, \\n and all', author='Ana')
    t2 = threads(out)[1]
    assert answered(t2) and t2['messages'][1][:1] == ('Ana',) and t2['messages'][1][2] == 'Yes, \\n and all'
    out = reply(out, t2['id'], 'Done: changed.', resolve=True)
    t1, t2 = threads(out)
    assert t2['status'] == 'resolved' and len(t2['messages']) == 3 and not answered(t2)
    assert t1['status'] == 'open' and len(t1['messages']) == 1 and out.count('<!--c:') == 2
    once = add('Pick one.\n\nNext.\n', 'one', 'Q1 - which?')
    twice = add(once, 'one', 'Q2 - why?')  # 'one' is also in Q1's quote header: a second question on it still works
    assert [t['quote'] for t in threads(twice)] == ['one', 'one'] and twice.index('Next.') > twice.rindex('<!--co:')
    print('ok')


def _list(path):
    ts = [t for t in threads(open(path, encoding='utf-8', newline='').read()) if t['status'] == 'open']
    print(path)
    for title, group in (('answered (waits for Claude)', [t for t in ts if answered(t)]),
                         ('waiting for the user', [t for t in ts if not answered(t)])):
        print('  %s: %d' % (title, len(group)))
        for t in group:
            print('    %s  "%s"' % (t['id'], t['quote']))
            for author, at, text in t['messages']:
                print('      %s (%s): %s' % (author, at, text.replace('\n', '\n        ')))


def main(argv):
    if not argv or argv == ['--check']:
        return _selfcheck()
    p = argparse.ArgumentParser(prog='doc_comment.py')
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list').add_argument('files', nargs='+')
    a = sub.add_parser('add')
    a.add_argument('file'); a.add_argument('--quote', required=True); a.add_argument('--text', required=True)
    r = sub.add_parser('reply')
    r.add_argument('file'); r.add_argument('id'); r.add_argument('--text', required=True)
    r.add_argument('--resolve', action='store_true')
    o = p.parse_args(argv)
    if o.cmd == 'list':
        for f in o.files:
            _list(f)
        return
    s = open(o.file, encoding='utf-8', newline='').read()
    s = add(s, o.quote, o.text) if o.cmd == 'add' else reply(s, o.id, o.text, resolve=o.resolve)
    open(o.file, 'w', encoding='utf-8', newline='').write(s)


if __name__ == '__main__':
    main(sys.argv[1:])
