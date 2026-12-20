// Papa's garage, always there behind the notebook, with him standing in it.
// Only the notebook ever moves (app/lower.js); the room stays where it is.
//
// The room is a picture that knows how big a meter is and where its floor is,
// so he can stand on it. Until the live 3D figure is ready (app/figure/) a
// still picture of him stands on the very same spot.

const $ = s => document.querySelector(s);

// The garage pictures (art/garage-*.webp): meters across and up, and where on
// them he stands, as a share of the width and height. A wide screen gets a
// wider picture of the same room; the switch is in content/colors.css too.
const ROOM = { wide: 2.594, tall: 4.4, x: 0.5, y: 3.05 / 4.4 }, WIDER = 6.046;
const wideScreen = matchMedia('(min-width: 620px)');

// Him, standing easy: how tall and wide the 3D figure counts him, in meters, and
// how far the spot between his feet is from the middle. tools/art/clay/still.py
// takes the still picture and prints these numbers.
const HIM = { tall: 1.7479, wide: 1.1695, footX: 0, footY: 0.8734, left: 0.6095, above: 1.9205, w: 1.219, h: 2.1411 };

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

// Keeps the room in step with him. The 3D figure calls this after every
// drawing; before that, stand() works the same numbers out on its own.
export function placeRoom({ ppm, floorX, floorY, w, h, view }) {
  const room = $('#room');
  const z = 1 + (view.zoom - 1) * 0.45;       // the wall is further off, so it grows less
  const across = wideScreen.matches ? WIDER : ROOM.wide;
  const wide = Math.max(across * ppm, w * 1.06), tall = wide * ROOM.tall / across;
  // with Reduce Motion on, the wall holds still from side to side while he turns
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const x = w / 2 + (calm ? 0 : floorX - w / 2) * z - view.panX * ppm * 0.45 * z;
  const y = h / 2 + (floorY - h / 2) * z + view.panY * ppm * 0.45 * z + view.lift;
  // never past the picture's own edges
  const left = Math.min(0, Math.max(w - wide * z, x - ROOM.x * wide * z));
  room.style.width = `${wide}px`;
  room.style.height = `${tall}px`;
  room.style.transform = `translate(${left.toFixed(2)}px, ${Math.min(0, y - ROOM.y * tall * z).toFixed(2)}px) scale(${z.toFixed(4)})`;
  room.style.setProperty('--soft', Math.max(0, Math.min(1, (view.zoom - 1.05) / 0.7)).toFixed(3));
}

// Before the 3D figure is here: the room and the still picture of him, placed
// with the same sums the figure uses (half and placeCamera in figure3d.js).
let live = false;
export function stand() {
  if (live) return;
  const el = $('#garage'), w = el.clientWidth, h = el.clientHeight;
  if (!w || !h) return;
  const top = space.top(), bottom = space.bottom(), free = Math.max(80, h - top - bottom);
  const half = Math.max(HIM.tall * 0.515, HIM.wide * 0.52 * free / Math.max(80, w)) * h / free;
  const ppm = h / (2 * half), over = free - HIM.tall * 1.03 * ppm;
  const floorX = w / 2 + HIM.footX * ppm, floorY = h / 2 + (top - bottom) / 2 + Math.max(0, over) * 0.36 + HIM.footY * ppm;
  placeRoom({ ppm, floorX, floorY, w, h, view: { zoom: 1, panX: 0, panY: 0, lift: 0 } });
  Object.assign($('#him').style, { left: `${floorX - HIM.left * ppm}px`, top: `${floorY - HIM.above * ppm}px`, width: `${HIM.w * ppm}px`, height: `${HIM.h * ppm}px` });
}
// The live figure has been drawn: the still picture steps out on the next
// frame, so there is never a moment with nobody there.
export function heIsHere() {
  if (live) return;
  live = true;
  requestAnimationFrame(() => requestAnimationFrame(() => { $('#him').hidden = true; }));
}

export function startGarage({ withHim }) {
  $('#him').hidden = !withHim;
  stand();
  addEventListener('resize', stand);
}
