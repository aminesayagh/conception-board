"""Self-check: python -B test_catalog.py (synthetic board, no external service)."""
import contextlib, io

import catalog


def state_label(id, text, x, y):
    return dict(id=id, type='text', text=text, x=x, y=y, width=120, height=16, strokeColor='#f08c00')


def test_only_warn_for_state_ids_with_no_card():
    elements = [
        state_label('legend', 'W01.1 · example', 700, 200),
        dict(id='card', type='rectangle', x=0, y=0, width=180, height=60, strokeStyle='solid'),
        state_label('real', 'W01.1 · ready', 0, 65),
        state_label('missing-first', 'W02.1 · missing', 200, 200),
        state_label('missing-again', 'W02.1 · repeated sample', 400, 200),
    ]

    for scene in (elements, list(reversed(elements))):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            states = catalog.states(scene)
        assert states['W01.1']['card'] == 'card', states
        assert 'W02.1' not in states, states
        assert err.getvalue() == 'no card found for: W02.1\n', err.getvalue()


def test_underlined_link_after_a_re_measured_save():
    # a saved board can hold a text at its real font width, ~9 % under the drawn one; the underline keeps its length (#45)
    text = dict(id='t', type='text', text='Need help?', x=0, y=0, width=161.7, height=17.5, strokeColor='#1e1e1e')
    under = dict(id='u', type='line', x=0, y=19, width=176.4, height=0)
    assert 'Need help?' in catalog.clickables([text, under])
    divider = dict(under, id='d', width=358)  # a divider under a text is not an underline
    assert 'Need help?' not in catalog.clickables([text, divider])


if __name__ == '__main__':
    test_only_warn_for_state_ids_with_no_card()
    test_underlined_link_after_a_re_measured_save()
    print('ok')
