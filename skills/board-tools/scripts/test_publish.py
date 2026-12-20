"""Self-check: python3 test_publish.py  (no board needed: the Excalidraw+ API is faked)"""
import contextlib, io, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import publish as P


def el(t, i, **kw):
    e = dict(id=i, type=t, x=0, y=0, width=100, height=100, strokeColor='#1e1e1e', version=1)
    e.update(kw)
    return e


def run(preview_els, refuse_second_patch=False):
    """Publish preview_els to an empty fake board; returns the PATCH bodies and what went to stderr."""
    board, patches = {'elements': [], 'files': {}}, []

    def call(scene_id, method='GET', body=None):
        if method == 'GET':
            return json.loads(json.dumps(board))
        patches.append(body)
        if refuse_second_patch and len(patches) == 2:
            sys.exit('Excalidraw+ refused the PATCH (400): test')
        board['elements'] += body['elements']
        return {}

    P.call, P.setting = call, lambda name: 'ws'
    P.plus = lambda preview: {'elements': json.loads(json.dumps(preview_els)), 'files': {}}
    with tempfile.TemporaryDirectory() as d:
        preview = os.path.join(d, 'preview.excalidraw')
        json.dump({'elements': preview_els, 'files': {}}, open(preview, 'w'))
        err, exited = io.StringIO(), False
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            try:
                P.main(['scene', preview, '--apply'])
            except SystemExit:
                exited = True
    return patches, err.getvalue(), exited


def test_line_and_arrow_get_null_bindings():
    patches, _, _ = run([el('arrow', 'a1', points=[[0, 0], [50, 0]]), el('line', 'l1', points=[[0, 0], [0, 50]]),
                         el('rectangle', 'r1')])
    sent = {e['id']: e for e in patches[0]['elements']}
    for i in ('a1', 'l1'):
        assert 'startBinding' in sent[i] and sent[i]['startBinding'] is None, sent[i]
        assert 'endBinding' in sent[i] and sent[i]['endBinding'] is None, sent[i]
    assert 'startBinding' not in sent['r1']


def test_existing_binding_is_kept():
    patches, _, _ = run([el('rectangle', 'r1'),
                         el('arrow', 'a1', points=[[0, 0], [50, 0]], startBinding={'elementId': 'r1'})])
    a = next(e for e in patches[0]['elements'] if e['id'] == 'a1')
    assert a['startBinding'] == {'elementId': 'r1'} and a['endBinding'] is None


def test_refused_patch_names_the_live_empty_frame():
    patches, err, exited = run([el('frame', 'f1', name='2 · Sign in'), el('rectangle', 'r1', frameId='f1')],
                               refuse_second_patch=True)
    assert exited and len(patches) == 2
    assert 'live but empty' in err and '2 · Sign in' in err, err


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'):
            f()
    print('ok')
