// The muscle map: the clay figure, standing in Papa's garage. It is not a page: the
// notebook comes down (app/lower.js) and this is written straight on the room. Tap
// a muscle and it turns red, the notebook drops out of sight, he steps back, and its
// trading card flips up from the bottom.
// Pinch or double-tap to zoom in on small muscles, drag to look around.
// "Turn" shows the other side; "List" brings the notebook up with every muscle
// written out (pages/list.js). "This week" shades each muscle by how many
// sets it got this week, in four steps, with a legend.
//
// The figure is live 3D (app/figure/map3d.js): spin him, tap a muscle from any
// angle, pick a pose, and Flex it from a muscle's card. A phone that can't draw
// him has the Map as a page in the notebook instead, with the flat drawing on paper,
// front or back, and everything else works the same. "room" below tells the two apart.

import { h } from '../ui.js';
import { PARTS, partById, groupById, partsFor, training, heatStep } from '../muscles.js';
import { allLifts, lastTime } from '../log.js';
import { loadFigure, W, H } from '../mapart.js';
import { muscleCard } from '../musclecard.js';
import { muscleList, shadeList } from './list.js';
import { taken, onTaken, space, fillRoom, thingAt, changeRoom, roomPicture } from '../garage.js';
import { GYM, standing, SPOTS, WALLS, spotOf, wallOf } from '../gym.js';
import { planDrawing, markPlan } from '../plan.js';
import { unitOf, show } from '../units.js';

const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
const shows = (part, view) => part.view === 'both' || part.view === view;
const MAX_ZOOM = 4;

export function render(el, ctx) {
  const { words, sound, store } = ctx;
  const w = words.map;
  const room = ctx.inGarage(); // in the garage, or on paper?
  // Where things were left, so coming back from a lift page finds the same card.
  const kept = ctx.state.map || {};
  const state = { view: kept.view === 'back' ? 'back' : 'front', part: kept.part || '', flipped: !!kept.flipped, list: !room && !!kept.list, week: !!kept.week };
  const save = () => { ctx.state.map = { ...state }; };
  const figures = {};
  let card = null;
  let gone = false;
  let f3 = null;      // the 3D figure's controls, once it is here
  let three = null;   // and its module (poses, flex moves)

  // Worked out once for this visit: sets per part, and the lifts per part.
  const data = store.get();
  const lifts = allLifts(data);
  const mine = new Set(lifts.filter(l => lastTime(data, l.id)).map(l => l.id));
  const byPart = new Map(PARTS.map(p => [p.id, { main: [], help: [] }]));
  for (const lift of lifts) {
    const { works, helps } = partsFor(lift);
    for (const id of works) byPart.get(id).main.push(lift);
    for (const id of helps) byPart.get(id).help.push(lift);
  }
  const yoursFirst = list => [...list].sort((a, b) => Number(mine.has(b.id)) - Number(mine.has(a.id)));
  const info = {
    train: training(data),
    lifts: id => [
      ...yoursFirst(byPart.get(id).main).map(lift => ({ lift, role: 'main', mine: mine.has(lift.id) })),
      ...yoursFirst(byPart.get(id).help).map(lift => ({ lift, role: 'helps', mine: mine.has(lift.id) })),
    ],
  };

  // ----- the header -----
  const heading = h('h1', { class: 'heading map-heading' });
  const turnButton = h('button', { class: 'btn btn-line btn-small map-turn', type: 'button', 'data-sound': 'none', 'aria-label': w.turn, onClick: () => turn() },
    h('span', { 'aria-hidden': 'true' }, '↻ '), w.turnShort);
  const poseButton = h('button', { class: 'btn btn-line btn-small map-pose-btn', type: 'button', hidden: true, 'aria-expanded': 'false', onClick: () => openPoses() }, w.pose);
  const moveButton = h('button', { class: 'btn btn-line btn-small map-move-btn', type: 'button', hidden: true, 'aria-expanded': 'false', onClick: () => openMoves() }, w.move);
  const listButton = h('button', { class: 'btn btn-line btn-small map-list-btn', type: 'button', 'aria-pressed': 'false', onClick: () => (room ? ctx.go('list') : showList(!state.list)) });

  // ----- the figure -----
  const turner = h('div', { class: 'map-turner' });
  const fig = h('div', { class: 'map-fig' }, turner);
  const hint = h('p', { class: 'map-hint' }, w.hint);
  const zoomOut = h('button', { class: 'map-zoomout', type: 'button', hidden: true, 'aria-label': w.zoomOut, onClick: () => zoomTo(1) },
    h('span', { 'aria-hidden': 'true' }, '−'));
  const listEl = h('div', { class: 'map-listview', hidden: true });
  const tabs = h('div', { class: 'map-tabs', role: 'group' });
  const dock = h('div', { class: 'map-dock', 'aria-live': 'polite' });
  // This week: the shading legend, and the switch between the two modes
  const steps = new Map(PARTS.map(p => [p.id, heatStep(info.train.get(p.id).week)]));
  const trainedAny = [...steps.values()].some(Boolean);
  const legend = h('div', { class: 'map-legend' },
    h('p', { class: 'label map-legend-title' }, w.legendTitle),
    h('ol', { class: 'map-legend-steps' }, w.legendSteps.map((text, i) => h('li', { class: 'map-legend-step' },
      h('span', { class: 'map-swatch', style: `background: var(--heat-${i + 1})`, 'aria-hidden': 'true' }), text))));
  const modeButton = (on, text) => h('button', {
    class: 'map-mode', type: 'button', 'aria-pressed': String(state.week === on),
    onClick() { if (state.week !== on) showWeek(on); },
  }, text);
  const modes = h('div', { class: 'map-modes', role: 'group', 'aria-label': w.modeLabel }, modeButton(false, w.explore), modeButton(true, w.week));
  const stage = h('div', { class: 'map-stage' }, fig, legend, hint, zoomOut, listEl, dock);

  function showWeek(on) {
    state.week = on;
    for (const b of modes.children) b.setAttribute('aria-pressed', String((b === modes.children[1]) === on));
    for (const f of Object.values(figures)) f.heat(on ? steps : null);
    if (f3) f3.heat(on ? heatColors() : null);
    stage.classList.toggle('is-week', on);
    // the legend stands in for the hint; with nothing logged, the hint says so
    stage.classList.toggle('has-legend', on && trainedAny);
    hint.textContent = on && !trainedAny ? w.weekEmpty : f3 ? w.hint3d : w.hint;
    shadeList(listEl, w, on ? id => info.train.get(id).week : null);
    save();
    showHint();
  }

  function drawHeader() {
    heading.textContent = state.list ? w.listTitle : state.view === 'front' ? w.front : w.back;
    turnButton.hidden = state.list || !!f3;      // he turns with a finger; only the flat drawing needs a button
    poseButton.hidden = state.list || !f3;
    moveButton.hidden = state.list || !room;
    listButton.textContent = state.list ? w.figure : w.listShort;
    listButton.setAttribute('aria-label', state.list ? w.figure : w.list);
    listButton.setAttribute('aria-pressed', String(state.list));
  }

  function showView(view, { spin = true } = {}) {
    if (f3 && spin) f3.showSide(view);
    state.view = view;
    for (const [v, f] of Object.entries(figures)) f.el.classList.toggle('is-shown', v === view);
    drawHeader();
  }

  // ----- where the figure sits: its size, the zoom, and the slide for the card -----
  const zoom = { s: 1, x: 0, y: 0 }; // scale, and shift in page pixels
  let lift = 0;                       // how far the figure is slid up for the card
  let box = { left: 0, top: 0, width: 0, height: 0 };

  // Sizes from the layout, not the screen: a page turning in is drawn
  // squeezed for a moment, and that must not shrink or stretch the figure.
  const stageSize = () => ({ width: stage.clientWidth, height: stage.clientHeight });

  function size() {
    const r = stageSize();
    if (!r.height) return;
    let hgt = r.height - 30, wid = hgt * W / H;
    if (wid > r.width) { wid = r.width; hgt = wid * H / W; }
    box = { left: (r.width - wid) / 2, top: 2, width: wid, height: hgt };
    for (const f of Object.values(figures)) {
      Object.assign(f.el.style, { left: `${box.left}px`, top: `${box.top}px`, width: `${wid}px`, height: `${hgt}px` });
    }
  }

  // Keep the zoomed figure from being dragged off the page.
  function clamp() {
    const r = stageSize();
    if (zoom.s <= 1) { zoom.s = 1; zoom.x = 0; zoom.y = 0; return; }
    const minX = r.width - (box.left + box.width) * zoom.s, maxX = -box.left * zoom.s;
    const minY = r.height - 60 - (box.top + box.height) * zoom.s, maxY = 40 - box.top * zoom.s;
    zoom.x = Math.min(Math.max(zoom.x, Math.min(minX, maxX)), Math.max(minX, maxX));
    zoom.y = Math.min(Math.max(zoom.y, Math.min(minY, maxY)), Math.max(minY, maxY));
  }

  function place() {
    if (f3) { zoomOut.hidden = state.list || !f3.zoomed(); return; }
    fig.style.transform = `translate(${zoom.x}px, ${zoom.y + lift}px) scale(${zoom.s})`;
    zoomOut.hidden = state.list || zoom.s <= 1.01;
    stage.classList.toggle('is-zoomed', zoom.s > 1.01);
  }

  // Zoom so that the stage point (px, py) stays put.
  function zoomTo(s, px, py) {
    if (f3) { f3.zoomOut(); zoomOut.hidden = true; return; }
    const r = stageSize();
    if (px === undefined) { px = r.width / 2; py = r.height / 2; }
    const next = Math.min(Math.max(s, 1), MAX_ZOOM);
    zoom.x = px - (px - zoom.x) * (next / zoom.s);
    zoom.y = py - (py - (zoom.y + lift)) * (next / zoom.s) - lift;
    zoom.s = next;
    clamp();
    place();
    if (card) pan();
  }

  // Slide the figure so the picked muscle sits in the space above the card.
  function pan() {
    stage.style.setProperty('--dock-h', `${card ? dock.offsetHeight : 0}px`);
    if (f3) return pan3d();
    const f = figures[state.view];
    if (!f || !state.part || !card || state.list) {
      if (lift) { lift = 0; place(); }
      return;
    }
    const shapes = f.shapes(state.part);
    if (!shapes.length) return;
    const s = stage.getBoundingClientRect();
    const rects = shapes.map(e => e.getBoundingClientRect());
    // Where the muscle would be with no slide.
    const top = Math.min(...rects.map(b => b.top)) - s.top - lift;
    const bottom = Math.max(...rects.map(b => b.bottom)) - s.top - lift;
    const open = s.height - dock.offsetHeight; // the space above the card
    let dy = 0;
    if (bottom > open - 12 || top < 8) {
      dy = open / 2 - (top + bottom) / 2;
      dy = Math.max(dy, 12 - top);
    }
    lift = Math.round(dy);
    // Zoomed in, the muscle can also be off to one side: bring it into view.
    if (zoom.s > 1.01) {
      const left = Math.min(...rects.map(b => b.left)) - s.left;
      const right = Math.max(...rects.map(b => b.right)) - s.left;
      if (left < 8 || right > s.width - 8) {
        zoom.x += s.width / 2 - (left + right) / 2;
        clamp();
      }
    }
    place();
  }

  // The same for the 3D figure: find the muscle in the picture and slide the picture.
  function pan3d() {
    if (!state.part || !card) { f3.unfocus(); return; }
    f3.focus(state.part, stage.clientHeight - taken.floor - dock.offsetHeight, space.card());
  }

  // He stands between the switch at the top and the buttons at the bottom, and beside
  // the pictures of the poses while they are out.
  function space3d(ease = false) {
    if (f3) f3.space(space.top(), space.bottom(), strip ? strip.offsetWidth + 10 : 0, ease);
  }
  // The rest timer came or went: he moves with the notebook's edge.
  const offTaken = onTaken(() => { space3d(isOpen && !card); if (card) pan(); });

  // The line that says how it works: a few seconds is enough, once each time the app is opened.
  let hintTimer = 0;
  function showHint() {
    if (!room) return;
    clearTimeout(hintTimer);
    hint.classList.toggle('is-gone', !!ctx.state.hinted && !(state.week && !trainedAny));
    if (!isOpen || !f3) return;
    hintTimer = setTimeout(() => { hint.classList.add('is-gone'); ctx.state.hinted = true; }, 4500);
  }

  // This week's shades as colors, for the 3D figure.
  function heatColors() {
    const cs = getComputedStyle(document.documentElement);
    return new Map([...steps].filter(([, s]) => s).map(([id, s]) => [id, cs.getPropertyValue(`--heat-${s}`).trim()]));
  }

  // ----- the card -----
  function drawTabs(part) {
    const parts = PARTS.filter(p => p.group === part.group);
    tabs.hidden = parts.length < 2;
    tabs.setAttribute('aria-label', w.partsOf.replace('{group}', groupById.get(part.group).name));
    tabs.replaceChildren(...(parts.length < 2 ? [] : parts.map(p => h('button', {
      class: 'map-tab',
      type: 'button',
      'data-part': p.id,
      'aria-pressed': String(p.id === part.id),
      onClick(e) { e.stopPropagation(); if (p.id !== state.part) openCard(p.id, { flipped: !!card && card.isFlipped() }); },
    }, p.name))));
  }

  // The muscle turns red at once; the card is built a frame later, so the
  // red shows the moment your finger lifts.
  let pending = 0;
  function openCard(partId, { flipped = false, quiet = false, now = false, tapped = false } = {}) {
    const part = partById.get(partId);
    if (!part) return;
    // tapped on the 3D figure: it is in sight already, wherever the figure faces
    if (!state.list && !tapped && !shows(part, state.view)) showView(part.view);
    state.part = partId;
    state.flipped = flipped;
    for (const f of Object.values(figures)) f.pick(partId);
    if (f3) f3.select(partId);
    if (!quiet) sound.play('deal');
    for (const b of listEl.querySelectorAll('.map-part')) b.setAttribute('aria-pressed', String(b.dataset.part === partId));
    save();
    const ticket = ++pending;
    const build = () => { if (ticket === pending && !gone && state.part === partId) dealCard(part, flipped); };
    if (now || calm.matches) build();
    else requestAnimationFrame(() => setTimeout(build, 0));
  }

  function dealCard(part, flipped) {
    closePoses();
    if (room) ctx.notebook.card(true);
    const partId = part.id;
    const view = shows(part, state.view) ? state.view : part.view;
    const wasOpen = dock.classList.contains('is-open');
    card = muscleCard({
      ctx,
      partId,
      info,
      onLift(liftId, isFlipped) {
        state.flipped = isFlipped;
        save();
        ctx.state.openLift = liftId;
        ctx.state.liftFrom = 'map';
        ctx.go('lift');
      },
      onClose: closeCard,
    });
    if (flipped) card.flip(true, true);
    drawTabs(part);
    // Flex it: the figure does a small move that works this muscle
    const group = three && three.groupOf(partId);
    const flexIt = f3 && group && three.FLEX_MOVES[group] && h('button', {
      class: 'btn btn-small map-flex', type: 'button', 'data-sound': 'none',
      onClick(e) { e.stopPropagation(); if (f3.flex(group)) sound.play('flick'); },
    }, w.flexIt);
    dock.replaceChildren(h('div', { class: 'map-cardbar' }, tabs, flexIt || null), card.el);
    dock.classList.add('is-open');
    card.layout();
    hint.hidden = true;
    if (!wasOpen && room) flipUp(card.el);
    if (wasOpen && !calm.matches) card.el.animate([{ transform: 'translateY(10px) rotate(-1.2deg)', opacity: 0.5 }, { transform: 'none', opacity: 1 }], { duration: 150, easing: 'ease-out' });
    pan();
    save();
  }

  // In the garage a card comes up from behind the tabs with its back to you, and turns
  // over on the way.
  function flipUp(el) {
    if (calm.matches || !isOpen) return;
    const bar = dock.querySelector('.map-cardbar'), inner = el.querySelector('.tc-inner');
    const end = inner.classList.contains('is-flipped') ? 180 : 0;
    el.animate([
      { transform: `translateY(${Math.round(innerHeight * 0.6)}px)` },
      { transform: 'translateY(-26px) scale(1.03)', offset: 0.6, easing: 'ease-in' },
      { transform: 'none' },
    ], { duration: 480, easing: 'cubic-bezier(.2, .8, .3, 1)' });
    inner.animate([
      { transform: `rotateY(${end - 180}deg)` },
      { transform: `rotateY(${end + 12}deg)`, offset: 0.8, easing: 'ease-in-out' },
      { transform: `rotateY(${end}deg)` },
    ], { duration: 520, easing: 'cubic-bezier(.4, .1, .3, 1)' });
    bar.animate([{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }], { duration: 180, delay: 260, fill: 'backwards', easing: 'ease-out' });
  }

  function closeCard() {
    if (room) ctx.notebook.card(false);
    pending++;
    state.part = '';
    state.flipped = false;
    card = null;
    for (const f of Object.values(figures)) f.pick('');
    if (f3) { f3.select(''); if (!f3.settle()) f3.unfocus(); }
    dock.classList.remove('is-open');
    hint.hidden = state.list;
    for (const b of listEl.querySelectorAll('.map-part')) b.setAttribute('aria-pressed', 'false');
    lift = 0;
    place();
    stage.style.setProperty('--dock-h', '0px');
    save();
  }

  // ----- turning around -----
  function turn() {
    if (f3) { sound.play('flick'); f3.turnAround(); return; }
    if (!figures.front || !figures.back) return;
    const next = state.view === 'front' ? 'back' : 'front';
    sound.play('flick');
    const part = state.part && partById.get(state.part);
    const swap = () => {
      zoom.s = 1; zoom.x = 0; zoom.y = 0; lift = 0;
      place();
      showView(next);
      // A muscle on both sides stays picked; one that is not on this side is put away.
      if (part && shows(part, next)) openCard(part.id, { flipped: !!card && card.isFlipped(), quiet: true, now: true });
      else if (part) closeCard();
      save();
    };
    if (calm.matches) return swap();
    const half = { duration: 100, easing: 'ease-in', fill: 'forwards' };
    const away = turner.animate([{ transform: 'scaleX(1)' }, { transform: 'scaleX(0)' }], half);
    away.finished.then(() => {
      if (gone) return;
      swap();
      away.cancel();
      turner.animate([{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { ...half, easing: 'ease-out' });
    });
  }

  // ----- touch: tap, double-tap, pinch, drag, swipe -----
  const pointers = new Map();
  let gesture = null;   // what the fingers are doing now
  let moved = false;    // a drag, pinch or swipe happened, so this is not a tap
  let lastTap = null;   // for double-tap

  const at = e => {
    const r = stage.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  };

  fig.addEventListener('pointerdown', e => {
    pointers.set(e.pointerId, at(e));
    if (pointers.size === 1) {
      moved = false;
      gesture = { kind: 'one', start: at(e), zx: zoom.x, zy: zoom.y };
    } else if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      gesture = { kind: 'pinch', d: Math.hypot(a.x - b.x, a.y - b.y) || 1, mid: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }, s: zoom.s, zx: zoom.x, zy: zoom.y + lift };
      lift = 0;
      moved = true;
      stage.classList.add('is-gesturing');
    }
  });
  fig.addEventListener('pointermove', e => {
    if (!pointers.has(e.pointerId) || !gesture) return;
    pointers.set(e.pointerId, at(e));
    if (gesture.kind === 'pinch' && pointers.size >= 2) {
      const [a, b] = [...pointers.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
      const s = Math.min(Math.max(gesture.s * d / gesture.d, 1), MAX_ZOOM);
      zoom.x = mid.x - (gesture.mid.x - gesture.zx) * (s / gesture.s);
      zoom.y = mid.y - (gesture.mid.y - gesture.zy) * (s / gesture.s);
      zoom.s = s;
      clamp();
      place();
    } else if (gesture.kind === 'one' && zoom.s > 1.01) {
      const p = at(e);
      const dx = p.x - gesture.start.x, dy = p.y - gesture.start.y;
      if (!moved && Math.hypot(dx, dy) < 6) return;
      moved = true;
      stage.classList.add('is-gesturing');
      zoom.x = gesture.zx + dx;
      zoom.y = gesture.zy + dy;
      clamp();
      place();
    }
  });
  fig.addEventListener('pointerup', e => {
    if (!pointers.has(e.pointerId)) return;
    const p = at(e);
    pointers.delete(e.pointerId);
    if (pointers.size) return;
    stage.classList.remove('is-gesturing');
    const g = gesture;
    gesture = null;
    if (!g || g.kind !== 'one' || moved) { if (card) pan(); return; }
    const dx = p.x - g.start.x, dy = p.y - g.start.y;
    // A swipe sideways turns around (when not zoomed in).
    if (zoom.s <= 1.01 && Math.abs(dx) > 50 && Math.abs(dy) < 45) { moved = true; turn(); return; }
    if (Math.hypot(dx, dy) > 10) { moved = true; return; }
    // A second tap on the same spot zooms in there, or back out. The first
    // tap has already picked the muscle, so nothing waits on the double tap.
    const now = performance.now();
    if (lastTap && now - lastTap.t < 320 && Math.hypot(p.x - lastTap.x, p.y - lastTap.y) < 30) {
      lastTap = null;
      moved = true;
      if (zoom.s > 1.01) zoomTo(1);
      else zoomTo(2.6, p.x, p.y);
      return;
    }
    lastTap = { t: now, x: p.x, y: p.y };
  });
  // iPhone's own pinch would zoom the whole page; the map handles pinches itself.
  for (const name of ['gesturestart', 'gesturechange']) stage.addEventListener(name, e => e.preventDefault());
  fig.addEventListener('pointercancel', e => {
    pointers.delete(e.pointerId);
    if (!pointers.size) { gesture = null; stage.classList.remove('is-gesturing'); }
  });

  fig.addEventListener('click', e => {
    if (moved) { moved = false; return; }
    const shape = e.target.closest && e.target.closest('.mm-muscle');
    if (shape) {
      if (shape.dataset.part !== state.part) openCard(shape.dataset.part);
    } else if (state.part) {
      closeCard();
    }
  });

  // ----- the list -----
  // (on paper only: in the garage the List button brings the notebook up instead)
  if (!room) listEl.append(...muscleList(w, id => openCard(id)));

  function showList(on) {
    state.list = on;
    if (on) closePoses();
    // Back to the figure: turn to the side the picked muscle is on.
    const part = state.part && partById.get(state.part);
    if (!on && part && !shows(part, state.view)) showView(part.view);
    listEl.hidden = !on;
    stage.classList.toggle('is-list', on);
    fig.classList.toggle('is-away', on);
    hint.hidden = on || !!state.part;
    drawHeader();
    place();
    if (state.part) pan();
    save();
  }

  // ----- putting it together -----
  const head = h('div', { class: 'map-head' },
    h('p', { class: 'kicker map-kicker' }, w.kicker),
    heading,
    h('div', { class: 'map-buttons' }, moveButton, poseButton, turnButton, listButton),
    h('div', { class: 'map-modes-row' }, modes),
  );
  el.append(head, stage);
  drawHeader();
  if (state.list) showList(true);

  const resize = new ResizeObserver(() => { size(); clamp(); place(); if (f3) space3d(); if (card) pan(); });

  // ----- the poses (3D only): little pictures beside him, so you can see him while you pick -----
  // The pictures are one sheet, art/poses.webp, four across: standing easy first, then every
  // pose in the order of app/figure/poses.js (tools/art/clay/poses.py draws it).
  let strip = null;
  const poseName = h('p', { class: 'map-pose-name', 'aria-hidden': 'true' });
  function openPoses() {
    const again = strip && !strip.matches('.map-moves');
    closePoses();
    if (again) return;
    if (state.part) closeCard();
    const mark = id => {
      for (const b of strip.children) b.setAttribute('aria-pressed', String(b.dataset.pose === id));
      poseName.textContent = strip.querySelector('[aria-pressed="true"]')?.textContent || w.poseTitle;
    };
    const picture = (id, name, i) => h('button', {
      class: 'map-pose', type: 'button', 'data-pose': id, 'aria-pressed': 'false', 'data-sound': 'none',
      onClick() {
        sound.play('flick');
        if (id) f3.pose(id); else f3.relax();
        mark(id);
      },
    }, h('span', { class: 'map-pose-pic', style: `--col: ${i % 4}; --row: ${Math.floor(i / 4)}`, 'aria-hidden': 'true' }), h('span', { class: 'sr-only' }, name));
    // the lifts, once the real gym is in: he goes to the rack, the bench or the platform and does it
    const lift = id => h('button', { class: 'map-pose map-lift', type: 'button', 'data-pose': `lift:${id}`, 'aria-pressed': 'false', 'data-sound': 'none', onClick() {
      sound.play('flick');
      if (f3.lift(id)) mark(`lift:${id}`);
    } }, w.lifts[id]);
    strip = h('div', { class: 'map-poses', role: 'group', 'aria-label': w.poseTitle },
      picture('', w.relax, 0), three.POSES.map((p, i) => picture(p.id, w.poses[p.id] || p.name, i + 1)),
      f3.canLift() ? [h('p', { class: 'map-move-head map-lift-head' }, w.liftsTitle), ...['squat', 'bench', 'deadlift'].map(lift)] : []);
    strip.style.top = `${space.top()}px`;
    stage.append(strip, poseName);
    stage.classList.add('is-posing');
    poseButton.setAttribute('aria-expanded', 'true');
    poseButton.textContent = w.poseDone;
    mark(f3.current() || '');
    strip.querySelector('[aria-pressed="true"]')?.scrollIntoView({ block: 'nearest' });
    space3d(true);
  }
  // ----- the places in the gym, and the walls for each: the same strip beside him -----
  function openMoves() {
    const again = strip?.matches('.map-moves');
    closePoses();
    if (again) return;
    if (state.part) closeCard();
    const mark = () => {
      const spot = spotOf(store.get()), wall = wallOf(store.get(), spot);
      for (const b of strip.querySelectorAll('.map-pose')) b.setAttribute('aria-pressed', String(b.dataset.spot === spot.id || b.dataset.wall === wall));
      poseName.textContent = `${w.spots[spot.id]} · ${w.walls[wall]}`;
      markPlan(plan, spot.id);
    };
    const walkTo = id => { sound.play('flick'); putTagAway(); changeRoom(() => { store.update(d => { d.gym ||= {}; d.gym.spot = id; }); mark(); }); };
    const plan = planDrawing(id => { if (id !== spotOf(store.get()).id) walkTo(id); });
    const tile = (kind, id, name, change) => h('button', { class: 'map-pose', type: 'button', [`data-${kind}`]: id, 'aria-pressed': 'false', 'data-sound': 'none', onClick() {
      sound.play('flick');
      putTagAway();
      changeRoom(() => { store.update(d => { d.gym ||= {}; change(d.gym); }); mark(); });
    } }, h('span', { class: 'map-move-pic' }, roomPicture(kind, id)), h('span', { class: 'sr-only' }, name));
    strip = h('div', { class: 'map-poses map-moves', role: 'group', 'aria-label': w.moveTitle },
      h('div', { class: 'map-plan' }, plan),
      h('p', { class: 'map-move-head' }, w.moveSpots), h('p', { class: 'map-move-head' }, w.moveWalls),
      SPOTS.flatMap((s, i) => [tile('spot', s.id, w.spots[s.id], g => { g.spot = s.id; }),
        tile('wall', WALLS[i], w.walls[WALLS[i]], g => { g.walls = { ...g.walls, [spotOf(store.get()).id]: WALLS[i] }; })]));
    strip.style.top = `${space.top()}px`;
    stage.append(strip, poseName);
    stage.classList.add('is-posing');
    moveButton.setAttribute('aria-expanded', 'true');
    moveButton.textContent = w.poseDone;
    mark();
    space3d(true);
  }
  function closePoses() {
    if (!strip) return;
    strip.remove();
    poseName.remove();
    strip = null;
    stage.classList.remove('is-posing');
    for (const [b, text] of [[poseButton, w.pose], [moveButton, w.move]]) { b.setAttribute('aria-expanded', 'false'); b.textContent = text; }
    space3d(true);
  }

  // ----- things in the garage: tap one and a brass tag says what it is -----
  let tag = null, tagTimer = 0;
  function putTagAway() { clearTimeout(tagTimer); tag?.remove(); tag = null; }
  function readTag(thing) {
    if (!thing) return;
    const { id, box } = thing, own = words.gym.things[id], unit = unitOf(store.get()), piece = GYM.find(t => t.id === id);
    const { have, on, next, away } = standing(store.get(), piece), say = n => (piece.weight ? `${show(n, unit)} ${unit}` : `${Math.floor(n).toLocaleString('en-US')} ${own.what}`);
    tag = h('p', { class: 'room-tag', role: 'status' }, h('b', null, on && !away ? own.steps[on.look] : own.name),
      h('span', null, own.counts), h('span', null, next ? `${say(have)} · ${own.steps[next.look]} ${words.gym.at} ${say(next.need)}` : `${say(have)} · ${words.gym.top}`));
    document.querySelector('.garage-view').append(tag);
    const { width } = tag.getBoundingClientRect();
    tag.style.left = `${Math.max(10, Math.min(innerWidth - width - 10, box.left + box.width / 2 - width / 2))}px`;
    tag.style.top = `${box.bottom + 8}px`;      // under it, clear of his body
    tagTimer = setTimeout(putTagAway, 4000);
  }

  // ----- the 3D figure -----
  // He is fetched while the app opens, behind the cover screen. If that takes too long, a still
  // picture of him stands there until he comes, once nobody has touched anything for a moment or
  // as soon as the notebook has landed.
  let isOpen = false, drawn = false, asked = false;
  async function start3d() {
    if (!room || !drawn || asked) return;
    asked = true;
    if (!state.part) hint.textContent = w.loading3d;
    const mod = await import('../figure/map3d.js');
    const c = gone ? null : await mod.attach(document.querySelector('.garage-view'), {
      tap(partId, at) {
        putTagAway();
        if (partId) { if (partId !== state.part) openCard(partId, { tapped: true }); }
        else if (state.part) closeCard();
        else if (at) readTag(thingAt(at.x, at.y));
      },
      spun(side) { if (side !== state.view) { state.view = side; drawHeader(); save(); } },
      turned(side) { state.view = side; drawHeader(); save(); if (card) pan(); },
      zoomed(on) { zoomOut.hidden = !on; },
      lifted() { showWeek(state.week); },     // a lift lit its own muscles: put the shading back
    });
    if (gone) return;
    if (!c) { ctx.toPaper(); return; }
    f3 = c;
    three = mod;
    stage.classList.add('is-3d');
    zoom.s = 1; zoom.x = 0; zoom.y = 0; lift = 0;
    hint.textContent = w.hint3d;
    space3d();
    f3.showSide(state.view);
    f3.select(state.part);
    showWeek(state.week);
    drawHeader();
    place();
    f3.here();
    if (state.part && card) { dealCard(partById.get(state.part), card.isFlipped()); }
  }


  const flat = Promise.all([loadFigure('front'), loadFigure('back')]).then(([front, back]) => {
    if (gone) return;
    figures.front = front;
    figures.back = back;
    turner.append(front.el, back.el);
    size();
    showView(state.view);
    if (state.part) openCard(state.part, { flipped: state.flipped, quiet: true, now: true });
    else for (const f of [front, back]) f.pick('');
    showWeek(state.week);
    stage.classList.add('is-ready');
    // Deal one card out of sight once, so the first real tap is quick too.
    if (!state.part) setTimeout(() => {
      if (gone || card) return;
      const warm = muscleCard({ ctx, partId: 'chest-middle', info, onLift() {}, onClose() {} });
      const spare = h('div', { class: 'map-dock map-warm', 'aria-hidden': 'true' }, warm.el);
      stage.append(spare);
      warm.layout();
      spare.remove();
    }, 250);
    resize.observe(stage);
    drawn = true;
    if (isOpen) onceDown(); else inAMoment();
  }).catch(() => {
    if (!gone) hint.textContent = w.loadFailed;
  });

  let waiting = 0, lastTouch = performance.now();
  const touched = () => { lastTouch = performance.now(); };
  if (room) addEventListener('pointerdown', touched, { passive: true, capture: true });
  function inAMoment() {
    if (!room || asked || gone) return;
    const left = 1800 - (performance.now() - lastTouch);
    clearTimeout(waiting);
    waiting = setTimeout(() => (left > 0 ? inAMoment() : start3d()), Math.max(50, left));
  }
  // The Map was opened before he was here. Fetching him is heavy work, so the notebook
  // gets to land first.
  function onceDown() {
    if (!room || asked || gone) return;
    clearTimeout(waiting);
    waiting = setTimeout(start3d, 750);
  }

  return {
    onShow() {
      isOpen = true;
      fillRoom();
      onceDown();
      showHint();
      // a muscle tapped in the list
      const pick = ctx.state.pick;
      ctx.state.pick = '';
      if (pick) openCard(pick, { flipped: state.part === pick && state.flipped });
    },
    onHide() { isOpen = false; closePoses(); putTagAway(); if (f3) f3.stop(); },
    cleanUp() {
      gone = true;
      putTagAway();
      clearTimeout(waiting);
      clearTimeout(hintTimer);
      offTaken();
      removeEventListener('pointerdown', touched, { capture: true });
      resize.disconnect();
      if (f3) f3.stop();
    },
    // he is stood in the garage before the notebook opens (app/opening.js)
    prepare: () => flat.then(start3d),
    onAttached() { drawHeader(); size(); if (f3) space3d(); if (card) requestAnimationFrame(() => { card.layout(); pan(); }); },
  };
}
