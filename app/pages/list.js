// Every muscle, written on paper. From the garage, tapping one sends the
// notebook down to him with that muscle's card up. (A phone that can't draw him
// has the same list on its Map page; see map.js.)

import { h, count } from '../ui.js';
import { GROUPS, PARTS, training, heatStep } from '../muscles.js';

// The list itself. onPick(part id) is called with the one tapped.
export function muscleList(words, onPick) {
  return [h('p', { class: 'map-list-hint' }, words.listHint), ...GROUPS.map(g => {
    const parts = PARTS.filter(p => p.group === g.id);
    return h('section', { class: 'map-group' },
      h('h2', { class: 'label map-group-name' }, g.name, parts.length > 1 && h('span', { class: 'map-group-count' }, ` · ${count(parts.length, words.parts)}`)),
      h('div', { class: 'map-parts' }, parts.map(p => h('button', {
        class: 'chip map-part',
        type: 'button',
        'data-sound': 'none',
        'data-part': p.id,
        'aria-pressed': 'false',
        onClick() { onPick(p.id); },
      }, p.name))),
    );
  })];
}

// This week: each muscle shows its sets and its shade. sets: part id -> how many.
export function shadeList(el, words, sets) {
  for (const b of el.querySelectorAll('.map-part')) {
    const n = sets ? sets(b.dataset.part) : 0, step = heatStep(n);
    if (step) b.dataset.heat = String(step); else delete b.dataset.heat;
    b.querySelector('.map-part-sets')?.remove();
    if (sets) b.append(h('span', { class: 'map-part-sets' }, ` · ${count(Math.round(n * 10) / 10, words.sets)}`));
  }
}

export function render(el, ctx) {
  const w = ctx.words.map;
  const kept = ctx.state.map || {};
  const train = training(ctx.store.get());
  const list = h('div', { class: 'map-onpaper' }, muscleList(w, id => { ctx.state.pick = id; ctx.go('map'); }));
  if (kept.week) { list.classList.add('is-week'); shadeList(list, w, id => train.get(id).week); }
  if (kept.part) list.querySelector(`[data-part="${kept.part}"]`)?.setAttribute('aria-pressed', 'true');
  el.append(h('p', { class: 'kicker' }, w.kicker), h('h1', { class: 'heading' }, w.listTitle), list);
}
