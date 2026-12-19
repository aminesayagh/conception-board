#!/usr/bin/env python3
"""Turn navigation gaps and review findings into issue drafts, for the user to approve.

  issue_drafts.py OUT.json [--demo REPORT.demo.json] [--findings FINDINGS.json] [--project NAME]

FINDINGS.json: [{"title", "goal" (Simplicity|Consistency), "where", "now", "proposal",
                 "type" (Improvement|Bug|Feature|Question), "focus" (Deep focus|Light focus)}]
Demo gaps are grouped by clickable, so one issue covers "the bell leads nowhere" on every screen.
A screen with no way in is one issue each. Drafts are Backlog, one type label and one Focus label.
Claude then checks each title for a duplicate in the tracker and creates the approved ones."""
import json, re, sys
from collections import defaultdict


def body(what, why, todo, notes):
    return ('%s\n\n%s\n\n**To decide:** %s\n\n+++ Agent notes\n\n%s\n\n+++' % (what, why, todo, notes)).strip()


def from_demo(rep):
    out, by = [], defaultdict(list)
    for g in rep.get('gaps', []):
        m = re.match(r'(D\d+) \((.*?)\): "(.*)" leads nowhere drawn', g)
        if m:
            by[m.group(3)].append('%s (%s)' % (m.group(1), m.group(2)))
    for lab, screens in by.items():
        out.append({'title': 'Demo: "%s" leads nowhere' % lab, 'type': 'Question', 'focus': 'Deep focus',
                    'description': body('In the clickable demo, "%s" can be tapped but no screen shows what happens next.' % lab,
                                        'A business owner clicking through falls into a hole here.',
                                        'what it opens, or remove it from these screens.',
                                        'Screens: ' + ', '.join(screens))})
    for o in rep.get('no_way_in', []):
        out.append({'title': 'Demo: no way in to %s' % o.split(' ')[0], 'type': 'Question', 'focus': 'Deep focus',
                    'description': body('Nothing in the demo leads to screen %s.' % o,
                                        'If the app has no way in either, the person never sees it.',
                                        'which button or event opens it.', 'Screen: ' + o)})
    return out


def from_findings(fs):
    return [{'title': f['title'], 'type': f.get('type', 'Improvement'), 'focus': f.get('focus', 'Deep focus'),
             'description': body('%s: %s' % (f['where'], f['now']), 'Goal: %s.' % f.get('goal', 'Simplicity'),
                                 f['proposal'], 'From the wireframe review.')} for f in fs]


if __name__ == '__main__':
    a = sys.argv[1:]
    drafts = []
    if '--demo' in a:
        drafts += from_demo(json.load(open(a[a.index('--demo') + 1])))
    if '--findings' in a:
        drafts += from_findings(json.load(open(a[a.index('--findings') + 1])))
    project = a[a.index('--project') + 1] if '--project' in a else None
    for d in drafts:
        d.update(state='Backlog', project=project, labels=[d.pop('type'), d.pop('focus')])
    json.dump(drafts, open(a[0], 'w'), indent=1, ensure_ascii=False)
    for i, d in enumerate(drafts, 1):
        print('%2d. %s  [%s]' % (i, d['title'], ', '.join(d['labels'])))
