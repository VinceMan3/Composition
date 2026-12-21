// The sticker book, behind its divider in the More tab: the back cover of the
// notebook with your stickers on it, then every sticker there is.
// Tap one to read about it: how to earn it, or the day you did, with a button to
// take it off the cover or put it back.

import { h, art } from '../ui.js';
import { niceDate } from '../log.js';
import { STICKERS, hasSticker } from '../awards.js';
import { stickerBoard } from '../stickerboard.js';

export function stickerBook(ctx) {
  const { words, store, sound } = ctx;
  const w = words.stickers;
  const data = store.get();
  const toEarn = STICKERS.filter(s => s.earned);
  const have = toEarn.filter(s => hasSticker(data, s)).length;
  const about = h('div', { class: 'book-about', role: 'status' });
  let open = null;
  const board = stickerBoard(ctx);

  const isOff = def => !!(store.get().stickers[def.id] || {}).off;

  function tell(def, card) {
    const mine = hasSticker(data, def);
    const day = data.earned[def.id];
    const button = mine && h('button', {
      class: 'btn btn-line btn-small',
      type: 'button',
      onClick() {
        store.update(d => { d.stickers[def.id] = { ...d.stickers[def.id], off: !isOff(def) }; });
        card.classList.toggle('is-off', isOff(def));
        board.refresh();
        button.textContent = isOff(def) ? w.putOn : w.takeOff;
      },
    }, isOff(def) ? w.putOn : w.takeOff);
    about.replaceChildren(
      h('div', null,
        h('p', { class: 'book-name' }, def.name),
        h('p', { class: 'quiet' }, mine ? (day ? `${w.earned} ${niceDate(day)}` : w.starter) : def.how),
      ),
      ...(button ? [button] : []),
    );
  }

  const cardFor = def => {
    const mine = hasSticker(data, def);
    const card = h('button', {
      class: `book-card${mine ? '' : ' is-locked'}${mine && isOff(def) ? ' is-off' : ''}`,
      type: 'button',
      'data-sticker': def.id,
      'aria-expanded': 'false',
      onClick() {
        if (open) open.setAttribute('aria-expanded', 'false');
        if (open === card) { open = null; about.remove(); return; }
        open = card;
        card.setAttribute('aria-expanded', 'true');
        tell(def, card);
        // the note goes under the row the sticker is in
        const row = [...card.parentElement.querySelectorAll('.book-card')].filter(c => c.offsetTop === card.offsetTop);
        row[row.length - 1].after(about);
      },
    },
      h('span', { class: 'book-art' }, art(def.art, '', null, null)),
      h('span', { class: 'book-label' }, def.short || def.name),
    );
    return card;
  };

  return [
    h('div', { class: 'head-block is-tight is-row' },
      h('h1', { class: 'heading' }, w.title),
      h('p', { class: 'hand' }, `${have} ${w.of} ${toEarn.length}`),
    ),
    board.el,
    h('p', { class: 'quiet book-hint' }, w.boardHint),
    h('div', { class: 'book' }, toEarn.map(cardFor)),
    h('p', { class: 'label book-starters' }, w.starters),
    h('div', { class: 'book is-starters' }, STICKERS.filter(s => !s.earned).map(cardFor)),
  ];
}
