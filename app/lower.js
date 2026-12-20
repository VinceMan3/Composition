// The notebook comes down, and goes back up. Tapping Map sends it down to the
// bench, with its top edge and rings still showing over the tabs, and there is
// the garage with him in it. Any other tab brings it back up, already open to
// that page. A finger on the rings or the top edge moves it too.
//
// It is one of three places: 'up', 'down' (it peeks) or 'away' (out of sight, so
// a muscle card has the room to itself).
//
// Two things keep it smooth on a phone, which hates painting while it moves:
//
// - Once it is down, a light copy of its top edge (the peek) lies there instead, and the
//   real one waits as a dot behind the tabs, whole and painted. A phone throws away the
//   painting of things that are hidden or off the screen.
// - It always has a transform, even when it is home. On an iPhone, going from none to
//   some, or changing what lies over what, paints the whole notebook again (about a third
//   of a second on a slow one); going from one transform to the next costs nothing.
// - Everything that has to change (the page, the buttons) changes first, and the move
//   starts once that has been painted.

import { setTaken } from './garage.js';

const $ = s => document.querySelector(s);
const calm = matchMedia('(prefers-reduced-motion: reduce)');

// How it moves. STIFF is how quickly it goes and SOFT how little it bounces (1 is
// not at all).
const STIFF = 19, SOFT = 0.86;
const FLICK = 350;                     // pixels a second: faster than this and the flick decides
const PULLED = 0.28;                   // otherwise, this share of the way is enough
const PEEK = 34, PEEK_CLOSED = 44;     // how much of it still shows when it is down: open, and with the cover closed

export function startLower({ sound, isCover, isOn, raise, lower }) {
  const app = $('#app'), pad = $('.pad'), slot = $('.slot'), strip = $('.strip'), rest = $('#rest'), tabs = $('.tabs');
  let where = 'up', y = 0, run = null, card = false;   // run: the move in the air, as a list of places
  let shown = 'pad';                                   // which of the two you can see
  let wasClosed = null;                                // was the cover closed, last time it was measured
  let turn = 0;                                        // counts the moves, so a late one knows it is late

  // ----- the copy of its top edge -----
  const peekEl = document.createElement('div');
  peekEl.className = 'peek';
  peekEl.setAttribute('aria-hidden', 'true');
  const ledge = document.createElement('div');         // what cuts it off at the tabs, like .slot does for the notebook
  ledge.className = 'ledge is-behind';
  ledge.append(peekEl);
  slot.after(ledge);
  let copied = '';
  function copy() {
    const now = `${isCover()} ${strip.textContent}`;
    if (now === copied) return;
    copied = now;
    const parts = [strip, $('.rings')].map(el => {
      const c = el.cloneNode(true);
      for (const e of [c, ...c.querySelectorAll('[id], a')]) { e.removeAttribute('id'); e.removeAttribute('href'); }
      return c;
    });
    const front = document.createElement('div');
    front.className = `peek-front${isCover() ? ' is-cover' : ''}`;
    peekEl.replaceChildren(front, ...parts);
  }

  const peek = () => (isCover() ? PEEK_CLOSED : PEEK);
  const tabsTop = () => (rest.hidden ? tabs : rest).offsetTop;
  const padTop = () => slot.offsetTop + pad.offsetTop;
  const down = () => tabsTop() - padTop() - peek();
  const spot = name => (name === 'up' ? 0 : name === 'down' ? down() : down() + peek() + 3);   // away: just behind the tabs, and never cut off whole, or the browser may not bother to move it back

  const look = at => `translate3d(0, ${at.toFixed(2)}px, 0)`;   // never 'none': see the note above
  // A dot about three pixels high, just under the top of the tabs.
  const dot = () => `translate3d(0, ${(tabsTop() + 3 - padTop() - pad.offsetHeight / 2).toFixed(2)}px, 0) scale(.005)`;
  const put = at => { y = at; pad.style.transform = look(at); };
  function show(which) {
    if (shown === which) return;
    shown = which;
    slot.classList.toggle('is-behind', which !== 'pad');
    ledge.classList.toggle('is-behind', which !== 'peek');
  }
  // Landed: at the top it is the notebook itself, at the bottom its copy.
  function land(goal) {
    if (where === 'up') { put(0); show('pad'); return; }
    copy();
    peekEl.style.transform = look(goal);
    show('peek');
    pad.style.transform = dot();
    y = goal;
  }

  // Where it is right now, even half way, and how fast it is going.
  function now() {
    if (!run) return { y, v: 0 };
    const i = Math.min(run.places.length - 1, (run.anim.currentTime || 0) * 60 / 1000);
    const a = Math.floor(i), b = Math.min(run.places.length - 1, a + 1), step = run.places[b] - run.places[a];
    return { y: run.places[a] + step * (i - a), v: step * 60 };
  }
  // Takes hold of it where it is, as the real notebook.
  function hold() {
    turn++;
    const n = now();
    if (run) { const { anim } = run; run = null; put(n.y); anim.cancel(); }
    else if (shown === 'peek') put(y);
    show('pad');
    return n;
  }

  // One spring, worked out ahead and handed to the phone in one piece, so it stays
  // smooth whatever else is going on. v is how fast it was let go.
  function settle(goal, v = 0) {
    const from = now();
    if (shown === 'peek' && where !== 'up') return slidePeek(goal);   // it only makes way for a card, or comes back
    if (Math.abs(from.y - goal) < 0.5 && Math.abs(v) < 20) { hold(); return land(goal); }
    if (calm.matches) return fade(goal);
    const mine = ++turn;
    const go = () => {
      if (turn !== mine) return;
      const start = now(), speed0 = v || start.v;
      if (run) { const { anim } = run; run = null; anim.cancel(); }
      const places = [start.y];
      let at = start.y, speed = speed0;
      for (let i = 0; i < 90; i++) {
        for (let j = 0; j < 4; j++) { speed += (-STIFF * STIFF * (at - goal) - 2 * SOFT * STIFF * speed) / 240; at += speed / 240; }
        places.push(goal === 0 && at < 0 ? at * 0.5 : at);
        if (Math.abs(at - goal) < 0.4 && Math.abs(speed) < 8) break;
      }
      places.push(goal);
      // its own place stays the top, and only the move says otherwise (see the note above)
      const anim = pad.animate(places.map(p => ({ transform: look(p) })), { duration: (places.length - 1) * 1000 / 60, easing: 'linear', fill: 'both' });
      pad.style.transform = look(0);
      y = goal;
      show('pad');
      const this_ = run = { places, anim };
      anim.onfinish = () => {
        if (run !== this_) return;
        run = null;
        land(goal);
        anim.cancel();
      };
    };
    // let go by a finger: it is moving already, so it goes on at once
    if (v || run) go(); else requestAnimationFrame(() => requestAnimationFrame(go));
  }
  function slidePeek(goal) {
    const from = y;
    copy();
    y = goal;
    peekEl.style.transform = look(goal);
    if (calm.matches || Math.abs(from - goal) < 0.5) return;
    const anim = peekEl.animate([{ transform: look(from) }, { transform: look(goal) }], { duration: 200, easing: 'cubic-bezier(.3, .7, .3, 1)' });
    setTimeout(() => anim.cancel(), 260);   // covered up, it may never be given a turn to move: this way it always arrives
  }
  // With Reduce Motion on, one fades into the other and nothing slides.
  function fade(goal) {
    hold();
    put(0);
    const soft = { duration: 180, easing: 'ease-out' }, mine = turn;
    if (where === 'up') { land(0); pad.animate([{ opacity: 0 }, { opacity: 1 }], soft); return; }
    const going = pad.animate([{ opacity: 1 }, { opacity: 0 }], { ...soft, fill: 'forwards' });
    going.onfinish = () => {
      if (turn === mine) { land(goal); peekEl.animate([{ opacity: 0 }, { opacity: 1 }], soft); }
      going.cancel();
    };
  }

  // While the cover is closed the open pages wait under it at the size they will have,
  // so opening one, or coming up to it, never sets every line again.
  function openSize() {
    const stack = $('#stack');
    if (!isCover()) return;
    app.classList.add('is-measured');
    const w = stack.clientWidth, h = stack.clientHeight;
    app.style.setProperty('--open-w', `${w}px`);
    app.style.setProperty('--open-h', `${h}px`);
    app.classList.remove('is-measured');
  }

  function measure() {
    const { top } = app.getBoundingClientRect();
    ledge.style.height = `${tabsTop() + 206}px`;
    setTaken(Math.round(innerHeight - top - tabsTop()), Math.round(peek()));
  }

  function to(name, { v = 0, quiet = false } = {}) {
    if (name === 'down' && card) name = 'away';
    const was = where, closed = isCover();
    // From one open page to another nothing here changes, and measuring would hold up the turn.
    if (!quiet && name === 'up' && was === 'up' && !run && closed === wasClosed) return;
    wasClosed = closed;
    where = name;
    app.classList.toggle('is-down', name !== 'up');
    measure();
    if (was !== name && !quiet) {
      if (was === 'up') sound.play('slidedown');
      else if (name === 'up') sound.play('slideup');
    }
    if (quiet) { hold(); land(spot(name)); } else settle(spot(name), v);
  }

  // ----- the finger, on the rings or the top edge -----
  const grab = document.createElement('div');
  grab.className = 'grab';
  grab.setAttribute('aria-hidden', 'true');
  pad.append(grab);
  let held = null, dragged = false;
  const press = e => {
    if (held || !isOn() || e.button > 0) return;
    dragged = false;
    held = { id: e.pointerId, from: e.clientY, at: run ? hold().y : y, far: false, t: e.timeStamp, last: e.clientY, v: 0, el: e.currentTarget };
    turn++;
  };
  const drag = e => {
    if (!held || e.pointerId !== held.id) return;
    if (!held.far) {
      if (Math.abs(e.clientY - held.from) < 5) return;
      held.far = dragged = true;
      held.from = e.clientY;
      held.el.setPointerCapture(e.pointerId);
      held.low = down();               // measured once, not at every step of the finger
      hold();
    }
    const dt = Math.max(1, e.timeStamp - held.t), D = held.low;
    held.v = held.v * 0.5 + (e.clientY - held.last) / dt * 1000 * 0.5;
    held.t = e.timeStamp; held.last = e.clientY;
    let at = held.at + e.clientY - held.from;
    if (at < 0) at *= 0.2; else if (at > D) at = D + (at - D) * 0.3;   // it gives a little past either end
    put(at);
  };
  const letGo = e => {
    if (!held || e.pointerId !== held.id) return;
    const h = held;
    held = null;
    if (!h.far) {                        // a tap
      if (where !== 'up' && e.type === 'pointerup') raise(); else settle(spot(where));
      return;
    }
    const v = e.timeStamp - h.t > 90 ? 0 : h.v;
    const goesDown = v > FLICK || (v > -FLICK && y > down() * (where === 'up' ? PULLED : 1 - PULLED));
    if (goesDown && where === 'up') { to('down', { v: v || 1 }); lower(); }
    else if (!goesDown && where !== 'up') { to('up', { v: v || -1 }); raise(); }
    else settle(spot(where), v || 1);
  };
  for (const el of [strip, grab, peekEl]) {
    el.addEventListener('pointerdown', press);
    el.addEventListener('pointermove', drag);
    el.addEventListener('pointerup', letGo);
    el.addEventListener('pointercancel', letGo);
    el.addEventListener('dragstart', e => e.preventDefault());
    // a drag that began on the name is not a tap on it
    el.addEventListener('click', e => { if (dragged) { e.preventDefault(); e.stopPropagation(); dragged = false; } }, true);
  }

  // The screen turned, or the rest timer came or went: find the spot again.
  addEventListener('resize', () => { if (!held) { openSize(); measure(); hold(); land(spot(where)); } });
  new MutationObserver(() => { if (held) return; measure(); if (where !== 'up') settle(spot(where)); })
    .observe(rest, { attributes: true, attributeFilter: ['hidden'] });
  openSize();
  measure();
  return {
    to, measure,
    // a muscle card came up, or was put away
    card(on) { card = on; if (where !== 'up') to('down'); },
    where: () => where,
  };
}
