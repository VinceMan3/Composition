// The gym from above, small, at the top of the Move strip: its walls, the garage door, and a dot for
// each area with a short line toward the wall it faces. He is the bigger dot. Tapping an area walks
// there, the same as its picture below. The numbers come from PLAN in app/gym.js.
//
// Later (roadmap phase 5) this grows into the full floor plan, where things can be moved anywhere.

import { PLAN, OUTLINE, DOOR } from './gym.js';

const NS = 'http://www.w3.org/2000/svg';
const el = (name, attrs) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; };
const pt = ([x, y]) => `${x},${-y}`;      // north is up on the page

export function planDrawing(pick) {
  const svg = el('svg', { viewBox: '-8.8 -4.1 14.2 10.6', class: 'plan', 'aria-hidden': 'true' });
  svg.append(el('polygon', { class: 'plan-floor', points: OUTLINE.map(pt).join(' ') }));
  svg.append(el('line', { class: 'plan-door', x1: DOOR[0][0], y1: -DOOR[0][1], x2: DOOR[1][0], y2: -DOOR[1][1] }));
  for (const [id, { at, faces }] of Object.entries(PLAN)) {
    const r = faces * Math.PI / 180, ahead = [at[0] - Math.sin(r) * 1.7, at[1] + Math.cos(r) * 1.7];
    const g = el('g', { class: 'plan-spot', 'data-area': id });
    g.append(el('circle', { class: 'plan-hit', cx: at[0], cy: -at[1], r: 1.6 }), el('line', { x1: at[0], y1: -at[1], x2: ahead[0], y2: -ahead[1] }), el('circle', { class: 'plan-dot', cx: at[0], cy: -at[1], r: 0.55 }));
    svg.append(g);
  }
  svg.addEventListener('click', e => { const id = e.target.closest?.('[data-area]')?.dataset.area; if (id) pick(id); });
  return svg;
}
// Which area he is in: its dot is his.
export function markPlan(svg, here) {
  for (const g of svg.querySelectorAll('.plan-spot')) g.classList.toggle('is-here', g.dataset.area === here);
}
