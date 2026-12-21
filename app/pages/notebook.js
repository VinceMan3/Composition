// The notebook. Behind its first divider: this week, then every filed page,
// newest on top, under a heading for each month. Tap one to open it. Once there
// are a few pages, a box at the top finds them by name or by a lift on them.
// Behind the second: the lift library (library.js).

import { h, put, count, art, icon, framedSketch } from '../ui.js';
import { niceDate, findCardio, findLift } from '../log.js';
import { weekStrip, weekOf } from '../week.js';
import { dividers } from '../dividers.js';
import { liftLibrary } from './library.js';

export function render(el, ctx) {
  const w = ctx.words.notebook;
  const parts = dividers(ctx, 'notebook', [
    { id: 'pages', name: w.dividers.pages, draw: () => filedPages(ctx) },
    { id: 'library', name: w.dividers.library, draw: () => liftLibrary(ctx) },
  ]);
  put(el, parts.bar, parts.body, art('coffee-ring.png', 'coffee coffee-low', 330, 330));
  return { onShow: parts.sync };
}

function filedPages(ctx) {
  const { words, store } = ctx;
  const w = words.notebook;
  const data = store.get();
  const pages = [...data.pages].reverse();
  const open = page => { ctx.state.openPage = page.id; ctx.state.fixing = false; ctx.go('page'); };

  const row = page => {
    const sets = page.lifts.reduce((n, entry) => n + entry.sets.length, 0);
    const cardio = (page.cardio || []).map(c => findCardio(c.kindId).name.toLowerCase());
    const meta = [page.lifts.length && count(page.lifts.length, words.count.lift), sets && count(sets, words.count.set), ...cardio].filter(Boolean).join(' · ');
    return h('button', {
      class: 'filed-row',
      type: 'button',
      'data-sound': 'none',
      onClick: () => open(page),
      'aria-label': `${niceDate(page.date)}: ${page.title}, ${meta}`,
    },
      h('span', { class: 'filed-day' }, niceDate(page.date).split(' ')[0], h('b', null, String(Number(page.date.slice(8))))),
      h('span', { class: 'filed-title' }, page.title),
      h('span', { class: 'filed-meta' }, meta),
      h('span', { class: 'filed-open' }, w.open),
    );
  };

  // What a search looks through: the page's name and the names of its lifts.
  const words_of = page => [page.title, ...page.lifts.map(entry => findLift(data, entry.liftId).name),
    ...(page.cardio || []).map(c => findCardio(c.kindId).name)].join(' ').toLowerCase();

  const list = h('div', { class: 'filed-list' });
  function draw() {
    const q = (ctx.state.notebookFind || '').trim().toLowerCase();
    const shown = q ? pages.filter(page => q.split(/\s+/).every(bit => words_of(page).includes(bit))) : pages;
    if (!shown.length) {
      list.replaceChildren(h('p', { class: 'hand filed-none' }, q ? w.findNone : w.empty),
        ...(q ? [] : [h('p', { class: 'quiet' }, w.emptyNote), h('a', { class: 'btn empty-go', href: '#today' }, w.emptyButton)]));
      return;
    }
    const out = [];
    let month = '';
    for (const page of shown) {
      const m = page.date.slice(0, 7);
      if (m !== month) {
        month = m;
        const inMonth = shown.filter(p => p.date.startsWith(m)).length;
        const name = new Date(`${m}-01T12:00:00`).toLocaleDateString('en-US', m.slice(0, 4) === String(new Date().getFullYear()) ? { month: 'long' } : { month: 'long', year: 'numeric' });
        out.push(h('p', { class: 'filed-month' }, h('span', null, name), h('span', { class: 'filed-month-n' }, count(inMonth, w.pageCount))));
      }
      out.push(row(page));
    }
    list.replaceChildren(...out);
  }
  draw();

  const findBox = pages.length > 5 && h('input', {
    class: 'search filed-find',
    type: 'search',
    placeholder: w.findPlaceholder,
    'aria-label': w.findPlaceholder,
    value: ctx.state.notebookFind || '',
    onInput(e) { ctx.state.notebookFind = e.target.value; draw(); },
  });
  // The find box starts as a button with a magnifying glass, and opens when tapped.
  const find = findBox && h('label', { class: 'find filed-find-box' },
    icon('M10.5 17a6.5 6.5 0 1 1 0-13 6.5 6.5 0 0 1 0 13ZM15.3 15.3 20 20'), h('span', { class: 'find-word', 'aria-hidden': 'true' }, w.findButton), findBox);

  return [
    framedSketch('sketch-side-triceps.webp', w.figure),
    h('div', { class: 'head-block beside-fig' },
      h('p', { class: 'kicker' }, w.week.label),
      h('h1', { class: 'heading' }, count(weekOf(data).filter(d => d.pages.length).length, [w.week.day, w.week.days])),
      find || null,
    ),
    weekStrip(data, w.week, open),
    list,
  ];
}
