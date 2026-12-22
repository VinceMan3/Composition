// Everything the garage can hold, behind its divider in the More tab: what each
// thing stands for, how far along you are, and what it turns into next. Something
// earned can be put away, and it goes back to plain; the garage follows at once.

import { h } from '../ui.js';
import { niceDate } from '../log.js';
import { GYM, STEPS, SPOTS, spotOf, standing, lookOf } from '../gym.js';
import { gymPicture, changeRoom, tryOn, fillRoom } from '../garage.js';
import { unitOf, show } from '../units.js';

export function gymPage(ctx) {
  const { words, store } = ctx, w = words.gym, unit = unitOf(store.get());
  const count = (thing, n) => (thing.weight ? show(n, unit) : (Math.floor(n * 10) / 10).toLocaleString('en-US'));
  const earned = () => Object.keys(store.get().gym?.earned || {}).filter(look => GYM.some(t => t.steps.some(s => s.look === look))).length;

  // See it before it is earned: the card's picture, and the one in the garage, for a few seconds
  let showing = null;
  function seeIt(card, thing, look, draw) {
    clearTimeout(showing?.timer); showing?.done();
    const view = card.querySelector('.gym-view');
    view.replaceChildren(gymPicture(look), h('span', { class: 'gym-tag' }, w.previewTag));
    card.classList.add('is-preview');
    for (const b of card.querySelectorAll('.gym-see')) b.setAttribute('aria-pressed', String(b.dataset.look === look));
    tryOn(thing.id, look);
    showing = { done() { showing = null; card.classList.remove('is-preview'); draw(); fillRoom(); } };
    showing.timer = setTimeout(() => showing?.done(), 4000);
  }
  function cardFor(thing) {
    const own = w.things[thing.id], what = thing.weight ? unit : own.what;
    const card = h('div', { class: 'gym-card', 'data-thing': thing.id });
    function draw() {
      const data = store.get(), { have, on, day, next, away } = standing(data, thing);
      const top = next || thing.steps[thing.steps.length - 1];
      card.classList.toggle('is-plain', !on);
      card.replaceChildren(
        h('div', { class: 'gym-view' }, gymPicture(lookOf(data, thing))),
        h('div', { class: 'gym-words' },
          h('p', { class: 'gym-name' }, on ? own.steps[on.look] : own.name),
          h('p', { class: 'quiet' }, own.counts),
          h('div', { class: 'gym-steps' }, thing.steps.map(s => h('span', { class: `gym-step is-${s.look.split('-')[1]}${data.gym?.earned?.[s.look] ? ' is-on' : ''}` }, count(thing, s.need)))),
          h('div', { class: 'gym-bar', role: 'img', 'aria-label': `${count(thing, have)} ${w.of} ${count(thing, top.need)}` }, h('i', { style: `width:${Math.min(100, 100 * have / top.need).toFixed(1)}%` })),
          h('p', { class: 'gym-far' }, next ? `${count(thing, have)} ${w.of} ${count(thing, next.need)} ${what}` : w.top),
          thing.steps.some(s => !data.gym?.earned?.[s.look]) && h('div', { class: 'gym-sees' }, thing.steps.filter(s => !data.gym?.earned?.[s.look]).map(s =>
            h('button', { class: 'gym-see', type: 'button', 'data-look': s.look, 'aria-pressed': 'false', onClick() { seeIt(card, thing, s.look, draw); } }, w.seeIn[s.look.split('-')[1]]))),
          on && h('div', { class: 'gym-foot' },
            h('span', { class: 'hand' }, `${w.earned} ${niceDate(day).split(' · ')[1]}`),
            h('button', { class: 'btn btn-line btn-small', type: 'button', onClick() {
              store.update(d => { d.gym.away = { ...d.gym.away, [thing.id]: !away }; });
              draw();
            } }, away ? w.putOut : w.putAway)),
        ));
    }
    draw();
    return card;
  }

  // the button of the place he is in says so
  function signs() {
    const here = spotOf(store.get()).id;
    for (const b of buttons()) { b.textContent = b.dataset.spot === here ? w.standing : w.stand; b.disabled = b.dataset.spot === here; }
  }
  const page = [
    h('div', { class: 'head-block is-tight is-row' },
      h('h1', { class: 'heading' }, w.title),
      h('p', { class: 'hand' }, `${earned()} ${w.of} ${STEPS}`)),
    h('p', { class: 'quiet' }, w.intro),
    SPOTS.map(spot => [
      h('div', { class: 'gym-place' },
        h('h2', { class: 'label' }, words.map.spots[spot.id]),
        h('button', { class: 'btn btn-line btn-small', type: 'button', 'data-spot': spot.id, onClick() {
          changeRoom(() => { store.update(d => { d.gym.spot = spot.id; }); signs(); });
        } })),
      h('div', { class: 'gym-list' }, GYM.filter(t => t.spot === spot.id).map(cardFor)),
    ]),
  ].flat(2);
  const buttons = () => page.flatMap(el => [...(el?.querySelectorAll?.('[data-spot]') || [])]);
  signs();
  return page;
}
