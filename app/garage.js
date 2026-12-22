// Papa's garage, always there behind the notebook, with him standing in it.
// Only the notebook ever moves (app/lower.js); the room stays where it is.
//
// The room is a picture that knows how big a meter is and where its floor is,
// so he can stand on it. Until the live 3D figure is ready (app/figure/) a
// still picture of him stands on the very same spot.

import { GYM, SPOTS, lookOf, spotOf, wallOf, sideOf } from './gym.js';
import { PLACES } from './gymplaces.js';

const $ = s => document.querySelector(s);

// The garage pictures (art/garage-*.webp): meters across and up, and where on
// them he stands, as a share of the width and height. A wide screen gets a
// wider picture of the same room; the switch is in content/colors.css too.
const ROOM = { wide: 2.594, tall: 4.4, x: 0.5, y: 3.05 / 4.4 }, WIDER = 6.046;
// How the picture was taken (tools/art/clay/scene.py): the camera this far back from
// him and this high, and the back wall this far behind him. From that the picture is
// folded into a real floor and a real wall, so looking down on him tilts the room too.
const TAKEN = { back: 6.6, high: 0.95, wall: 3.16 };
const FOLD = (ROOM.y * ROOM.tall - TAKEN.high * TAKEN.wall / (TAKEN.back + TAKEN.wall)) / ROOM.tall;   // where the floor meets the wall, down the picture
const wideScreen = matchMedia('(min-width: 620px)');

// Him, standing easy: how tall and wide the 3D figure counts him, in meters, and
// how far the spot between his feet is from the middle. tools/art/clay/still.py
// takes the still picture and prints these numbers.
const HIM = { tall: 1.7263, wide: 1.1695, footX: 0.0, footY: 0.8632, left: 0.6081, above: 1.92, w: 1.2163, h: 2.1394 };

// How many pixels are taken at the bottom of the screen: floor is the tabs (and
// the rest timer), peek the edge of the notebook that shows above them.
export const taken = { floor: 90, peek: 34 };
const watchers = new Set();
export function onTaken(fn) { watchers.add(fn); return () => watchers.delete(fn); }
export function setTaken(floor, peek) {
  const el = $('#garage');
  el.style.setProperty('--floor', `${floor}px`);
  el.style.setProperty('--peek', `${peek}px`);
  // A few pixels of difference between pages is nothing; he stays put for that.
  if (Math.abs(floor - taken.floor) < 14 && Math.abs(peek - taken.peek) < 14) return;
  taken.floor = floor; taken.peek = peek;
  stand();
  for (const fn of watchers) fn();
}

// The room he has: under the switch and the buttons at the top, above the notebook's edge at the bottom.
const safeTop = () => parseFloat(getComputedStyle(document.documentElement).paddingTop) || 0;
export const space = { top: () => safeTop() + 110, bottom: () => taken.floor + taken.peek + 36, card: () => safeTop() + 22 };

// Keeps the room in step with him. The 3D figure calls this after every drawing;
// before that, stand() does. x and y are where on the screen the camera looks: a
// point camera-high above the spot he stands on. Nothing here changes while he spins.
const mul = (a, b) => [0, 1, 2].map(r => [0, 1, 2].map(c => a[r][0] * b[0][c] + a[r][1] * b[1][c] + a[r][2] * b[2][c]));
const css = m => { const k = m[2][2], v = [m[0][0], m[1][0], 0, m[2][0], m[0][1], m[1][1], 0, m[2][1], 0, 0, k, 0, m[0][2], m[1][2], 0, k]; return `matrix3d(${v.map(n => +(n / k).toFixed(9)).join(',')})`; };
let last = '', seenFrom = null;
export function placeRoom(from) {
  const { ppm, x, y, w, view } = seenFrom = from;
  const across = wideScreen.matches ? WIDER : ROOM.wide;
  const key = [ppm, x, y, w, view.zoom, view.pitch, view.panX, view.panY, across].map(n => n.toFixed(4)).join();
  if (key === last) return;
  last = key;
  const { back: D, high: E, wall: W } = TAKEN, s = Math.sin(view.pitch), c = Math.cos(view.pitch);
  const p = ppm * Math.max(1, w * 1.06 / (across * ppm)), wide = across * p, tall = ROOM.tall * p;
  // a dot of the picture, as a line of sight: meters from the middle of the lens
  const seen = [[1 / p, 0, -ROOM.x * across], [0, -1 / p, ROOM.y * ROOM.tall - E], [0, 0, 1]];
  // that line of sight, to the place in the room it hits: x, up, toward us, and a scale. The camera then looks from its new place.
  const look = (X, U, Z, K) => {
    // from what the camera looks at (he may have been moved over): right, up and away
    const u = [0, 1, 2].map(i => U[i] - (E + view.panY) * K[i]), f = p * view.zoom * D;
    const q = X.map((n, i) => n - view.panX * K[i]), up = u.map((n, i) => n * c - Z[i] * s), far = K.map((n, i) => D * n - u[i] * s - Z[i] * c);
    return [q.map((n, i) => f * n + x * far[i]), up.map((n, i) => -f * n + y * far[i]), far];
  };
  const t = (D + W) / D, floor = look([-E, 0, 0], [0, 0, 0], [0, D, D * E], [0, 1, 0]), wall = look([t, 0, 0], [0, t, E], [0, 0, -W], [0, 0, 1]);
  const room = $('#room'), top = FOLD * tall;
  room.style.setProperty('--w', `${wide}px`);
  room.style.setProperty('--h', `${tall}px`);
  $('#room-wall').style.transform = css(mul(wall, seen));
  $('#room-floor').style.transform = css(mul(mul(floor, seen), [[1, 0, 0], [0, 1, top], [0, 0, 1]]));
  for (const { el, place: [across_, down, wide_, tall_, deep] } of pieces.values()) {      // an upright sheet at its own distance
    const far = (D + deep) / D, sheet = look([far, 0, 0], [0, far, E], [0, 0, -deep], [0, 0, 1]);
    el.style.width = `${wide_ * p}px`; el.style.height = `${tall_ * p}px`;
    el.style.transform = css(mul(mul(sheet, seen), [[1, 0, (ROOM.x * across + across_ - wide_ / 2) * p], [0, 1, down * p], [0, 0, 1]]));
  }
  room.style.setProperty('--soft', Math.max(0, Math.min(1, (view.zoom - 1.05) / 0.7)).toFixed(3));
}

// Before the 3D figure is here: the room and the still picture of him, placed
// with the same sums the figure uses (half and placeCamera in figure3d.js).
let live = false;
export function stand() {
  if (live) return;
  $('#room').style.setProperty('--fold', FOLD);
  const el = $('#garage'), w = el.clientWidth, h = el.clientHeight;
  if (!w || !h) return;
  const top = space.top(), bottom = space.bottom(), free = Math.max(80, h - top - bottom);
  const half = Math.max(HIM.tall * 0.515, HIM.wide * 0.52 * free / Math.max(80, w)) * h / free;
  const ppm = h / (2 * half), over = free - HIM.tall * 1.03 * ppm;
  const floorX = w / 2 + HIM.footX * ppm, floorY = h / 2 + (top - bottom) / 2 + Math.max(0, over) * 0.36 + HIM.footY * ppm;
  placeRoom({ ppm, x: floorX, y: floorY - TAKEN.high * ppm, w, h, view: { zoom: 1, panX: 0, panY: 0, pitch: 0 } });
  Object.assign($('#him').style, { left: `${floorX - HIM.left * ppm}px`, top: `${floorY - HIM.above * ppm}px`, width: `${HIM.w * ppm}px`, height: `${HIM.h * ppm}px` });
}
// The live figure has been drawn: the still picture steps out on the next
// frame, so there is never a moment with nobody there.
export function heIsHere() {
  if (live) return;
  live = true;
  requestAnimationFrame(() => requestAnimationFrame(() => { $('#him').hidden = true; }));
}

// The things in the gym (app/gym.js), each standing by itself at its own distance, so they stay
// upright when the floor tips.
const pieces = new Map();      // which thing -> { el, place }
const dark = () => document.documentElement.dataset.look === 'garage';
const file = look => `art/gym-${look}${dark() ? '-down' : ''}.webp`;
export function gymPicture(look) {
  const img = document.createElement('img');
  img.alt = ''; img.decoding = 'async'; img.dataset.gym = look; img.src = file(look);
  return img;
}
// The small picture of a place, or of a wall, for the strip on the Map.
export function roomPicture(kind, id) {
  const img = document.createElement('img');
  img.alt = ''; img.decoding = 'async'; img.dataset.gym = `${kind}-${id}`; img.src = file(img.dataset.gym);
  return img;
}
let notebook = () => ({ pages: [] });
// What stands in the place he is in: every thing the way it has been earned, by name and picture.
function standingIn(data, spot) {
  const out = new Map(GYM.filter(t => t.spot === spot.id).map(t => [t.id, lookOf(data, t)]));
  for (const id of [...spot.always, ...(wideScreen.matches ? spot.wide : [])]) out.set(id, id);
  return out;
}
// Puts it all out. Done again when the Map opens.
export function fillRoom() {
  refresh3d();
  const data = notebook(), spot = spotOf(data), out = standingIn(data, spot), el = $('#garage');
  el.dataset.spot = spot.id; el.dataset.wall = wallOf(data, spot);      // which room and shadows: styles/rooms.css
  for (const [id, { el }] of pieces) if (!out.has(id)) { el.remove(); pieces.delete(id); }
  let fresh = false;
  for (const [id, look] of out) {
    const had = pieces.get(id);
    if (had?.el.dataset.gym === look) continue;
    const el = had?.el || gymPicture(look);
    el.dataset.gym = look; el.src = file(look); el.dataset.thing = id; el.className = 'room-thing';
    pieces.set(id, { el, place: PLACES[look] });
    fresh = true;
  }
  if (!fresh) return;
  // the ones farther back first, so the nearer ones stand in front of them
  $('#room-things').replaceChildren(...[...pieces.values()].sort((a, b) => b.place[4] - a.place[4]).map(p => p.el));
  last = ''; if (seenFrom) placeRoom(seenFrom);
}
// A thing shown as it would look once earned, for a moment: the same spot, the other picture.
// fillRoom puts it back the way it really is.
export function tryOn(id, look) {
  if (gym3d) { const data = notebook(); gym3d.setThings(gym3d.piecesFor(GYM.map(t => [t.id, t.id === id ? look : lookOf(data, t)]))); }
  const had = pieces.get(id);
  if (!had || !PLACES[look]) return false;
  had.el.dataset.gym = look; had.el.src = file(look); had.el.classList.add('is-preview'); had.place = PLACES[look];
  last = ''; if (seenFrom) placeRoom(seenFrom);
  return true;
}
// He walks to another area, or the walls change. It is one gym, so going to another area is turning and
// walking inside it: the room goes past the way the plan says (sideOf in app/gym.js), dims for a moment,
// and the new area comes in from the other side. New walls only dim and come up. The pictures are ready
// before anything moves, so nothing fills in while you watch.
let walking = 0;
export async function changeRoom(change) {
  if (gym3d) {      // the real gym: he walks there through it
    const from = spotOf(notebook()).id;
    change();
    const data = notebook(), spot = spotOf(data);
    fillRoom();
    $('#garage').dataset.spot = spot.id; $('#garage').dataset.wall = wallOf(data, spot);
    await gym3d.setWalls(wallsOf(data));
    gym3d.setArea(spot.id, { walk: from !== spot.id && !matchMedia('(prefers-reduced-motion: reduce)').matches });
    return;
  }
  const turn = ++walking, dip = $('#room-dip'), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const from = spotOf(notebook()).id;
  change();
  const data = notebook(), spot = spotOf(data), probe = document.createElement('i');
  probe.className = 'room-probe'; probe.dataset.spot = spot.id; probe.dataset.wall = wallOf(data, spot); document.body.append(probe);
  const seen = getComputedStyle(probe).backgroundImage; probe.remove();
  const wait = [...[...seen.matchAll(/url\("([^"]+)"\)/g)].map(m => m[1]), ...[...standingIn(data, spot).values()].map(file)]
    .map(src => { const img = new Image(); img.src = src; return img.decode().catch(() => {}); });
  const way = still ? 0 : sideOf(from, spot.id), parts = ['#room-wall', '#room-floor', '#room-things'].map(s => $(s));
  const fade = (to, ms, easing = 'ease') => dip.animate([{ opacity: getComputedStyle(dip).opacity }, { opacity: to }], { duration: still ? 1 : ms, easing, fill: 'forwards' }).finished.catch(() => {});
  const go = (a, b, ms, easing) => Promise.all(parts.map(el => el.animate([{ translate: a }, { translate: b }], { duration: ms, easing }).finished.catch(() => {})));
  await Promise.race([Promise.all(wait), new Promise(done => setTimeout(done, 4000))]);
  if (turn !== walking) return;
  const across = `${(way * 16).toFixed(0)}vw 0`, back = `${(-way * 16).toFixed(0)}vw 0`;
  await (way ? Promise.all([go('0 0', across, 230, 'cubic-bezier(.5,0,.9,.6)'), fade(1, 230, 'ease-in')]) : fade(1, 170));
  if (turn !== walking) return;
  fillRoom();
  await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
  if (turn !== walking) return;
  await (way ? Promise.all([go(back, '0 0', 320, 'cubic-bezier(.15,.5,.35,1)'), fade(0, 320, 'ease-out')]) : fade(0, 320));
}
// ---------- the gym in real 3D (app/figure/gym3d.js), once the live figure is here
// Until it is in, and wherever it can't be drawn, the pictures above stand in for it.
let gym3d = null;
const wallsOf = data => Object.fromEntries(SPOTS.map(s => [s.id, wallOf(data, s)]));
const lightsOf = () => (dark() ? 'dim' : 'day');
export async function gymIn3D(fig) {
  // the one-file preview (tools/build-preview.py) has no room for the gym's files: it keeps the pictures
  if (gym3d || window.COMPOSITION_MODEL || new URLSearchParams(location.search).has('flat')) return;
  try {
    const mod = await import('./figure/gym3d.js'), data = notebook();
    const g = await mod.addGym(fig, { look: lightsOf(), area: spotOf(data).id, walls: wallsOf(data), things: mod.piecesFor(GYM.map(t => [t.id, lookOf(data, t)])) });
    g.piecesFor = mod.piecesFor;
    gym3d = g;
    $('#garage').classList.add('is-3d');
    refresh3d();
  } catch (e) { console.warn('the 3D gym could not load; the pictures stay', e); }
}
function refresh3d() {
  if (!gym3d) return;
  const data = notebook();
  gym3d.setThings(gym3d.piecesFor(GYM.map(t => [t.id, lookOf(data, t)])));
  gym3d.setWalls(wallsOf(data));
  gym3d.setLook(lightsOf());
}
export const gymIsLive = () => !!gym3d;
export const gymNow = () => gym3d;

// Which thing is at this spot of the screen: the smallest one there. { id, box }
export function thingAt(x, y) {
  let best = null;
  for (const [id, { el }] of pieces) {
    if (!GYM.some(t => t.id === id)) continue;
    const box = el.getBoundingClientRect(), slack = Math.max(0, (44 - Math.min(box.width, box.height)) / 2), area = box.width * box.height;
    if (x > box.left - slack && x < box.right + slack && y > box.top - slack && y < box.bottom + slack && (!best || area < best.area)) best = { id, box, area };
  }
  return best;
}

export function startGarage({ withHim, data }) {
  notebook = data;
  $('#him').hidden = !withHim;
  stand();
  fillRoom();
  addEventListener('resize', () => { stand(); fillRoom(); });
  // the lights go up or down: the same things, drawn in the other light
  new MutationObserver(() => { for (const img of document.querySelectorAll('img[data-gym]')) img.src = file(img.dataset.gym); gym3d?.setLook(lightsOf()); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-look'] });
}
