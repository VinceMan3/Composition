// The gym you build by training. Every thing in it stands for one kind of work, and
// the metal tells how far you are: plain iron to start, then chrome, then gold. So a
// friend who sees gold plates on your bar knows what you total.
//
// To change how hard something is, change its `need`. The words are in
// content/wording.js under `gym`, the pictures are made by tools/art/clay/layers.py,
// and where each one stands is in app/gymplaces.js.
//
//   spot   the place it stands in (SPOTS, below)
//   goes   what it counts: a list of [day, number] that only ever goes up
//   steps  what it takes, lowest first: which picture it becomes (gym-<look>.webp)

import { doneSets, doneCardio, findCardio, num } from './log.js';
import { level } from './strength.js';
import { LIFTS } from '../content/lifts.js';

const IN_POUNDS = { lb: 1, kg: 2.20462 };
const inOrder = list => [...list].sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));

// Each day a lift went up, and to what, in pounds. Only weights really lifted count,
// checked off on a filed page or logged as a one-rep max, never estimates.
function climbs(data, liftId) {
  const days = data.pages.flatMap(page => page.lifts.filter(e => e.liftId === liftId)
    .flatMap(e => doneSets(e).filter(s => num(s.r) >= 1).map(s => ({ date: page.date, n: num(s.w) * IN_POUNDS[page.unit || 'lb'] }))));
  for (const m of data.maxes || []) if (m.liftId === liftId) days.push({ date: m.date, n: num(m.w) * IN_POUNDS[m.unit || 'lb'] });
  let best = 0;
  return inOrder(days).filter(d => d.n > best && (best = d.n)).map(d => [d.date, d.n]);
}
// Several climbs side by side: what they add up to, day by day.
function together(...all) {
  const now = all.map(() => 0);
  return inOrder(all.flatMap((list, i) => list.map(([date, n]) => ({ date, n, i }))))
    .map(({ date, n, i }) => { now[i] = n; return [date, now.reduce((a, b) => a + b, 0)]; });
}
// Adding up something from every page.
function adding(data, count) {
  let sum = 0;
  return inOrder(data.pages).map(page => [page.date, sum += count(page)]);
}
// How many of the three are Elite for your bodyweight, by the standards picked in Stats.
function elites(data) {
  const list = inOrder(data.weighins || []), lb = list.length ? num(list[list.length - 1].w) : 0, sex = data.settings?.sex;
  if (!lb || !sex) return [];
  const days = ['squat', 'bench-press', 'deadlift'].map(id => climbs(data, id).find(([, n]) => (level(id, n, lb, sex)?.index ?? 0) >= 4)?.[0]).filter(Boolean).sort();
  return days.map((day, i) => [day, i + 1]);
}
// The longest run of weeks, Monday to Sunday, with three or more training days.
function weeksInARow(data) {
  const weeks = new Map();
  for (const day of new Set(data.pages.map(p => p.date))) {
    const at = Math.floor((Date.parse(day) / 864e5 + 3) / 7);
    weeks.set(at, [...(weeks.get(at) || []), day]);
  }
  let run = 0, best = 0, last = NaN; const out = [];
  for (const [at, days] of [...weeks].sort((a, b) => a[0] - b[0])) {
    if (days.length < 3) { run = 0; continue; }
    run = at === last + 1 ? run + 1 : 1; last = at;
    if (run > best) out.push([days.sort()[2], best = run]);
  }
  return out;
}
// The better of two lifts that do the same job, day by day.
function either(a, b) {
  let best = 0;
  return inOrder([...a, ...b].map(([date, n]) => ({ date, n }))).filter(d => d.n > best && (best = d.n)).map(d => [d.date, d.n]);
}
// A lift, as so many times your bodyweight at the last weigh-in.
function timesYou(data, id) {
  const list = inOrder(data.weighins || []), lb = list.length ? num(list[list.length - 1].w) : 0;
  return lb ? climbs(data, id).map(([day, n]) => [day, n / lb]) : [];
}
const CABLE = new Set(LIFTS.filter(l => l.gear === 'Cable').map(l => l.id));
const cableSets = page => page.lifts.filter(e => CABLE.has(e.liftId)).reduce((sum, e) => sum + doneSets(e).length, 0);
function cableKinds(data) {
  const seen = new Set();
  return inOrder(data.pages).map(page => { for (const e of page.lifts) if (CABLE.has(e.liftId) && doneSets(e).length) seen.add(e.liftId); return [page.date, seen.size]; });
}
const boxing = page => +doneCardio(page).some(c => findCardio(c.kindId)?.boxing);
const miles = page => doneCardio(page).filter(c => c.kindId === 'running').reduce((sum, c) => sum + num(c.values.miles), 0);
const moved = page => page.lifts.reduce((sum, e) => sum + doneSets(e).reduce((a, s) => a + num(s.w) * num(s.r) * IN_POUNDS[page.unit || 'lb'], 0), 0);

export const GYM = [
  { id: 'bar', weight: true, goes: d => together(climbs(d, 'squat'), climbs(d, 'bench-press'), climbs(d, 'deadlift')),
    steps: [{ need: 1000, look: 'bar-chrome' }, { need: 1250, look: 'bar-black' }, { need: 1500, look: 'bar-gold' }] },
  { id: 'rack', weight: true, goes: d => climbs(d, 'squat'),
    steps: [{ need: 315, look: 'rack-chrome' }, { need: 495, look: 'rack-gold' }] },
  { id: 'bench', weight: true, goes: d => climbs(d, 'bench-press'),
    steps: [{ need: 225, look: 'bench-chrome' }, { need: 315, look: 'bench-gold' }] },
  { id: 'plates', weight: true, goes: d => climbs(d, 'deadlift'),
    steps: [{ need: 405, look: 'plates-chrome' }, { need: 585, look: 'plates-gold' }] },
  { id: 'cup', goes: elites,
    steps: [{ need: 1, look: 'cup-chrome' }, { need: 3, look: 'cup-gold' }] },
  { id: 'kettle', goes: weeksInARow,
    steps: [{ need: 12, look: 'kettle-chrome' }, { need: 52, look: 'kettle-gold' }] },
  { id: 'photo', goes: d => adding(d, () => 1),
    steps: [{ need: 50, look: 'photo-hung' }, { need: 200, look: 'photo-gold' }] },
  { id: 'bells', weight: true, goes: d => adding(d, moved),
    steps: [{ need: 1000000, look: 'bells-gold' }] },
  { id: 'gloves', goes: d => adding(d, boxing),
    steps: [{ need: 25, look: 'gloves-red' }, { need: 100, look: 'gloves-gold' }] },
  { id: 'rope', goes: d => adding(d, miles),
    steps: [{ need: 250, look: 'rope-gold' }] },
  { id: 'floorbar', spot: 'platform', goes: d => timesYou(d, 'deadlift'),
    steps: [{ need: 2, look: 'floorbar-chrome' }, { need: 3, look: 'floorbar-gold' }] },
  { id: 'stands', spot: 'platform', weight: true, goes: d => climbs(d, 'overhead-press'),
    steps: [{ need: 135, look: 'stands-chrome' }, { need: 225, look: 'stands-gold' }] },
  { id: 'crossover', spot: 'cables', goes: d => adding(d, cableSets),
    steps: [{ need: 500, look: 'crossover-chrome' }, { need: 2500, look: 'crossover-gold' }] },
  { id: 'pulldown', spot: 'cables', weight: true, goes: d => climbs(d, 'lat-pulldown'),
    steps: [{ need: 180, look: 'pulldown-chrome' }, { need: 250, look: 'pulldown-gold' }] },
  { id: 'row', spot: 'cables', weight: true, goes: d => climbs(d, 'seated-cable-row'),
    steps: [{ need: 200, look: 'row-chrome' }, { need: 280, look: 'row-gold' }] },
  { id: 'handles', spot: 'cables', goes: cableKinds,
    steps: [{ need: 8, look: 'handles-gold' }] },
  { id: 'legext', spot: 'legs', weight: true, goes: d => climbs(d, 'leg-extension'),
    steps: [{ need: 200, look: 'legext-chrome' }, { need: 300, look: 'legext-gold' }] },
  { id: 'legcurl', spot: 'legs', weight: true, goes: d => either(climbs(d, 'lying-leg-curl'), climbs(d, 'seated-leg-curl')),
    steps: [{ need: 140, look: 'legcurl-chrome' }, { need: 220, look: 'legcurl-gold' }] },
  { id: 'sled', spot: 'legs', weight: true, goes: d => climbs(d, 'leg-press'),
    steps: [{ need: 600, look: 'sled-chrome' }, { need: 1000, look: 'sled-gold' }] },
  { id: 'calves', spot: 'legs', weight: true, goes: d => climbs(d, 'standing-calf-raise'),
    steps: [{ need: 300, look: 'calves-chrome' }, { need: 500, look: 'calves-gold' }] },
  { id: 'pecdec', spot: 'iron', weight: true, goes: d => climbs(d, 'pec-deck'),
    steps: [{ need: 200, look: 'pecdec-chrome' }, { need: 300, look: 'pecdec-gold' }] },
  { id: 'tbar', spot: 'iron', weight: true, goes: d => climbs(d, 't-bar-row'),
    steps: [{ need: 180, look: 'tbar-chrome' }, { need: 315, look: 'tbar-gold' }] },
  { id: 'dips', spot: 'iron', weight: true, goes: d => climbs(d, 'chest-dip'),
    steps: [{ need: 90, look: 'dips-chrome' }, { need: 180, look: 'dips-gold' }] },
];
for (const thing of GYM) thing.spot ||= 'rack';

// The places in the gym he can stand, and the walls each one comes with. Any wall goes
// with any place. always is what stands there from the start, and wide is what only a
// wide screen has room for.
export const SPOTS = [
  { id: 'rack', wall: 'planks', always: ['dumbbell', 'rack-wall'], wide: ['tree', 'press', 'bag', 'preacher', 'kettle2', 'dumbbell2', 'cable'] },
  { id: 'platform', wall: 'hall', always: ['chalk', 'tree2', 'platform-wall'], wide: ['platform-left'] },
  { id: 'cables', wall: 'brick', always: ['cables-wall'], wide: ['cables-left', 'cables-right'] },
  { id: 'legs', wall: 'tin', always: ['legs-wall'], wide: ['legs-left', 'legs-right'] },
  { id: 'iron', wall: 'concrete', always: ['iron-wall'], wide: ['iron-left'] },
];
export const WALLS = ['planks', 'brick', 'hall', 'concrete', 'tin'];
// It is one gym, and these are where its areas are in it (notes/connected-gym.md): meters seen from above,
// x to the east and y to the north, the spot he stands on and which way he faces, in degrees turning left
// from north. tools/art/clay/gym.py draws the gym from the same numbers, and OUTLINE is its outside walls.
export const PLAN = {
  rack: { at: [0, 0], faces: 0 }, platform: { at: [-4.65, 0.55], faces: 0 }, cables: { at: [1.84, -3.0], faces: -90 },
  iron: { at: [-1.4, -3.04], faces: 180 }, legs: { at: [-5.24, -3.3], faces: 90 },
};
export const OUTLINE = [[-7, 3.71], [-2.3, 3.71], [-2.3, 3.16], [3.4, 3.16], [3.4, -0.1], [5, -0.1], [5, -6.2], [-7, -6.2], [-7, -5.4], [-8.4, -5.4], [-8.4, -1.2], [-7, -1.2]];
export const DOOR = [[4.6, -6.2], [1.6, -6.2]];
// Walking from one area to another: which way the room goes past you. 1 is to the right (you turn or step
// to your left), -1 to the left.
export function sideOf(from, to) {
  const a = PLAN[from], b = PLAN[to]; if (!a || !b || from === to) return 0;
  const turn = ((b.faces - a.faces + 540) % 360) - 180;
  if (Math.abs(turn) > 1 && Math.abs(turn) < 179) return turn > 0 ? 1 : -1;
  const r = a.faces * Math.PI / 180, across = (b.at[0] - a.at[0]) * Math.cos(r) + (b.at[1] - a.at[1]) * Math.sin(r);
  return across < 0 ? 1 : -1;
}
export const spotOf = data => SPOTS.find(s => s.id === data.gym?.spot) || SPOTS[0];
export const wallOf = (data, spot) => (WALLS.includes(data.gym?.walls?.[spot.id]) ? data.gym.walls[spot.id] : spot.wall);
export const STEPS = GYM.reduce((sum, t) => sum + t.steps.length, 0);
export const findStep = look => { const thing = GYM.find(t => t.steps.some(s => s.look === look)); return thing && { thing, step: thing.steps.find(s => s.look === look) }; };

// Where you are with one thing: the number so far, the step you are on, and the next one.
export function standing(data, thing) {
  const goes = thing.goes(data), have = goes.length ? goes[goes.length - 1][1] : 0, got = data.gym?.earned || {};
  const on = thing.steps.filter(s => got[s.look]).pop(), next = thing.steps.find(s => !got[s.look]);
  return { have, on, day: on ? got[on.look] : '', next, away: !!data.gym?.away?.[thing.id] };
}
// Which picture is out: the best one earned, or the plain one it started as.
export const lookOf = (data, thing) => { const { on, away } = standing(data, thing); return on && !away ? on.look : thing.id; };

// Hand out anything newly earned. Once earned it stays. Returns the new ones, by picture.
export function collect(data) {
  data.gym ||= {}; data.gym.earned ||= {};
  const fresh = [];
  for (const thing of GYM) {
    let goes = [];
    try { goes = thing.goes(data); } catch { /* a page it can't read counts for nothing */ }
    for (const { need, look } of thing.steps) {
      const day = !data.gym.earned[look] && goes.find(([, n]) => n >= need - Math.min(0.01, need * 1e-4))?.[0];
      if (day) { data.gym.earned[look] = day; fresh.push(look); }
    }
  }
  return fresh;
}
