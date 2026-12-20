// The notebook comes down, and goes back up. Tapping Map sends it down to the
// bench, with its top edge and rings still showing over the tabs, and there is
// the garage with him in it. Any other tab brings it back up, already open to
// that page. A finger on the rings or the top edge moves it too.
//
// It is one of three places: 'up', 'down' (it peeks) or 'away' (out of sight, so
// a muscle card has the room to itself).

import { setTaken } from './garage.js';

const $ = s => document.querySelector(s);
const calm = matchMedia('(prefers-reduced-motion: reduce)');

// How it moves. STIFF is how quickly it goes and SOFT how little it bounces (1
// is not at all). TIP is how far it leans back on the way, in degrees.
const STIFF = 14.5, SOFT = 0.84, TIP = 24;
const FLICK = 350;                     // pixels a second: faster than this and the flick decides
const PULLED = 0.28;                   // otherwise, this share of the way is enough

export function startLower({ sound, isCover, isOn, raise, lower }) {
  const app = $('#app'), pad = $('.pad'), slot = $('.slot'), strip = $('.strip'), rest = $('#rest'), tabs = $('.tabs');
  let where = 'up', y = 0, run = null, card = false;   // run: the move in the air, as a list of places

  const peek = () => (isCover() ? 30 * app.offsetWidth / 362 + 20 : 50);
  const tabsTop = () => (rest.hidden ? tabs : rest).offsetTop;
  const down = () => tabsTop() - slot.offsetTop - peek();
  const spot = name => (name === 'up' ? 0 : name === 'down' ? down() : innerHeight - app.offsetTop + 30);

  // Half way down it leans back the most, and looks a touch smaller.
  function look(at) {
    if (Math.abs(at) < 0.05) return 'none';
    const lean = Math.sin(Math.max(0, Math.min(1, at / down())) * Math.PI);
    return `perspective(1300px) translate3d(0, ${at.toFixed(2)}px, 0) rotateX(${(lean * TIP).toFixed(2)}deg) scale(${(1 - lean * 0.05).toFixed(4)})`;
  }
  const put = at => { y = at; pad.style.transform = look(at); };

  // Where it is right now, even half way, and how fast it is going.
  function now() {
    if (!run) return { y, v: 0 };
    const i = Math.min(run.places.length - 1, (run.anim.currentTime || 0) * 60 / 1000);
    const a = Math.floor(i), b = Math.min(run.places.length - 1, a + 1), step = run.places[b] - run.places[a];
    return { y: run.places[a] + step * (i - a), v: step * 60 };
  }
  function stop() { const n = now(); if (run) { run.anim.cancel(); run = null; put(n.y); } return n; }

  // One spring, worked out ahead and handed to the phone in one piece, so it
  // stays smooth whatever else is going on. v is how fast it was let go.
  function settle(goal, v = 0) {
    const from = stop();
    if (Math.abs(from.y - goal) < 0.5 && !v) return put(goal);
    if (calm.matches) {
      put(goal);
      pad.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 160, easing: 'ease-out' });
      return;
    }
    const places = [from.y];
    let at = from.y, speed = v || from.v;
    for (let i = 0; i < 90; i++) {
      for (let j = 0; j < 4; j++) { speed += (-STIFF * STIFF * (at - goal) - 2 * SOFT * STIFF * speed) / 240; at += speed / 240; }
      places.push(goal === 0 && at < 0 ? at * 0.5 : at);
      if (Math.abs(at - goal) < 0.4 && Math.abs(speed) < 8) break;
    }
    places.push(goal);
    put(goal);
    const anim = pad.animate(places.map(p => ({ transform: look(p) })), { duration: (places.length - 1) * 1000 / 60, easing: 'linear' });
    const mine = run = { places, anim };
    anim.onfinish = () => { if (run === mine) run = null; };
  }

  function measure() {
    const { top } = app.getBoundingClientRect();
    setTaken(Math.round(innerHeight - top - tabsTop()), Math.round(peek()));
  }

  function to(name, { v = 0, quiet = false } = {}) {
    if (name === 'down' && card) name = 'away';
    const was = where;
    where = name;
    app.classList.toggle('is-down', name !== 'up');
    measure();
    if (was !== name && !quiet) {
      if (was === 'up') sound.play('slidedown');
      else if (name === 'up') sound.play('slideup');
    }
    if (quiet) { stop(); put(spot(name)); } else settle(spot(name), v);
  }

  // ----- the finger, on the rings or the top edge -----
  const grab = document.createElement('div');
  grab.className = 'grab';
  grab.setAttribute('aria-hidden', 'true');
  pad.append(grab);
  let held = null, dragged = false;
  const press = e => {
    if (held || !isOn() || e.button > 0) return;
    const n = stop();
    dragged = false;
    held = { id: e.pointerId, from: e.clientY, at: n.y, far: false, t: e.timeStamp, last: e.clientY, v: 0, el: e.currentTarget };
  };
  const drag = e => {
    if (!held || e.pointerId !== held.id) return;
    if (!held.far) {
      if (Math.abs(e.clientY - held.from) < 5) return;
      held.far = dragged = true;
      held.from = e.clientY;
      held.el.setPointerCapture(e.pointerId);
    }
    const dt = Math.max(1, e.timeStamp - held.t), D = down();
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
    if (goesDown && where === 'up') { to('down', { v }); lower(); }
    else if (!goesDown && where !== 'up') { to('up', { v }); raise(); }
    else settle(spot(where), v);
  };
  for (const el of [strip, grab]) {
    el.addEventListener('pointerdown', press);
    el.addEventListener('pointermove', drag);
    el.addEventListener('pointerup', letGo);
    el.addEventListener('pointercancel', letGo);
    el.addEventListener('dragstart', e => e.preventDefault());
    // a drag that began on the name is not a tap on it
    el.addEventListener('click', e => { if (dragged) { e.preventDefault(); e.stopPropagation(); dragged = false; } }, true);
  }

  // The screen turned, or the rest timer came or went: find the spot again.
  addEventListener('resize', () => { if (!held) { stop(); measure(); put(spot(where)); } });
  new MutationObserver(() => { if (held) return; measure(); if (where !== 'up') settle(spot(where)); })
    .observe(rest, { attributes: true, attributeFilter: ['hidden'] });
  measure();

  return {
    to, measure,
    // a muscle card came up, or was put away
    card(on) { card = on; if (where !== 'up') to('down'); },
    where: () => where,
  };
}
