// Turning pages. The address ends in a page name (#cover, #today, ...); when
// it changes, the old page curls up over the rings (going forward) or the new
// page falls back down (going backward).
//
// The five tabs are never thrown away. They lie in a pile under the open page,
// already drawn, so a turn can start at once and each one is still where you
// left it. They are never hidden, only covered up by the page on top: a phone forgets
// the drawing of anything hidden, and then shows blank paper while it draws it again.
// (An iPhone also drops a tap that makes something hidden appear.) When something is written that a page shows, that page is written out
// afresh in a quiet moment, out of sight (tidyPile below).

import { h } from './ui.js';
import { makeSheet } from './flip.js';

// Every page: which tab it belongs to, and where it sits in the notebook.
// A bigger number is further in, so going to it flips forward.
export const ROUTES = {
  cover: { tab: 'cover', at: 0 },
  map: { tab: 'map', at: 5 },              // the garage itself, when he can be drawn (see lowered below)
  list: { tab: 'map', at: 6 },
  today: { tab: 'today', at: 10 },
  add: { tab: 'today', at: 11 },
  filed: { tab: 'today', at: 12 },
  notebook: { tab: 'notebook', at: 20 },
  page: { tab: 'notebook', at: 21 },
  library: { tab: 'notebook', at: 22 },    // a divider in the Notebook (main.js sends it there)
  lift: { tab: 'notebook', at: 23 },
  stats: { tab: 'stats', at: 30 },
  calc: { tab: 'stats', at: 31 },
  meet: { tab: 'stats', at: 32 },
  more: { tab: 'more', at: 40 },
  stickers: { tab: 'more', at: 41 },       // and one in More
};

// The pages kept in the pile, made ahead of time.
const TABS = ['today', 'stats', 'notebook', 'more', 'map'];
const KEPT = new Set(TABS);
const QUIET = 700;   // how long nothing has to happen before the pile is tidied (ms)

const calm = window.matchMedia('(prefers-reduced-motion: reduce)');

// stamp(name) is a short text that changes whenever the page would read
// differently; a page made with an older stamp is out of date.
//
// garage is where the Map goes. It is not a page then: the notebook comes down and
// stays open to the page it was on. With no garage the Map is a page like the others.
export function startRouter({ stack, garage, render, resolve, onShow, onFlip, stamp }) {
  let current = null;
  let currentEl = null;
  let finishFlip = null;
  let under = null;          // the page the notebook is open to, while it is down
  const pile = new Map();    // name -> its page, for the kept ones
  const places = new Map();  // how far down a page was when you went deeper from it

  function nameFromAddress() {
    const asked = location.hash.replace('#', '');
    let name = ROUTES[asked] ? asked : 'cover';
    const better = resolve ? resolve(name) : name;
    if (better !== name) {
      name = better;
      history.replaceState(null, '', `#${name}`);
    }
    return name;
  }

  // Writes a page out, fresh. The sheet itself stays and only what is written on
  // it is swapped, so it never loses its place. A page may hand back a clean-up
  // function (to stop a timer, say), or any of:
  //   cleanUp      it is being thrown away or written out again
  //   onAttached   it is on screen, so sizes can be measured
  //   onShow, onHide   it was opened, or put back in the pile
  //   subject      what it is about; a new subject starts at the top
  //   keepsUp      () => true while the page itself shows every change made on it
  //   prepare      () => a promise: anything slow it wants done before the notebook opens
  function write(el) {
    const name = el.dataset.page;
    const inner = h('div', { class: 'page-inner' });
    const mark = stamp(name);
    if (el.cleanUp) el.cleanUp();
    const made = render(name, inner);
    const did = typeof made === 'function' ? { cleanUp: made } : made || {};
    const moved = el.subject !== undefined && el.subject !== did.subject;
    for (const key of ['cleanUp', 'onAttached', 'onShow', 'onHide', 'keepsUp', 'prepare']) el[key] = did[key] || null;
    el.subject = did.subject;
    el.stamp = mark;
    if (el.firstChild) el.firstChild.replaceWith(inner);
    else el.append(inner);
    if (moved) el.scrollTop = 0;
    if (el.isConnected && el.onAttached) el.onAttached();
    if (el === currentEl) foot(el);
  }
  // A page being written has its buttons along the bottom edge (styles/base.css).
  const foot = el => stack.classList.toggle('has-foot', !!el.querySelector('.page-foot'));

  function make(name) {
    const el = h('section', { class: `page page-${name}`, 'data-page': name });
    if (KEPT.has(name)) pile.set(name, el);
    return el;
  }
  const homeOf = name => (name === 'map' && garage ? garage : stack);

  const placeKey = el => `${el.dataset.page} ${el.subject || ''}`;

  // The page for a name, up to date and on the stack.
  function ready(name) {
    let el = pile.get(name);
    if (!el) {
      el = make(name);
      write(el);
      homeOf(name).append(el);
      if (el.onAttached) el.onAttached();
      const place = places.get(placeKey(el));
      if (place) el.scrollTop = place;
    } else if (el.stamp !== stamp(name)) {
      write(el);
    }
    el.classList.remove('is-parked');
    if (el.onShow) el.onShow();
    return el;
  }

  // Letting fingers and keyboards back in makes the phone look over every line on the
  // page, so that waits until the move is over.
  const wake = el => { if (el.inert && !el.classList.contains('is-parked') && !el.classList.contains('is-under')) el.inert = false; };

  // Done with a page: back in the pile, or gone.
  function putAway(el) {
    if (el.onHide) el.onHide();
    el.classList.remove('turn-up', 'turn-down', 'is-fading-out', 'is-next');
    if (pile.get(el.dataset.page) === el) {
      el.classList.add('is-parked');                    // and out of reach of keyboards once it is quiet (tidyPile)
      return;
    }
    if (el.cleanUp) el.cleanUp();
    el.remove();
  }

  // ----- keeping the pile up to date, one page at a time, only when nothing is
  // going on: no turn in the air and no finger on the glass -----
  let tidyTimer = 0;
  let touching = false;
  const idle = window.requestIdleCallback ? run => requestIdleCallback(run, { timeout: 1500 }) : run => setTimeout(run, 60);
  function tidySoon(wait = QUIET) {
    clearTimeout(tidyTimer);
    tidyTimer = setTimeout(() => idle(tidyPile), wait);
  }
  function tidyPile() {
    if (finishFlip || touching) return tidySoon();
    // what could wait, because each of these has the phone look over a whole page
    const late = [...pile.values()].find(el => !el.inert && el.classList.contains('is-parked'));
    if (late) { late.inert = true; return tidySoon(60); }
    if (currentEl && currentEl.classList.contains('is-next')) { currentEl.classList.remove('is-next'); return tidySoon(60); }
    const name = [...TABS, ...pile.keys()].find(n => n !== current && n !== (current === 'map' && garage && under) && (!pile.has(n) || pile.get(n).stamp !== stamp(n)));
    if (!name) return;
    tuck(name);
    tidySoon(120);
  }
  function tuck(name) {
    const el = pile.get(name) || make(name);
    write(el);
    if (el.isConnected) return;
    el.inert = true;
    el.classList.add('is-parked');
    homeOf(name).append(el);
    if (el.onAttached) el.onAttached();
  }
  // All of them at once, behind the cover screen (app/opening.js). step(share) after each.
  async function fill(step = () => {}) {
    clearTimeout(tidyTimer);
    for (const [i, name] of TABS.entries()) {
      if (!pile.has(name)) tuck(name);
      step((i + 1) / TABS.length);
      await new Promise(next => setTimeout(next));      // a breath, so the screen can move
    }
    tidySoon();
    await Promise.all([...pile.values()].map(el => el.prepare && el.prepare()));
  }
  addEventListener('pointerdown', () => { touching = true; }, { passive: true, capture: true });
  for (const end of ['pointerup', 'pointercancel']) addEventListener(end, () => { touching = false; }, { passive: true, capture: true });

  function show() {
    const name = nameFromAddress();
    if (name === current) { if (currentEl.onShow) currentEl.onShow(); return; }
    if (finishFlip) finishFlip(); // a flip still in the air lands at once
    if (garage && name === 'map') return lowered();
    if (garage && current === 'map') return raised(name);

    const prev = currentEl;
    if (prev) prev.classList.remove('is-next');
    const forward = current ? ROUTES[name].at > ROUTES[current].at : true;
    // Opening or closing the cover gets the full, slower turn. Between the
    // inner pages the turn is quick, so moving back and forth stays light.
    const quick = current && current !== 'cover' && name !== 'cover';
    // A box being written in lets go first, so the keyboard folds away now and
    // not half way through the turn.
    if (prev && prev.contains(document.activeElement)) document.activeElement.blur();
    // Going deeper (a filed page, then a lift on it) and back finds your place;
    // going anywhere else forgets it.
    const deeper = prev && forward && ROUTES[name].tab === ROUTES[current].tab;
    if (deeper && !pile.has(current)) places.set(placeKey(prev), prev.scrollTop);
    const next = ready(name);
    if (!deeper) places.clear();
    current = name;
    currentEl = next;
    foot(next);
    onShow(name, ROUTES[name].tab);

    tidySoon();
    if (!prev) return wake(next);

    if (calm.matches) {
      prev.classList.add('is-fading-out');
      let over = false;
      const finish = () => {
        if (over) return;
        over = true;
        clearTimeout(timer);
        putAway(prev);
        wake(next);
        if (finishFlip === finish) finishFlip = null;
      };
      const timer = setTimeout(finish, 170);
      finishFlip = finish;
      return;
    }

    onFlip(forward, quick);
    if (quick) return turnQuick(prev, next, forward);

    // The cover: a copy of the page, cut into strips, curls over the rings.
    // Forward: a copy of the old page curls away, showing the new one beneath.
    // Backward: a copy of the new page falls onto the old one.
    const shade = h('div', { class: `shade ${forward ? 'is-clearing' : 'is-falling'}${quick ? ' is-quick' : ''}` });
    const sheet = makeSheet(forward ? prev : next, forward ? 'up' : 'down');
    if (quick) sheet.el.classList.add('is-quick');
    stack.append(shade, sheet.el);
    sheet.settle();
    if (forward) putAway(prev);
    else next.classList.add('is-waiting');

    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      sheet.el.remove();
      shade.remove();
      if (!forward) {
        next.classList.remove('is-waiting');
        putAway(prev);
      }
      wake(next);
      if (finishFlip === finish) finishFlip = null;
    };
    sheet.top.addEventListener('animationend', e => { if (e.target === sheet.top) finish(); });
    const timer = setTimeout(finish, 800); // in case the animation never reports back
    finishFlip = finish;
  }

  // The Map in the garage: the notebook goes down as it is, and the page it is
  // open to waits (is-under), out of reach.
  function lowered() {
    if (!current) { currentEl = ready('cover'); current = 'cover'; onShow('cover', 'cover'); }
    if (currentEl.contains(document.activeElement)) document.activeElement.blur();
    under = current;
    current = 'map';
    currentEl.classList.add('is-under');
    currentEl.inert = true;
    wake(ready('map'));
    onShow('map', 'map');
    tidySoon();
  }
  // And up again, already open to the page that was asked for.
  function raised(name) {
    const was = currentEl;
    was.classList.remove('is-under');
    putAway(pile.get('map'));
    if (name !== under || pile.has(name)) { currentEl = ready(name); if (currentEl !== was) putAway(was); }
    foot(currentEl);
    const el = currentEl;
    setTimeout(() => wake(el), 480);   // once it is up
    if (name !== under) places.clear();
    current = name;
    under = null;
    onShow(name, ROUTES[name].tab);
    tidySoon();
  }
  // He can't be drawn after all: from here on the Map is a page, on paper.
  function toPaper() {
    if (!garage) return;
    const el = pile.get('map');
    garage = null;
    if (el) { pile.delete('map'); if (el.cleanUp) el.cleanUp(); el.remove(); }
    if (current !== 'map') return tidySoon();
    currentEl.classList.remove('is-under');
    current = under;
    under = null;
    show();
  }

  // Between inner pages: the real page turns, in one piece, with nothing
  // copied, so the phone's graphics chip can do all of the moving.
  function turnQuick(prev, next, forward) {
    const mover = forward ? prev : next;
    const shade = h('div', { class: `shade is-quick ${forward ? 'is-clearing' : 'is-falling'}` });
    stack.append(shade);
    // The turning page sits above the other, and both above the pile (z-index in base.css and
    // motion.css); it is not moved in the page, which would lose its place.
    if (forward) next.classList.add('is-next');
    mover.classList.add(forward ? 'turn-up' : 'turn-down');

    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      shade.remove();
      next.classList.remove('turn-down');
      putAway(prev);
      wake(next);
      if (finishFlip === finish) finishFlip = null;
    };
    mover.addEventListener('animationend', e => { if (e.target === mover) finish(); });
    const timer = setTimeout(finish, 600);
    finishFlip = finish;
  }

  // Redraw the page that is open, without a flip.
  function refresh() {
    if (!currentEl) return;
    if (finishFlip) finishFlip();
    write(current === 'map' && garage ? pile.get('map') : currentEl);
    tidySoon();
  }

  // Something was written down. The rest of the pile catches up in a moment.
  function changed() {
    if (!under && currentEl && currentEl.keepsUp && currentEl.keepsUp()) currentEl.stamp = stamp(current);
    tidySoon();
  }

  window.addEventListener('hashchange', show);
  show();

  return { refresh, changed, toPaper, fill, current: () => current, page: () => currentEl, under: () => under || current, lowered: () => !!garage && current === 'map' };
}
