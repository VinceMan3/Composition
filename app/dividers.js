// Paper dividers along the top of a page, like the tabbed sheets in a binder:
// one tab holds several short pages, and each opens on what you came for.
//
//   const parts = dividers(ctx, 'stats', [
//     { id: 'lifts', name: 'Lifts', draw: () => [heading, rows] },
//     ...
//   ]);
//   put(el, parts.bar, parts.body);
//   return { onShow: parts.sync };
//
// A part is drawn the first time it is opened. The notebook remembers which one
// was open, and how far down each one you were.

import { h } from './ui.js';

const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// Where each tab's dividers were left: { on: 'body', tops: { lifts: 120 } }
function left(state, key) {
  state.dividers = state.dividers || {};
  return state.dividers[key] = state.dividers[key] || { on: '', tops: {} };
}

// Open a tab at one of its dividers the next time it shows.
export function openAt(state, key, id) { left(state, key).on = id; }

export function dividers(ctx, key, parts) {
  const kept = left(ctx.state, key);
  if (!parts.some(p => p.id === kept.on)) kept.on = parts[0].id;
  const body = h('div', { class: 'divided' });
  const sheets = new Map();
  let shown = '';

  const tabs = parts.map((p, i) => h('button', {
    class: `divider is-${i + 1}`, type: 'button', role: 'tab', 'data-divider': p.id, 'aria-selected': 'false',
    onClick() { if (p.id === shown) scroller()?.scrollTo({ top: 0, behavior: still() ? 'auto' : 'smooth' }); else show(p.id, true); },
  }, p.name));
  const bar = h('div', { class: 'dividers', role: 'tablist' }, tabs);
  const scroller = () => body.closest('.page');

  function show(id, tapped) {
    const page = scroller();
    if (page && shown) kept.tops[shown] = page.scrollTop;
    kept.on = id;
    let sheet = sheets.get(id);
    if (!sheet) {
      sheet = h('section', { class: `divided-part is-${id}`, role: 'tabpanel' }, parts.find(p => p.id === id).draw());
      sheets.set(id, sheet);
      body.append(sheet);
    }
    for (const [name, s] of sheets) s.hidden = name !== id;
    for (const t of tabs) t.setAttribute('aria-selected', String(t.dataset.divider === id));
    if (page && shown) page.scrollTop = kept.tops[id] || 0;
    if (tapped && !still()) sheet.animate([{ transform: 'translateY(9px)', opacity: 0.25 }, { transform: 'none', opacity: 1 }], { duration: 130, easing: 'cubic-bezier(.2, .8, .3, 1)' });
    shown = id;
  }
  show(kept.on);

  return {
    bar,
    body,
    // Sent here from somewhere else, to a divider that is not the one showing.
    sync() { if (kept.on !== shown) show(kept.on); },
  };
}
