// A muscle's card, styled like an old baseball card but built in layers with
// real depth: a thick board, a window cut in it, the printed sunburst at the
// bottom, the clay figure squeezing that muscle above it, and a pane of glass
// over him. The name stripe, the team (its group) and the round number badge
// stand on top. Lean it with a finger and the layers slide past each other.
// Flip it for the back, printed like a seventies card: his picture in a ring
// with racing stripes, what the muscle does, "Did you know?", sets this week,
// the day it was last trained, and a button for the lifts that train it.
//   muscleCard({ ctx, partId, info, onLift, onClose })
// The picture is art/card-<part>.webp, made by tools/art/clay/cards.py; info is
// { train, lifts } worked out once by the map page: sets per part, and the
// lifts that train each part with the ones you have done marked.
// After the card is on the page, call layout() so the writing fits the card.

import { h } from './ui.js';
import { PARTS, partById, groupById } from './muscles.js';
import { niceDate, dateKey, tidy } from './log.js';

const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// Leans the card after a finger, and springs back to how it rests. The style
// sheet reads two numbers: --x and --y, each from -1 to 1. A lean that was a real
// drag is not a tap, so moved() says whether the finger went anywhere.
const REST = { x: -0.5, y: 0.42 };
function leaning(card, inner) {
  const at = { x: 0, y: 0 }, speed = { x: 0, y: 0 }, want = { ...REST };
  let frame = 0, from = null, far = false, last = 0;
  const show = () => { card.style.setProperty('--x', at.x.toFixed(3)); card.style.setProperty('--y', at.y.toFixed(3)); };
  function step(now) {
    const dt = Math.min((now - last) / 1000, 1 / 30); last = now;
    let moving = false;
    for (const k of ['x', 'y']) {
      speed[k] += ((want[k] - at[k]) * 150 - speed[k] * 15) * dt;
      at[k] += speed[k] * dt;
      if (Math.abs(speed[k]) > 0.004 || Math.abs(want[k] - at[k]) > 0.002) moving = true;
    }
    show();
    frame = moving && card.isConnected ? requestAnimationFrame(step) : 0;
  }
  const go = () => { if (!frame) { last = performance.now(); frame = requestAnimationFrame(step); } };
  const aim = e => {
    const r = card.getBoundingClientRect();
    want.x = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width) * 2 - 1));
    want.y = Math.max(-1, Math.min(1, ((e.clientY - r.top) / r.height) * 2 - 1));
    go();
  };
  if (still()) { show(); return { moved: () => false, settle() {} }; }
  inner.addEventListener('pointerdown', e => { from = { x: e.clientX, y: e.clientY }; far = false; });
  inner.addEventListener('pointermove', e => {
    if (from && Math.hypot(e.clientX - from.x, e.clientY - from.y) > 8 && !e.target.closest('.tc-lifts')) far = true;
    if (far || (!from && e.pointerType === 'mouse')) aim(e);
  });
  const rest = () => { from = null; Object.assign(want, REST); go(); };
  for (const type of ['pointerup', 'pointercancel', 'pointerleave']) inner.addEventListener(type, rest);
  return {
    moved: () => far,
    // It arrives leaning over further, and settles.
    settle() { at.x = -0.95; at.y = 0.8; show(); go(); },
  };
}

// Each card's sizes, once worked out, by part and card width.
const fitted = new Map();

export function muscleCard({ ctx, partId, info, onLift, onClose }) {
  const { words, sound } = ctx;
  const w = words.map;
  const part = partById.get(partId);
  const group = groupById.get(part.group);
  const number = String(PARTS.indexOf(part) + 1).padStart(2, '0');
  const t = info.train.get(partId);
  const rows = info.lifts(partId); // [{ lift, role: 'main' | 'helps', mine }]

  let flipped = false;
  const flipButtons = [];
  function flip(on = !flipped, quiet = false) {
    flipped = on;
    inner.classList.toggle('is-flipped', flipped);
    front.setAttribute('aria-hidden', String(flipped));
    back.setAttribute('aria-hidden', String(!flipped));
    front.inert = flipped;
    back.inert = !flipped;
    for (const b of flipButtons) b.setAttribute('aria-pressed', String(flipped));
    if (!quiet) sound.play('cardflip');
  }
  const flipButton = cls => {
    const b = h('button', { class: `tc-flip ${cls}`, type: 'button', 'data-sound': 'none', 'aria-label': w.flip, 'aria-pressed': 'false', onClick(e) { e.stopPropagation(); flip(); } },
      h('span', { 'aria-hidden': 'true' }, '↻ '), w.flipHint);
    flipButtons.push(b);
    return b;
  };

  // ----- the front: the art, the stripe, the badge -----
  const photo = h('div', { class: 'tc-photo' },
    h('div', { class: 'tc-sun', 'aria-hidden': 'true' }),
    h('img', { class: 'tc-art', src: `art/card-${partId}.webp`, width: 736, height: 530, alt: '', decoding: 'async', draggable: 'false' }),
    h('div', { class: 'tc-glass', 'aria-hidden': 'true' }));
  const name = h('h2', { class: 'tc-name' }, part.name);
  const stripe = h('div', { class: 'tc-stripe' }, name);
  const front = h('div', { class: 'tc-face tc-front' },
    photo,
    h('div', { class: 'tc-badge', 'aria-hidden': 'true' }, h('span', { class: 'tc-badge-no' }, w.cardNumber), h('b', null, number)),
    h('p', { class: 'tc-team' }, group.name),
    stripe,
    flipButton('on-front'),
  );

  // ----- the back: racing stripes and his picture in a ring -----
  const today = dateKey();
  const sets = t ? tidy(t.week) : '0';
  const last = !t || !t.last ? w.never : t.last === today ? w.today : niceDate(t.last);
  const about = h('div', { class: 'tc-about' },
    h('p', { class: 'tc-does' }, part.does),
    h('p', { class: 'tc-dyk' }, w.didYouKnow),
    h('p', { class: 'tc-fact' }, part.fact),
  );
  const liftsPane = h('div', { class: 'tc-liftpane', hidden: true },
    h('div', { class: 'tc-lifts' }, rows.length
      ? rows.map(({ lift, role, mine }) => h('button', {
        class: 'tc-lift',
        type: 'button',
        onClick(e) { e.stopPropagation(); onLift(lift.id, flipped); },
      },
        h('span', { class: 'tc-lift-name' }, lift.name),
        mine && h('span', { class: 'tc-lift-mine', 'aria-label': w.logged, title: w.logged }, '✓'),
        h('span', { class: `tc-lift-role is-${role}` }, role === 'main' ? w.main : w.helps),
      ))
      : h('p', { class: 'tc-none' }, w.noLifts)),
  );
  const stats = h('div', { class: 'tc-stats' },
    h('div', { class: 'tc-stat' }, h('p', { class: 'tc-stat-n' }, sets), h('p', { class: 'tc-stat-label' }, w.setsWeek)),
    h('div', { class: 'tc-stat' }, h('p', { class: 'tc-stat-n is-date' }, last), h('p', { class: 'tc-stat-label' }, w.lastTrained)),
  );
  const toLifts = h('button', { class: 'tc-to-lifts', type: 'button', onClick(e) { e.stopPropagation(); showLifts(true); } },
    `${w.liftsLabel} · ${rows.length} `, h('span', { 'aria-hidden': 'true' }, '›'));
  const fromLifts = h('button', { class: 'tc-to-lifts is-back', type: 'button', hidden: true, onClick(e) { e.stopPropagation(); showLifts(false); } },
    h('span', { 'aria-hidden': 'true' }, '‹ '), w.backToCard);
  function showLifts(on) {
    liftsPane.hidden = !on;
    about.hidden = on;
    stats.hidden = on;
    toLifts.hidden = on;
    fromLifts.hidden = !on;
  }
  const back = h('div', { class: 'tc-face tc-back' },
    h('div', { class: 'tc-back-in' },
      h('div', { class: 'tc-bands', 'aria-hidden': 'true' }),
      h('div', { class: 'tc-ring', 'aria-hidden': 'true' },
        h('img', { src: `art/card-${partId}.webp`, width: 736, height: 530, alt: '', decoding: 'async', draggable: 'false' })),
      h('div', { class: 'tc-back-head' },
        h('h2', { class: 'tc-back-name' }, part.name),
        h('span', { class: 'tc-back-team' }, `${w.cardNumber} ${number} · ${group.name}`),
      ),
      about,
      liftsPane,
      stats,
      h('div', { class: 'tc-back-foot' }, toLifts, fromLifts, flipButton('on-back')),
    ),
  );

  // the board's thickness: a few sheets between the two faces
  const board = [0, 1, 2, 3, 4].map(i => h('div', { class: 'tc-edge', style: `--i:${i}`, 'aria-hidden': 'true' }));
  const inner = h('div', { class: 'tc-inner' }, board, front, back);
  const tilt = h('div', { class: 'tc-tilt' }, inner);
  const el = h('div', { class: 'tc', role: 'region', 'aria-label': `${w.cardLabel}: ${part.name}, ${group.name}`, 'data-part': partId },
    tilt,
    h('button', { class: 'tc-close', type: 'button', 'aria-label': w.close, onClick(e) { e.stopPropagation(); onClose(); } }, '×'),
  );
  const lean = leaning(el, inner);
  // Tapping anywhere on the card flips it too, except on its buttons.
  inner.addEventListener('click', e => { if (!lean.moved() && !e.target.closest('button')) flip(); });
  flip(false, true);

  // Fit the name to its stripe and the back's writing to the cardboard, so nothing is ever cut off.
  let arrived = false;
  function layout() {
    if (!arrived) { arrived = true; lean.settle(); }
    const wide = photo.offsetWidth;
    const key = `${partId}:${wide}`;
    const keep = fitted.get(key);
    if (keep) {
      name.style.fontSize = `${keep[0]}px`;
      about.style.fontSize = `${keep[1]}px`;
      return;
    }
    let n = 30;
    name.style.fontSize = `${n}px`;
    while (name.scrollWidth > stripe.clientWidth - 30 && n > 16) {
      n -= 1;
      name.style.fontSize = `${n}px`;
    }
    let a = 15;
    about.style.fontSize = `${a}px`;
    while (about.scrollHeight > about.clientHeight + 1 && a > 11) {
      a -= 0.5;
      about.style.fontSize = `${a}px`;
    }
    if (wide) fitted.set(key, [n, a]);
  }
  return { el, flip, layout, isFlipped: () => flipped };
}
