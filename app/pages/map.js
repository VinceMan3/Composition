// The muscle map: the clay figure, standing in Papa's garage. The page gives
// way to a window into the room. Tap a muscle and it turns red, the view moves
// in close, and its trading card slides up from the bottom.
// Pinch or double-tap to zoom in on small muscles, drag to look around.
// "Turn around" (or a swipe sideways) shows the other side; "List" shows
// every muscle as a list instead. "This week" shades each muscle by how many
// sets it got this week, in four steps, with a legend.
//
// The figure is live 3D (app/figure/map3d.js): spin him, tap a muscle from any
// angle, pick a pose, and Flex it from a muscle's card. A phone that can't draw
// him gets the flat drawing on paper instead, front or back, and everything
// else works the same.

import { h, count } from '../ui.js';
import { GROUPS, PARTS, partById, groupById, partsFor, training, heatStep } from '../muscles.js';
import { allLifts, lastTime } from '../log.js';
import { loadFigure, W, H } from '../mapart.js';
import { muscleCard } from '../musclecard.js';
import { canDraw } from '../figure/can.js';

const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
const shows = (part, view) => part.view === 'both' || part.view === view;
const MAX_ZOOM = 4;

export function render(el, ctx) {
  const { words, sound, store } = ctx;
  const w = words.map;
  // Where things were left, so coming back from a lift page finds the same card.
  const kept = ctx.state.map || {};
  const state = { view: kept.view === 'back' ? 'back' : 'front', part: kept.part || '', flipped: !!kept.flipped, list: !!kept.list, week: !!kept.week };
  const save = () => { ctx.state.map = { ...state }; };
  const figures = {};
  let card = null;
  let gone = false;
  let f3 = null;      // the 3D figure's controls, once it is here
  let three = null;   // and its module (poses, flex moves)
  let live = canDraw(); // can this phone draw him? If so the page is a window into the garage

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
  const listButton = h('button', { class: 'btn btn-line btn-small map-list-btn', type: 'button', 'aria-pressed': 'false', onClick: () => showList(!state.list) });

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
  const room = h('div', { class: 'map-room', 'aria-hidden': 'true' }, h('div', { class: 'map-room-soft' }));
  const stage = h('div', { class: 'map-stage' }, fig, legend, hint, zoomOut, listEl, dock);
  if (live) stage.prepend(h('div', { class: 'map-view' }, room));   // cut to the pad's shape; the card is not

  function showWeek(on) {
    state.week = on;
    for (const b of modes.children) b.setAttribute('aria-pressed', String((b === modes.children[1]) === on));
    for (const f of Object.values(figures)) f.heat(on ? steps : null);
    if (f3) f3.heat(on ? heatColors() : null);
    stage.classList.toggle('is-week', on);
    // the legend stands in for the hint; with nothing logged, the hint says so
    stage.classList.toggle('has-legend', on && trainedAny);
    hint.textContent = on && !trainedAny ? w.weekEmpty : f3 ? w.hint3d : w.hint;
    // in the list, each muscle shows its sets and its shade
    for (const b of listEl.querySelectorAll('.map-part')) {
      const step = on ? steps.get(b.dataset.part) : 0;
      if (step) b.dataset.heat = String(step); else delete b.dataset.heat;
      b.querySelector('.map-part-sets')?.remove();
      if (on) b.append(h('span', { class: 'map-part-sets' }, ` · ${count(Math.round(info.train.get(b.dataset.part).week * 10) / 10, w.sets)}`));
    }
    save();
  }

  function drawHeader() {
    el.closest('.page')?.classList.toggle('is-room', live && !state.list);   // the list is written on paper
    heading.textContent = state.list ? w.listTitle : state.view === 'front' ? w.front : w.back;
    turnButton.hidden = state.list;
    poseButton.hidden = state.list || !f3;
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
    if (!state.part || !card || state.list) { f3.unfocus(); return; }
    f3.focus(state.part, stage.clientHeight - dock.offsetHeight, head.offsetTop + head.offsetHeight + 4);
  }

  // He stands between the words at the top and the line at the bottom, and beside the
  // pictures of the poses while they are out.
  function space3d(ease = false) {
    if (f3 && !state.list) f3.space(head.offsetTop + head.offsetHeight + 6, 46, strip ? strip.offsetWidth + 10 : 0, ease);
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
    if (wasOpen && !calm.matches) card.el.animate([{ transform: 'translateY(10px) rotate(-1.2deg)', opacity: 0.5 }, { transform: 'none', opacity: 1 }], { duration: 150, easing: 'ease-out' });
    pan();
    save();
  }

  function closeCard() {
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
  listEl.append(h('p', { class: 'map-list-hint' }, w.listHint), ...GROUPS.map(g => {
    const parts = PARTS.filter(p => p.group === g.id);
    return h('section', { class: 'map-group' },
      h('h2', { class: 'label map-group-name' }, g.name, parts.length > 1 && h('span', { class: 'map-group-count' }, ` · ${count(parts.length, w.parts)}`)),
      h('div', { class: 'map-parts' }, parts.map(p => h('button', {
        class: 'chip map-part',
        type: 'button',
        'data-sound': 'none',
        'data-part': p.id,
        'aria-pressed': 'false',
        onClick() { openCard(p.id); },
      }, p.name))),
    );
  }));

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
    h('div', { class: 'map-buttons' }, poseButton, turnButton, listButton),
    h('div', { class: 'map-modes-row' }, modes),
  );
  el.append(head, stage);
  drawHeader();
  if (state.list) showList(true);

  const resize = new ResizeObserver(() => { size(); clamp(); place(); if (f3) { f3.resize(); space3d(); } if (card) pan(); });

  // ----- the poses (3D only): little pictures beside him, so you can see him while you pick -----
  // The pictures are one sheet, art/poses.webp, four across: standing easy first, then every
  // pose in the order of app/figure/poses.js (tools/art/clay/poses.py draws it).
  let strip = null;
  const poseName = h('p', { class: 'map-pose-name', 'aria-hidden': 'true' });
  function openPoses() {
    if (strip) { closePoses(); return; }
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
    strip = h('div', { class: 'map-poses', role: 'group', 'aria-label': w.poseTitle },
      picture('', w.relax, 0), three.POSES.map((p, i) => picture(p.id, w.poses[p.id] || p.name, i + 1)));
    strip.style.top = `${head.offsetTop + head.offsetHeight + 6}px`;
    stage.append(strip, poseName);
    stage.classList.add('is-posing');
    poseButton.setAttribute('aria-expanded', 'true');
    poseButton.textContent = w.poseDone;
    mark(f3.current() || '');
    strip.querySelector('[aria-pressed="true"]')?.scrollIntoView({ block: 'nearest' });
    space3d(true);
  }
  function closePoses() {
    if (!strip) return;
    strip.remove();
    poseName.remove();
    strip = null;
    stage.classList.remove('is-posing');
    poseButton.setAttribute('aria-expanded', 'false');
    poseButton.textContent = w.pose;
    space3d(true);
  }

  // ----- the 3D figure: loaded after the flat drawing, which stands in until then -----
  // It is big, so it waits until the Map is opened for the first time.
  let opened = false, drawn = false, asked = false;
  async function start3d() {
    if (!live || !opened || !drawn || asked) return;
    asked = true;
    if (!state.part) hint.textContent = w.loading3d;
    const mod = await import('../figure/map3d.js');
    const c = gone ? null : await mod.attach(stage, {
      tap(partId) {
        if (partId) { if (partId !== state.part) openCard(partId, { tapped: true }); }
        else if (state.part) closeCard();
      },
      spun(side) { if (side !== state.view) { state.view = side; drawHeader(); save(); } },
      turned(side) { state.view = side; drawHeader(); save(); if (card) pan(); },
      zoomed(on) { zoomOut.hidden = !on; },
    }, room);
    if (gone) return;
    if (!c) { live = false; room.remove(); drawHeader(); hint.textContent = w.hint; return; }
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
    if (state.part && card) { dealCard(partById.get(state.part), card.isFlipped()); }
  }


  Promise.all([loadFigure('front'), loadFigure('back')]).then(([front, back]) => {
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
    start3d();
  }).catch(() => {
    if (!gone) hint.textContent = w.loadFailed;
  });

  return {
    onShow() { opened = true; start3d(); },
    onHide() { if (f3) f3.stop(); },
    cleanUp() { gone = true; resize.disconnect(); if (f3) f3.stop(); },
    onAttached() { drawHeader(); size(); if (f3) { f3.resize(); space3d(); } if (card) requestAnimationFrame(() => { card.layout(); pan(); }); },
  };
}
