// Where the app starts. This file wires the pieces together:
// wording and colors (content/), saving (store.js), sounds (sound.js),
// page turning (router.js), the rest timer (rest.js) and the pages (pages/).

import { WORDS } from '../content/wording.js';
import * as store from './store.js';
import * as sound from './sound.js';
import * as rest from './rest.js';
import { collect } from './awards.js';
import { startOffline } from './offline.js';
import { toast, shortDate } from './ui.js';
import { dateKey } from './log.js';
import { startRouter } from './router.js';
import { startFeel, tabMarker } from './feel.js';
import { openAt } from './dividers.js';
import { startGarage } from './garage.js';
import { startLower } from './lower.js';
import { canDraw } from './figure/can.js';
import { opening } from './opening.js';
import * as cover from './pages/cover.js';
import * as map from './pages/map.js';
import * as today from './pages/today.js';
import * as add from './pages/add.js';
import * as filed from './pages/filed.js';
import * as notebook from './pages/notebook.js';
import * as stats from './pages/stats.js';
import * as calc from './pages/calc.js';
import * as meet from './pages/meet.js';
import * as more from './pages/more.js';
import * as page from './pages/page.js';
import * as lift from './pages/lift.js';
import * as list from './pages/list.js';

const PAGES = { cover, map, today, add, filed, notebook, stats, calc, meet, more, page, lift, list };

const app = document.getElementById('app');
const stack = document.getElementById('stack');

// Words in the frame around the pages.
document.getElementById('wordmark').textContent = WORDS.appName;
document.getElementById('strip-note').textContent = shortDate();
for (const tab of document.querySelectorAll('.tab')) {
  tab.querySelector('[data-tab-label]').textContent = WORDS.tabs[tab.dataset.tab];
}

startFeel();
const marker = tabMarker(document.querySelector('.tabs'));

sound.setMuted(!store.get().settings.sound);
// The look: the page colors, and the phone's own bar to match.
export function applyLook(look) {
  document.documentElement.dataset.look = look;
  const bar = document.querySelector('meta[name="theme-color"]');
  if (bar) bar.content = look === 'garage' ? '#140E16' : '#A7927E';
}
applyLook(store.get().settings.look);

// The room goes up first, behind everything. A phone that can't draw him keeps
// the Map as a page in the notebook, and an empty garage.
let inGarage = canDraw();
startGarage({ withHim: inGarage, data: () => store.get() });

// What every page is handed when it draws itself.
const ctx = {
  words: WORDS,
  store,
  sound,
  rest,
  toast,
  applyLook,
  state: {}, // short-lived notes passed from one page to the next
  go(name) { location.hash = name; },
  refresh() { router.refresh(); },
  inGarage: () => inGarage,
  // the 3D figure did not load: the Map goes back on paper
  toPaper() { inGarage = false; document.getElementById('him').hidden = true; router.toPaper(); },
};

// The very first time the notebook is opened, the garage light flickers on over
// it (styles/motion.css). Once only, and never on a notebook with writing in it.
const LIT = 'composition.lit';
let firstOpen = false;
try {
  const data = store.get();
  if (!localStorage.getItem(LIT)) {
    localStorage.setItem(LIT, '1');
    firstOpen = !data.pages.length && !data.draft && !location.hash.slice(1);
  }
} catch { /* no saving on this phone: the light is simply on already */ }

rest.initRest(document.getElementById('rest'), ctx);

// Anything earned that was never handed out (say, after a restore) is
// handed out now, and slapped on the back cover the next time it opens.
store.update(d => { ctx.state.newStickers = collect(d); });

// The notebook itself, up or down.
const lower = ctx.notebook = startLower({
  sound,
  isOn: () => inGarage,
  isCover: () => app.dataset.page === 'cover',
  raise() { ctx.go(router.under()); },
  lower() { ctx.go('map'); },
});

let started = false;
const router = startRouter({
  stack,
  garage: inGarage ? document.getElementById('garage') : null,
  render: (name, el) => PAGES[name].render(el, ctx),
  // Some pages only make sense in the right moment; otherwise send people on.
  resolve(name) {
    const data = store.get();
    if (name === 'add' && !data.draft) return 'today';
    if (name === 'filed' && !data.pages.length) return 'today';
    if (name === 'page' && !data.pages.some(p => p.id === ctx.state.openPage)) return 'notebook';
    if (name === 'library' || (name === 'lift' && !ctx.state.openLift)) { openAt(ctx.state, 'notebook', 'library'); return 'notebook'; }
    if (name === 'list' && !inGarage) return 'map';
    if (name === 'stickers') { openAt(ctx.state, 'more', 'stickers'); return 'more'; }
    return name;
  },
  onShow(name, tabName) {
    const isDown = inGarage && name === 'map';
    if (!isDown) {                          // down, it stays open to the page it was on
      // opening the cover picks the notebook up toward you; coming up from below it already is
      app.classList.toggle('is-opening', app.dataset.page === 'cover' && name !== 'cover' && !app.classList.contains('is-down'));
      app.dataset.page = name;
    }
    lower.to(isDown ? 'down' : 'up', { quiet: !started });
    document.title = name === 'cover' ? WORDS.appName : `${WORDS.tabs[tabName]} · ${WORDS.appName}`;
    for (const tab of document.querySelectorAll('.tab')) {
      if (tab.dataset.tab === tabName) tab.setAttribute('aria-current', 'page');
      else tab.removeAttribute('aria-current');
    }
    marker.show(name === 'cover' ? '' : tabName);
  },
  onFlip(forward, quick) { sound.play(quick ? 'flick' : 'flip'); },
  // A page is out of date once something it shows was written, or the day has
  // changed. Only Today shows the page being written.
  stamp(name) {
    const { book, draft } = store.writes();
    return [dateKey(), book, name === 'today' ? draft : ''].join(' ');
  },
});
started = true;   // from here on the notebook moves; the first page is simply there
store.onWrite(router.changed);

// Phones only allow sound after a touch, and iPhones only count the touch once
// the finger lifts.
for (const name of ['pointerdown', 'pointerup', 'touchend', 'keydown']) document.addEventListener(name, sound.unlock, { passive: true, capture: true });

// Tapping the tab you are already on goes back to the top of its page.
document.querySelector('.tabs').addEventListener('click', event => {
  const tab = event.target.closest('.tab');
  if (!tab || tab.dataset.tab !== router.current() || router.lowered()) return;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  router.page().scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' });
});

// Every button gets a light tap sound, unless it makes its own sound
// (data-sound="none") or it is about to turn the page.
document.addEventListener('click', event => {
  const target = event.target.closest('button, a');
  if (!target || target.dataset.sound === 'none') return;
  const href = target.getAttribute('href');
  if (href && href.startsWith('#') && href.slice(1) !== router.current()) return;
  sound.play('tap');
});

// Everything is drawn behind the cover screen first. Then the notebook is yours, and
// a copy is kept on the phone so it works with no signal.
opening(router).then(() => {
  if (firstOpen) {
    document.body.classList.add('is-first-open');
    setTimeout(() => document.body.classList.remove('is-first-open'), 1700);
  }
  startOffline();
});
