// Papa's garage, always there behind the notebook, with him standing in it.
// Only the notebook ever moves (app/lower.js); the room stays where it is.
//
// The room is a picture that knows how big a meter is and where its floor is,
// so he can stand on it. Until the live 3D figure is ready (app/figure/) a
// still picture of him stands on the very same spot.

import { UNLOCKS, PLACES } from './unlocks.js';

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
const HIM = { tall: 1.7263, wide: 1.1695, footX: 0.0, footY: 0.8632, left: 0.6081, above: 1.9201, w: 1.2163, h: 2.1394 };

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
let last = '';
export function placeRoom({ ppm, x, y, w, h, view }) {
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

// The things that can be earned, each on its own place on the back wall's picture, so
// they tip with the room. An empty place shows until then. Done again whenever the Map opens.
let notebook = () => ({ pages: [] });
export function fillRoom() {
  const wall = $('#room-wall'), across = wideScreen.matches ? WIDER : ROOM.wide, data = notebook();
  for (const { id, day } of UNLOCKS) {
    let el = wall.querySelector(`[data-unlock="${id}"]`);
    if (!el) { el = document.createElement('i'); el.dataset.unlock = id; el.className = 'room-thing'; wall.append(el); }
    const { x, y, w, h } = PLACES[id], at = { left: (x - w / 2) / across + 0.5, width: w / across, top: (y - h / 2) / ROOM.tall, height: h / ROOM.tall };
    for (const side in at) el.style[side] = `calc(var(${side === 'left' || side === 'width' ? '--w' : '--h'}) * ${at[side].toFixed(5)})`;
    el.dataset.day = day(data);
    el.style.backgroundImage = `var(--room-${id}${el.dataset.day ? '' : '-empty'})`;
  }
}
// What is at this spot of the screen, if anything: { id, day, box }.
export function thingAt(x, y) {
  for (const el of document.querySelectorAll('.room-thing')) {
    const box = el.getBoundingClientRect(), slack = Math.max(4, (44 - box.width) / 2);
    if (x > box.left - slack && x < box.right + slack && y > box.top - slack && y < box.bottom + slack) return { id: el.dataset.unlock, day: el.dataset.day, box };
  }
  return null;
}

export function startGarage({ withHim, data }) {
  notebook = data;
  $('#him').hidden = !withHim;
  stand();
  fillRoom();
  addEventListener('resize', () => { stand(); fillRoom(); });
}
