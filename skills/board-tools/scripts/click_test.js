// Click-through test of every element link (?element=) on an open Excalidraw tab: the local canvas or Excalidraw+.
// Run with the chrome-devtools tool evaluate_script, sourcePath = this file. The window must be >= 1280 px wide
// (resize_page first): below about 730 px Excalidraw acts as a phone and only the small link icon follows a link.
// Each distinct clickable is clicked once: one per (link, demo screen), and every table-of-contents line.
// It runs in batches so a call never times out: call again until "done" is true. Options, set before a run with
// a separate evaluate_script: window.CLICK_TEST = {batch: 60, restart: true, only: 'D64'}.
// A click passes when the view ends centred on the link's target, and nothing tried to open a page.
async () => {
  const opt = Object.assign({ batch: 60 }, window.CLICK_TEST || {});
  window.CLICK_TEST = {};
  if (window.innerWidth < 1280) return { error: 'window is ' + window.innerWidth + ' px wide: resize it to 1280 px or more' };
  const root = document.getElementById('root') || document.body;
  let app = window.__clickApp;
  if (!app || !app.scene) {
    const starts = [root, ...root.querySelectorAll('.excalidraw')];
    for (const node of starts) {
      const key = Object.keys(node).find(k => k.startsWith('__reactContainer') || k.startsWith('__reactFiber'));
      if (!key) continue;
      const stack = [node[key]];
      while (stack.length && !app) {
        const f = stack.pop();
        if (f && f.stateNode && f.stateNode.scrollToContent && f.stateNode.scene) app = f.stateNode;
        else if (f) { if (f.child) stack.push(f.child); if (f.sibling) stack.push(f.sibling); }
      }
      if (app) break;
    }
    if (!app) return { error: 'Excalidraw not found on this page' };
    window.__clickApp = app;
  }
  const map = app.scene.getNonDeletedElementsMap(), els = app.scene.getNonDeletedElements();
  const idOf = link => { try { return new URL(link, location.href).searchParams.get('element'); } catch (e) { return null; } };
  const centre = e => [e.x + e.width / 2, e.y + e.height / 2];
  const frames = els.filter(e => e.type === 'rectangle' && Math.round(e.width) === 390 && Math.round(e.height) === 844);
  const frameOf = e => { const [x, y] = centre(e); return frames.find(f => x >= f.x && x <= f.x + 390 && y >= f.y && y <= f.y + 844); };
  const numberOf = f => { if (!f) return null;  // the gray "D12 · …" line above a demo screen
    const t = els.find(e => e.type === 'text' && /^D\d+/.test(e.text) && Math.abs(e.x - f.x) < 4 && f.y - e.y > 0 && f.y - e.y < 50);
    return t ? t.text.split(' ')[0] : null; };

  if (opt.restart || !window.__clickPlan) {
    const groups = new Map();
    for (const e of els) {
      if (!e.link || !idOf(e.link)) continue;
      const f = frameOf(e);
      const k = e.link + '|' + (f ? f.id : e.id);
      if (!groups.has(k)) groups.set(k, { link: e.link, frame: f, members: [] });
      groups.get(k).members.push(e);
    }
    let plan = [...groups.values()];
    if (opt.only) plan = plan.filter(g => numberOf(g.frame) === opt.only);
    window.__clickPlan = plan; window.__clickNext = 0; window.__clickResults = [];
    window.__clickSaved = { scrollX: app.state.scrollX, scrollY: app.state.scrollY, zoom: app.state.zoom, viewModeEnabled: app.state.viewModeEnabled };
  }
  const plan = window.__clickPlan, results = window.__clickResults;
  const opened = [], realOpen = window.open;
  window.open = (...a) => { opened.push(a); return null; };  // a link that would leave the page is a failure
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const canvas = document.querySelector('canvas.interactive') || document.querySelectorAll('canvas')[1];
  try {
    const end = Math.min(plan.length, window.__clickNext + opt.batch);
    for (let i = window.__clickNext; i < end; i++) {
      const g = plan[i], target = map.get(idOf(g.link));
      const label = (g.members.find(m => m.type === 'text') || {}).text || g.members[0].type;
      const r = { from: numberOf(g.frame) || 'board', clickable: (label || '').split('\n')[0].slice(0, 40), source: g.members[0].id,
                  to: target ? (numberOf(target) || (target.type === 'rectangle' && Math.round(target.width) === 390 ? 'a screen' : (els.find(t => t.type === 'text' && t.fontSize === 36 && Math.abs(t.x - target.x - 40) < 5 && Math.abs(t.y - target.y - 30) < 5) || {}).text || target.id)) : 'missing ' + idOf(g.link) };
      if (!target) { r.ok = false; r.why = 'the target element is not on this board'; results.push(r); continue; }
      app.setState({ viewModeEnabled: true, zoom: { value: 1 }, selectedElementIds: {} });  // a selected element's link is not followed
      await wait(30);
      app.scrollToContent(g.members[0], { fitToContent: false, animate: false });  // the link test only sees what is on screen
      await wait(60);
      // a point on this clickable whose link is this link (not a button inside a linked card)
      let pt = null;
      for (const m of [...g.members].sort((a, b) => a.width * a.height - b.width * b.height)) {
        const [x, y] = centre(m);
        const hit = app.getElementLinkAtPosition({ x, y }, app.getElementAtPosition(x, y));
        if (hit && hit.link === g.link) { pt = [x, y, m]; break; }
      }
      if (!pt) { r.ok = false; r.why = 'covered: another link is on top of it'; results.push(r); continue; }
      app.scrollToContent(pt[2], { fitToContent: false, animate: false });
      await wait(60);
      const s = app.state, z = s.zoom.value;
      const o = { clientX: (pt[0] + s.scrollX) * z + s.offsetLeft, clientY: (pt[1] + s.scrollY) * z + s.offsetTop,
                  bubbles: true, cancelable: true, pointerId: 1, pointerType: 'mouse', button: 0, isPrimary: true };
      const before = opened.length;
      canvas.dispatchEvent(new PointerEvent('pointermove', o)); await wait(40);
      canvas.dispatchEvent(new PointerEvent('pointerdown', { ...o, buttons: 1 })); await wait(30);
      canvas.dispatchEvent(new PointerEvent('pointerup', o)); window.dispatchEvent(new PointerEvent('pointerup', o));
      let ok = false;
      for (let t = 0; t < 30 && !ok; t++) {  // the jump animates: wait until the view settles on the target
        await wait(100);
        const a = app.state, az = a.zoom.value, [tx, ty] = centre(target);
        const tol = 40 + 0.05 * Math.max(target.width, target.height);
        ok = Math.abs(-a.scrollX + a.width / az / 2 - tx) < tol && Math.abs(-a.scrollY + a.height / az / 2 - ty) < tol;
      }
      r.ok = ok && opened.length === before;
      if (!r.ok) r.why = opened.length > before ? 'tried to open ' + opened[opened.length - 1][0] + ' instead of jumping' : 'the view did not move to the target';
      results.push(r);
    }
    window.__clickNext = end;
  } finally {
    window.open = realOpen;
  }
  const done = window.__clickNext >= plan.length;
  if (done && window.__clickSaved) app.setState(window.__clickSaved);
  const failed = results.filter(r => !r.ok);
  return { done, clicked: results.length, of: plan.length, passed: results.length - failed.length, failed };
}
