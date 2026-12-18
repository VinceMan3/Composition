// The live 3D figure on the Map tab: drag to spin it either way (a flick keeps
// it turning), tilt a little, pinch to zoom, two fingers to move when zoomed,
// tap a muscle from any angle. It can hit a bodybuilding pose and flex each
// muscle group.
//
// The figure is made once and kept, so coming back to the Map tab finds it as
// it was left (same pose, same turn) without loading it again. The Map page
// hands it a stage to sit in and is told about taps.
//
// The model is drawn from the Z-Anatomy models (CC BY-SA 4.0); the scripts that
// make it are in tools/art/3d/.

import { createFigure } from './figure3d.js';
import { makePoser } from './poser.js';
import { POSES, GROUPS, FLEX_MOVES } from './poses.js';

export { POSES, FLEX_MOVES };

// Where the model lives. The Claude preview page can't serve .bin files, so it
// sets window.COMPOSITION_MODEL to the model split into text files.
const MODEL = () => window.COMPOSITION_MODEL || 'model/figure.bin';
const INFO = 'model/figure.json';

const SPIN = 0.02;                    // turn per pixel dragged: a full turn in about a screen width
const TILT = 30 * Math.PI / 180;      // how far it tilts up or down
const MAX_ZOOM = 5;
const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

let made = null;   // the one figure, once loaded

// Can this phone draw it? (WebGL2, which nearly every phone from the last few years has.)
export function canDraw() {
  try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; }
}

const GROUP_OF = {};
for (const [g, list] of Object.entries(GROUPS)) for (const p of list) GROUP_OF[p] = g;
export const groupOf = part => GROUP_OF[part] || '';

function readColors() {
  const cs = getComputedStyle(document.documentElement);
  const g = n => cs.getPropertyValue(n).trim();
  return { ink: g('--map-ink'), shade: g('--map-shade'), tone: g('--map-tone'), light: g('--map-light'), red: g('--map-red') };
}

async function make() {
  const canvas = document.createElement('canvas');
  canvas.className = 'map-3d';
  canvas.setAttribute('aria-hidden', 'true');
  const info = await (await fetch(INFO)).json();
  const fig = await createFigure(canvas, { modelUrl: MODEL(), info, colors: readColors() });
  const poser = makePoser(fig, { groups: GROUPS, parts: info.parts });
  const view = { yaw: 0, pitch: 0, zoom: 1, panX: 0, panY: 0, lift: 0 };
  const m = { canvas, fig, poser, view, current: '', hooks: {}, flingId: 0 };
  hookTouches(m);
  return m;
}

// Loads the figure (once) and puts it on the stage. Resolves to the controls,
// or to null when it can't be drawn here (the flat drawing stays).
export async function attach(stage, hooks) {
  if (!canDraw()) return null;
  try {
    made = made || make();
    const m = await made;
    m.hooks = hooks;
    stage.prepend(m.canvas);   // behind the card, the hint and the buttons, where the flat drawing sits
    m.fig.setColors(readColors());
    m.fig.resize();
    return controls(m);
  } catch (e) {
    made = null;
    console.warn('3D figure could not load', e);
    return null;
  }
}

function controls(m) {
  const { fig, poser, view } = m;
  const apply = () => fig.setView(view);
  const facing = () => (Math.cos(view.yaw) >= 0 ? 'front' : 'back');
  // turning to a spot: the short way round, eased
  function turnTo(yaw, { dur = 700, zoomBack = true } = {}) {
    stopFling(m);
    let d = (yaw - view.yaw) % (2 * Math.PI);
    if (d > Math.PI) d -= 2 * Math.PI;
    if (d < -Math.PI) d += 2 * Math.PI;
    const from = { ...view };
    if (still()) {
      Object.assign(view, { yaw: from.yaw + d, pitch: 0 }, zoomBack ? { zoom: 1, panX: 0, panY: 0 } : {});
      apply(); m.hooks.turned?.(facing());
      return;
    }
    const t0 = performance.now();
    const step = now => {
      const t = Math.min(1, (now - t0) / dur);
      const e = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      view.yaw = from.yaw + d * e; view.pitch = from.pitch * (1 - e);
      if (zoomBack) { view.zoom = from.zoom + (1 - from.zoom) * e; view.panX = from.panX * (1 - e); view.panY = from.panY * (1 - e); }
      apply();
      if (t < 1) m.flingId = requestAnimationFrame(step);
      else { m.flingId = 0; m.hooks.turned?.(facing()); }
    };
    m.flingId = requestAnimationFrame(step);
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
    // slide the picture up so a muscle sits above the card (pixels)
    lift(px) { view.lift = px; apply(); },
    partRect(part) { fig.render(); return fig.partRect(part); },
    zoomed: () => view.zoom > 1.01,
    zoomOut() { turnTo(view.yaw, { dur: 400 }); },
    turnAround() { turnTo(view.yaw + Math.PI); },
    showSide(side) { if (facing() !== side) turnTo(side === 'back' ? Math.PI : 0); },
    pose(id) {
      const spec = POSES.find(p => p.id === id);
      if (spec) strike(spec, id, 950);
    },
    flex(group) {
      const move = FLEX_MOVES[group];
      if (!move) return false;
      strike({ ...move, flex: { [group]: 1 } }, `flex:${group}`, 650);
      return true;
    },
    relax() { m.current = ''; if (still()) poser.snap(poser.stand); else poser.relax(); },
    stop() { stopFling(m); },
  };
}

function stopFling(m) { cancelAnimationFrame(m.flingId); m.flingId = 0; }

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
  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size === 1) {
      stopFling(m);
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
      view.pitch = Math.max(-TILT, Math.min(TILT, g.pitch + dy * 0.006));
      apply();
      m.hooks.spun?.(Math.cos(view.yaw) >= 0 ? 'front' : 'back');
    } else if (g.kind === 'two' && pts.size >= 2) {
      const [a, b] = [...pts.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      view.zoom = Math.max(1, Math.min(MAX_ZOOM, g.zoom * d / g.d));
      const per = 1.95 / (canvas.clientHeight * view.zoom);   // meters per pixel, roughly
      view.panX = view.zoom > 1.01 ? g.panX - ((a.x + b.x) / 2 - g.mx) * per : 0;
      view.panY = view.zoom > 1.01 ? g.panY + ((a.y + b.y) / 2 - g.my) * per : 0;
      apply();
      m.hooks.zoomed?.(view.zoom > 1.01);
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
        lastTap = null;
        if (view.zoom > 1.01) Object.assign(view, { zoom: 1, panX: 0, panY: 0 });
        else {
          const per = 1.95 / canvas.clientHeight;
          Object.assign(view, { zoom: 2.6, panX: (x - r.width / 2) * per * Math.cos(view.yaw), panY: -(y - r.height / 2 + view.lift) * per });
        }
        apply();
        m.hooks.zoomed?.(view.zoom > 1.01);
      } else {
        lastTap = { t: now, x, y };
        fig.render();
        m.hooks.tap?.(fig.pick(x, y));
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
