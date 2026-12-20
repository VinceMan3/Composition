// The lift library, behind its divider in the Notebook tab: every lift, the ones
// you have logged first. Tap one to see its whole story.

import { h, count, icon } from '../ui.js';
import * as log from '../log.js';

export function liftLibrary(ctx) {
  const { words, store } = ctx;
  const w = words.library;
  const data = store.get();

  // How many filed pages each lift is on.
  const pages = new Map();
  for (const page of data.pages) for (const entry of page.lifts) pages.set(entry.liftId, (pages.get(entry.liftId) || 0) + 1);
  const ordered = log.allLifts(data).sort((a, b) => (pages.get(b.id) || 0) - (pages.get(a.id) || 0) || a.name.localeCompare(b.name));

  const listEl = h('div', { class: 'pick-list bleed' });
  const search = h('input', {
    class: 'search',
    type: 'search',
    placeholder: w.searchPlaceholder,
    'aria-label': w.searchPlaceholder,
    autocomplete: 'off',
    value: ctx.state.libraryFind || '',
    onInput() { ctx.state.libraryFind = search.value; draw(); },
  });
  function draw() {
    const q = search.value.trim().toLowerCase();
    const shown = ordered.filter(l => !q || l.name.toLowerCase().includes(q) || (l.gear || '').toLowerCase().includes(q));
    listEl.replaceChildren(...shown.map(l => {
      const on = pages.get(l.id);
      const prev = on && log.lastTime(data, l.id);
      const best = prev && log.bestSet(prev);
      return h('button', {
        class: 'pick',
        type: 'button',
        'data-sound': 'none',
        onClick() { ctx.state.openLift = l.id; ctx.state.liftFrom = 'library'; ctx.go('lift'); },
      },
        h('span', { class: 'pick-name' }, l.name),
        h('span', { class: 'pick-last' }, on ? count(on, w.pages) : ''),
        h('span', { class: 'pick-meta' }, on && best ? `${words.today.lastTime}: ${log.setText(best, l)}` : on ? '' : w.never),
      );
    }));
  }
  draw();

  return [
    h('div', { class: 'head-block is-tight' },
      h('p', { class: 'kicker' }, w.kicker),
      h('h1', { class: 'heading' }, w.title),
    ),
    // The find box starts as a button with a magnifying glass, and opens when tapped.
    h('label', { class: 'find filed-find-box' }, icon('M10.5 17a6.5 6.5 0 1 1 0-13 6.5 6.5 0 0 1 0 13ZM15.3 15.3 20 20'),
      h('span', { class: 'find-word', 'aria-hidden': 'true' }, w.findButton), search),
    listEl,
  ];
}
