// The live 3D figure on the Map tab: he stands in Papa's garage, in clay. Drag
// to spin him either way (a flick keeps him turning), tilt a little, pinch to
// zoom, two fingers to move when zoomed, tap a muscle from any angle. He can
// hit a bodybuilding pose and flex each muscle group.
//
// The figure is made once and kept, so coming back to the Map tab finds him as
// he was left (same pose, same turn) without loading him again. The Map page is
// told about taps.
//
// He turns on the spot between his feet and the room stays where it is. Dragging up
// or down moves the camera, and the room with it (app/garage.js): his feet never
// leave the floor. The room goes soft, like a lens, when you zoom in.
//
// The model is made from the Z-Anatomy models (CC BY-SA 4.0); the scripts that
// make it are in tools/art/clay/.

import { createFigure, CAMERA } from './figure3d.js';
import { makePoser } from './poser.js';
import { POSES, GROUPS, FLEX_MOVES } from './poses.js';
import { placeRoom, heIsHere, gymIn3D, gymNow } from '../garage.js';
import { makeLifter } from './lifts.js';

export { POSES, FLEX_MOVES };

// Where the model lives. The Claude preview page can't serve .bin files, so it
// sets window.COMPOSITION_MODEL to the model split into text files.
const MODEL = () => window.COMPOSITION_MODEL || 'model/figure.bin';
const INFO = 'model/figure.json';

const SPIN = 0.02;                    // turn per pixel dragged: a full turn in about a screen width
const TILT = 12 * Math.PI / 180;      // how far you can look down on him
const LOW = -3 * Math.PI / 180;       // and up at him: any lower and you would be under the floor
const MAX_ZOOM = 5;
const STEP_BACK = 0.84;               // how small he gets behind a muscle card, so most of him shows
const HEAD = 1.82;                    // the top of his hair, in meters off the floor
const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

let made = null;   // the one figure, once loaded

const GROUP_OF = {};
for (const [g, list] of Object.entries(GROUPS)) for (const p of list) GROUP_OF[p] = g;
export const groupOf = part => GROUP_OF[part] || '';

// The clay and the lamps, from content/colors.css.
function readColors() {
  const cs = getComputedStyle(document.documentElement);
  const g = n => cs.getPropertyValue(n).trim();
  return {
    clay: g('--clay'), deep: g('--clay-deep'), hair: g('--clay-hair'), trunks: g('--clay-trunks'), line: g('--clay-line'), red: g('--clay-red'),
    key: g('--lamp'), keyPower: g('--lamp-power'), fill: g('--lamp-fill'), fillPower: g('--lamp-fill-power'),
    rim: g('--lamp-rim'), rimPower: g('--lamp-rim-power'), sky: g('--lamp-room'), ground: g('--lamp-floor'), skyPower: g('--lamp-room-power'),
  };
}

async function make() {
  const canvas = document.createElement('canvas');
  canvas.className = 'map-3d';
  canvas.setAttribute('aria-hidden', 'true');
  const info = await (await fetch(INFO)).json();
  const fig = await createFigure(canvas, { modelUrl: MODEL(), info, colors: readColors() });
  const poser = makePoser(fig, { groups: GROUPS, parts: info.parts });
  const view = { yaw: 0, pitch: 0, zoom: 1, panX: 0, panY: 0, lift: 0, top: 0, bottom: 0, side: 0 };
  const m = { canvas, fig, poser, view, current: '', hooks: {}, flingId: 0, byHand: false, spot: {} };
  fig.setView(view);
  fig.onFrame = f => { m.frame = f; placeRoom(f); };
  hookTouches(m);
  gymIn3D(fig);      // the real gym comes in behind him when it has loaded; the pictures stand in till then
  return m;
}

// Loads the figure (once) and stands him in the garage: view is the element the
// garage picture is in. Resolves to the controls, or to null when he can't be
// drawn here (the Map goes back on paper then).
export async function attach(view, hooks) {
  try {
    made = made || make();
    const m = await made;
    m.hooks = hooks;
    if (!m.canvas.isConnected) view.append(m.canvas);
    m.fig.setColors(readColors());
    m.fig.resize();
    return controls(m);
  } catch (e) {
    made = null;
    console.warn('3D figure could not load', e);
    return null;
  }
}

// For tools/art/clay/still.py, which takes the still picture of him.
export async function figure() { const m = await made; return { ...m, frame: m.frame, recolor: () => m.fig.setColors(readColors()) }; }

// For the checks: the biggest each muscle shows from any side, in square pixels, as he stands.
export async function reach(turns = 24) {
  const { fig } = await made, was = fig.getView(), best = {};
  for (const part of fig.info.parts) best[part] = 0;
  for (let i = 0; i < turns; i++) {
    fig.setView({ yaw: i / turns * 2 * Math.PI, pitch: 0, zoom: 1, panX: 0, panY: 0, lift: 0 });
    fig.render();
    for (const [part, r] of fig.partRects()) best[part] = Math.max(best[part], r.count);
  }
  fig.setView(was);
  fig.render();
  return best;
}

// For the checks: where every muscle is on the screen right now.
export async function seen() { const { fig } = await made; fig.render(); return fig.partRects(); }

const inOut = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const out = t => 1 - Math.pow(1 - t, 3);

// Moves the view to a new one, eased. A finger on the figure stops it.
function glide(m, to, { dur = 420, ease = out, done } = {}) {
  stopFling(m);
  to = { ...m.spot, ...to };   // on his way to his own spot too, whatever else the move is
  const { view, fig } = m, from = { ...view };
  if (still()) { Object.assign(view, to); fig.setView(view); done?.(); return; }
  const t0 = performance.now();
  const step = now => {
    const t = Math.min(1, Math.max(0, (now - t0) / dur)), e = ease(t);
    for (const k of Object.keys(to)) view[k] = from[k] + (to[k] - from[k]) * e;
    fig.setView(view);
    if (t < 1) m.flingId = requestAnimationFrame(step);
    else { m.flingId = 0; done?.(); }
  };
  m.flingId = requestAnimationFrame(step);
}
const BACK = { zoom: 1, panX: 0, panY: 0 };

// A point on the stage, as meters from the middle of him.
function meters(m, x, y) {
  const { canvas, fig, view } = m;
  const ppm = canvas.clientHeight / (2 * fig.half()) * view.zoom;
  return { x: view.panX + (x + view.side / 2 - canvas.clientWidth / 2) / ppm, y: view.panY - (y - canvas.clientHeight / 2 - view.lift - fig.view.foot) / ppm, ppm };
}

function controls(m) {
  const { fig, poser, view } = m;
  const facing = () => (Math.cos(view.yaw) >= 0 ? 'front' : 'back');
  // turning to a spot: the short way round, eased
  function turnTo(yaw, { dur = 700, zoomBack = true } = {}) {
    let d = (yaw - view.yaw) % (2 * Math.PI);
    if (d > Math.PI) d -= 2 * Math.PI;
    if (d < -Math.PI) d += 2 * Math.PI;
    if (zoomBack) m.byHand = false;
    m.turning = true;
    glide(m, { yaw: view.yaw + d, pitch: 0, ...(zoomBack ? { ...BACK, lift: 0 } : {}) }, { dur, ease: inOut, done() { m.turning = false; m.hooks.zoomed?.(m.byHand); m.hooks.turned?.(facing()); } });
  }
  const faceOf = spec => (spec.face || 0) * Math.PI / 180;
  function strike(spec, id, dur) {
    m.current = id;
    if (still()) { poser.snap(spec); turnTo(faceOf(spec)); return; }
    poser.go(spec, { dur });
    turnTo(faceOf(spec), { dur });
  }
  return {
    get canvas() { return m.canvas; },
    facing,
    current: () => m.current,
    select(part) { fig.select(part); },
    heat(byPart) { fig.setHeat(byPart); },
    colors() { fig.setColors(readColors()); },
    resize() { fig.resize(); },
    // drawn and standing where he belongs: the still picture of him can go
    here() { fig.render(); heIsHere(); },
    // how many pixels the words take at the top and the bottom, and the pictures of the
    // poses down the right side: he stands in what is left. ease walks him over there.
    space(top, bottom, side = 0, ease = false) {
      m.spot = { top, bottom, side };
      if (ease && !m.turning) glide(m, { ...BACK, lift: 0 }, { dur: 320 });
      else if (!ease) fig.setView(Object.assign(view, m.spot));
    },
    partRect(part) { fig.render(); return fig.partRect(part); },
    partRects() { fig.render(); return fig.partRects(); },
    zoomed: () => m.byHand,
    zoomOut() { m.byHand = false; m.hooks.zoomed?.(false); glide(m, BACK, { dur: 400 }); },
    // Make room for a muscle's card. open is where the card's top edge is, in pixels down
    // the stage, and top the highest he may go. He steps back so most of him shows over the
    // card: his head at the top, or, for a low muscle, raised just enough that it clears the
    // card. If you have zoomed in by hand, he stays that close and the muscle is brought over.
    focus(part, open, top) {
      if (m.turning) return;                       // it is asked again once he has turned
      fig.render();
      const all = fig.partRect(part), mid = m.canvas.clientHeight / 2 + fig.view.foot;
      if (!all) { glide(m, { ...BACK, lift: (open + top) / 2 - mid }); return; }
      if (m.byHand) {
        const c = meters(m, (all.left + all.right) / 2, (all.top + all.bottom) / 2);
        glide(m, { panX: c.x, panY: c.y, lift: (open + top) / 2 - mid }, { dur: 460 });
        return;
      }
      const per = meters(m, 0, 0).ppm / view.zoom * STEP_BACK;
      const head = HEAD - CAMERA.high, low = meters(m, 0, all.bottom).y;
      glide(m, { zoom: STEP_BACK, panX: 0, panY: 0, lift: Math.min(top + head * per, open - 14 + low * per) - mid }, { dur: 420 });
    },
    unfocus() { glide(m, m.byHand ? { lift: 0 } : { ...BACK, lift: 0 }, { dur: 420 }); },
    turnAround() { turnTo(view.yaw + Math.PI); },
    showSide(side) { if (facing() !== side) turnTo(side === 'back' ? Math.PI : 0); },
    // The lifts (app/figure/lifts.js): only once the real gym is in, as he needs its bar.
    canLift: () => !!gymNow(),
    lifting: () => m.lifter?.playing() || '',
    lift(id) {
      const gym = gymNow();
      if (!gym) return false;
      m.lifter ||= makeLifter(fig, poser, { groups: GROUPS, parts: fig.info.parts, gym });
      stopFling(m);
      view.yaw = 0; fig.setView(view);
      if (!m.lifter.start(id)) return false;
      m.current = `lift:${id}`;
      const bench = id === 'bench';      // the bench from past his feet and a little above, so the near plate is out of the way
      glide(m, { yaw: bench ? 1.15 : 0.62, pitch: (bench ? 30 : 4) * Math.PI / 180, ...BACK, lift: 0 }, { dur: 900, ease: inOut });
      return true;
    },
    stopLift() {
      if (!m.lifter?.playing()) return false;
      m.lifter.stop(); m.current = ''; poser.snap(poser.stand); m.hooks.lifted?.();
      turnTo(0);
      return true;
    },
    pose(id) {
      this.stopLift();
      const spec = POSES.find(p => p.id === id);
      if (spec) strike(spec, id, 950);
    },
    flex(group) {
      const move = FLEX_MOVES[group];
      if (!move) return false;
      strike({ ...move, flex: { [group]: 1 } }, `flex:${group}`, 650);
      return true;
    },
    // after Flex it: stand easy again, square to the front or the back
    settle() { if (!m.current.startsWith('flex:')) return false; this.relax(); turnTo(facing() === 'back' ? Math.PI : 0); return true; },
    relax() { this.stopLift(); m.current = ''; if (still()) poser.snap(poser.stand); else poser.relax(); },
    stop() { stopFling(m); },
  };
}

function stopFling(m) { cancelAnimationFrame(m.flingId); m.flingId = 0; m.turning = false; }

// What a tap means. A fingertip is wider than the smallest muscles, so one that
// hardly shows wins when the tap lands right beside it.
const TINY = 320, REACH = 9;   // square pixels, and pixels
function tapped(fig, x, y) {
  const hit = fig.pick(x, y), all = fig.partRects(), size = p => all.get(p)?.count || Infinity;
  let best = hit, how = hit ? 0.35 * REACH : REACH + 1;
  for (const [part, d] of fig.near(x, y, REACH)) if (part !== hit && (!hit || (size(part) < TINY && size(hit) > 3 * size(part))) && d < how) { best = part; how = d; }
  return best;
}

// ---------- touch ----------
function hookTouches(m) {
  const { canvas, fig, view } = m;
  const apply = () => fig.setView(view);
  const pts = new Map();
  let g = null;
  let moved = false;
  let lastTap = null;
  function fling(vel) {
    if (still()) return;
    stopFling(m);
    let t0 = performance.now();
    const step = now => {
      const dt = Math.min(40, now - t0); t0 = now;
      view.yaw += vel * dt;
      vel *= Math.pow(0.0035, dt / 1000);   // most of the speed gone in about a second
      apply();
      m.hooks.spun?.(Math.cos(view.yaw) >= 0 ? 'front' : 'back');
      m.flingId = Math.abs(vel) > 0.00004 ? requestAnimationFrame(step) : 0;
    };
    m.flingId = requestAnimationFrame(step);
  }
  const mark = on => { m.byHand = on; m.hooks.zoomed?.(on); };
  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size === 1) {
      stopFling(m);
      fig.setView(Object.assign(view, m.spot));
      g = { kind: 'one', x: e.clientX, y: e.clientY, yaw: view.yaw, pitch: view.pitch, t: e.timeStamp, last: e.clientX, vel: 0 };
      moved = false;
    } else if (pts.size === 2) {
      const [a, b] = [...pts.values()];
      g = { kind: 'two', d: Math.hypot(a.x - b.x, a.y - b.y) || 1, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2, zoom: view.zoom, panX: view.panX, panY: view.panY };
      moved = true;
    }
  });
  canvas.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId) || !g) return;
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (g.kind === 'one' && pts.size === 1) {
      const dx = e.clientX - g.x, dy = e.clientY - g.y;
      if (!moved && Math.hypot(dx, dy) < 7) return;
      moved = true;
      view.yaw = g.yaw - dx * SPIN;
      const dt = Math.max(1, e.timeStamp - g.t);
      g.vel = g.vel * 0.6 + (-(e.clientX - g.last) * SPIN / dt) * 0.4;
      g.t = e.timeStamp; g.last = e.clientX;
      view.pitch = Math.max(LOW, Math.min(TILT, g.pitch + dy * 0.006));
      apply();
      m.hooks.spun?.(Math.cos(view.yaw) >= 0 ? 'front' : 'back');
    } else if (g.kind === 'two' && pts.size >= 2) {
      const [a, b] = [...pts.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      view.zoom = Math.max(1, Math.min(MAX_ZOOM, g.zoom * d / g.d));
      const per = 2 * fig.half() / (canvas.clientHeight * view.zoom);   // meters per pixel
      view.panX = view.zoom > 1.01 ? g.panX - ((a.x + b.x) / 2 - g.mx) * per : 0;
      view.panY = view.zoom > 1.01 ? g.panY + ((a.y + b.y) / 2 - g.my) * per : 0;
      apply();
      mark(view.zoom > 1.01);
    }
  });
  const up = e => {
    if (!pts.has(e.pointerId)) return;
    pts.delete(e.pointerId);
    if (pts.size) return;
    if (g && g.kind === 'one' && !moved) {
      const r = canvas.getBoundingClientRect();
      const x = e.clientX - r.left, y = e.clientY - r.top;
      const now = performance.now();
      // a second tap on the same spot zooms in there, or back out
      if (lastTap && now - lastTap.t < 320 && Math.hypot(x - lastTap.x, y - lastTap.y) < 30) {
        const to = m.byHand ? BACK : { zoom: 2.9, panX: lastTap.at.x, panY: lastTap.at.y };
        lastTap = null;
        mark(!m.byHand);
        glide(m, to, { dur: 320 });
      } else {
        lastTap = { t: now, x, y, at: meters(m, x, y) };
        fig.render();
        m.hooks.tap?.(tapped(fig, x, y), { x: e.clientX, y: e.clientY });
      }
    } else if (g && g.kind === 'one' && e.timeStamp - g.t < 100 && Math.abs(g.vel) > 0.0006) {
      fling(g.vel);   // let go while still moving: it keeps turning
    }
    g = null;
  };
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', e => { pts.delete(e.pointerId); g = null; });
  // iPhone's own pinch would zoom the whole page
  for (const name of ['gesturestart', 'gesturechange']) canvas.addEventListener(name, e => e.preventDefault());
  addEventListener('resize', () => { if (canvas.isConnected) fig.resize(); });
}
