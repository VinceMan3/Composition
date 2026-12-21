// The cover of the notebook: the name plate, today's verse, a gold plate with how
// far along you are, and a small card that takes you to today's page. The stickers
// are on the back cover (app/stickerboard.js).

import { h, put, count, shortDate } from '../ui.js';
import { BIG_THREE, dateKey } from '../log.js';
import { bests } from '../strength.js';
import { unitOf, show } from '../units.js';
import { VERSES } from '../../content/verses.js';

// One verse a day, working down the list. It changes at midnight.
export function verseFor(date = new Date()) {
  const day = Math.floor(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86400000);
  return VERSES[day % VERSES.length];
}

// What the gold plate says. With a squat, a bench and a deadlift in the notebook,
// it is what the three add up to (really lifted, the way the clubs count it) and
// how far it is to the next club. Until then it counts the pages filed.
const CLUBS = [1000, 1250, 1500];
const PAGE_MARKS = [1, 10, 25, 50, 100, 200, 300, 500, 1000];
export function plateFor(data, words) {
  const w = words.cover, unit = unitOf(data);
  const three = BIG_THREE.map(id => bests(data, id).top);
  if (three.every(Boolean)) {
    const total = three.reduce((a, b) => a + b, 0), next = CLUBS.find(c => total < c);
    return {
      label: w.plateTotal, n: show(total, unit), unit,
      share: next ? total / next : 1,
      note: next ? w.plateToClub.replace('{n}', `${show(next - total, unit)} ${unit}`).replace('{club}', next.toLocaleString('en-US')) : w.plateTopClub,
    };
  }
  const n = data.pages.length, next = PAGE_MARKS.find(m => n < m);
  return {
    label: w.platePages, n: String(n), unit: words.count.page[n === 1 ? 0 : 1], share: next ? n / next : 1,
    note: !n ? w.plateFirst : next ? w.plateToPages.replace('{n}', String(next - n)).replace('{mark}', String(next)) : '',
  };
}

export function render(el, ctx) {
  const { words, store } = ctx;
  const w = words.cover;
  const data = store.get();
  const verse = verseFor();

  // The card at the bottom follows what is going on today.
  let card;
  if (data.draft) {
    card = { label: w.goingLabel, title: data.draft.title, note: `${count(data.draft.lifts.length, words.count.lift)} ${w.goingNote}`, button: w.goingButton };
  } else {
    const last = data.pages[data.pages.length - 1];
    if (last && last.date === dateKey()) {
      card = { label: w.doneLabel, title: last.title, note: `${count(last.lifts.length, words.count.lift)} ${w.doneNote}`, button: w.doneButton };
    } else {
      card = { label: w.startLabel, title: w.startTitle, note: w.startNote, button: w.startButton };
    }
  }

  const label = h('div', { class: 'cover-label' },
    h('h1', { class: 'cover-name' }, words.appName),
    h('p', { class: 'cover-date' }, `${words.tagline} · ${shortDate()}`),
  );
  const verseCard = verse && h('figure', { class: 'verse' },
    h('p', { class: 'verse-label' }, w.verseLabel),
    h('blockquote', { class: `verse-text${verse.text.length > 170 ? ' is-long' : ''}` }, verse.text),
    h('figcaption', { class: 'verse-ref' }, verse.ref),
  );
  const p = plateFor(data, words);
  const plate = h('a', { class: 'gold', href: '#stats' },
    h('span', { class: 'gold-label' }, p.label),
    h('span', { class: 'gold-n' }, p.n, h('span', { class: 'gold-unit' }, ` ${p.unit}`)),
    h('span', { class: 'gold-bar', 'aria-hidden': 'true' }, h('span', { style: `width: ${Math.round(Math.max(.02, Math.min(1, p.share)) * 100)}%` })),
    p.note && h('span', { class: 'gold-note' }, p.note),
    [1, 2, 3, 4].map(i => h('i', { class: `gold-nail is-${i}`, 'aria-hidden': 'true' })),
  );
  const cardEl = h('div', { class: 'cover-card' },
    h('div', null,
      h('p', { class: 'label' }, card.label),
      h('h2', { class: 'cover-card-title' }, card.title),
      h('p', { class: 'hand' }, card.note),
    ),
    h('a', { class: 'btn btn-small', href: '#today' }, card.button),
  );

  put(el, label, verseCard, plate, cardEl);
}
