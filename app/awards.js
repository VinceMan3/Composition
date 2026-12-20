// Stickers: the four that come with the notebook, and the ones you earn by
// training. To add one: draw the art, put it in art/, add a line to STICKERS
// with an `earned` test, and it shows up in the sticker book by itself.
//
//   size  how wide it is on the cover, as a share of the cover's width
//   turn  how many degrees it is tilted
//   how   what the sticker book says before you have it

import { doneSets, doneCardio, findCardio, num, dateKey } from './log.js';
import { level } from './strength.js';

const IN_POUNDS = { lb: 1, kg: 2.20462 };

// The heaviest weight (in pounds) checked off for a lift. After a fresh start
// (see app/store.js) only lifts since that day count, so the lifting stickers
// have to be lifted for again. Pages, miles, rounds and the million pounds keep
// counting everything in the notebook.
function heaviest(data, liftId) {
  const since = data.stickersSince || '';
  let best = 0;
  for (const page of data.pages) {
    if (page.date < since) continue;
    for (const entry of page.lifts) {
      if (entry.liftId !== liftId) continue;
      for (const s of doneSets(entry)) if (num(s.r) >= 1) best = Math.max(best, num(s.w) * IN_POUNDS[page.unit || 'lb']);
    }
  }
  // A one-rep max logged straight in counts as a real lift.
  for (const m of data.maxes || []) {
    if (m.liftId === liftId && m.date >= since) best = Math.max(best, num(m.w) * IN_POUNDS[m.unit || 'lb']);
  }
  return best;
}

// The pound clubs count the heaviest weight actually lifted for each of the
// three, the way a meet total does, not estimated maxes.
function bigThree(data) {
  return heaviest(data, 'squat') + heaviest(data, 'bench-press') + heaviest(data, 'deadlift');
}

// Every pound ever moved: weight times reps, across every filed page.
function totalMoved(data) {
  let sum = 0;
  for (const page of data.pages) {
    for (const entry of page.lifts) {
      for (const s of doneSets(entry)) sum += num(s.w) * num(s.r) * IN_POUNDS[page.unit || 'lb'];
    }
  }
  return sum;
}

// Bodyweight in pounds, from the latest weigh-in. Zero until there is one.
function bodyweight(data) {
  const list = data.weighins || [];
  return list.length ? num([...list].sort((a, b) => (a.date < b.date ? -1 : 1))[list.length - 1].w) : 0;
}

// The Elite strength class for a lift, from the heaviest weight actually
// lifted, the latest weigh-in and the standards picked on the Stats page.
function elite(data, liftId) {
  const lv = level(liftId, heaviest(data, liftId), bodyweight(data), data.settings && data.settings.sex);
  return !!lv && lv.index >= 4;
}

function cardioEntries(data) {
  return data.pages.flatMap(page => doneCardio(page));
}

export const STICKERS = [
  { id: 'gloves', name: 'Hanging Gloves', art: 'sticker-gloves.webp', size: 0.31, turn: -8 },
  { id: 'pose', name: 'Front Double Biceps', art: 'sticker-pose.webp', size: 0.36, turn: 5 },
  { id: 'barbell', name: 'Loaded Barbell', art: 'sticker-barbell.webp', size: 0.4, turn: -5 },
  { id: 'ribbons', name: 'Contest Ribbons', art: 'sticker-ribbons.webp', size: 0.28, turn: 9 },

  { id: 'bench-225', name: 'Two Plate Bench', art: 'badge-bench-225.webp', size: 0.28, turn: -6,
    how: 'Bench press 225 lb.',
    earned: data => heaviest(data, 'bench-press') >= 225 },
  { id: 'squat-315', name: 'Three Plate Squat', art: 'badge-squat-315.webp', size: 0.28, turn: 4,
    how: 'Squat 315 lb.',
    earned: data => heaviest(data, 'squat') >= 315 },
  { id: 'dead-405', name: 'Four Plate Deadlift', art: 'badge-dead-405.webp', size: 0.28, turn: -3,
    how: 'Deadlift 405 lb.',
    earned: data => heaviest(data, 'deadlift') >= 405 },
  { id: 'bench-315', name: 'Three Plate Bench', art: 'badge-bench-315.webp', size: 0.28, turn: -6,
    how: 'Bench press 315 lb.',
    earned: data => heaviest(data, 'bench-press') >= 315 },
  { id: 'squat-495', name: 'Five Plate Squat', art: 'badge-squat-495.webp', size: 0.28, turn: 4,
    how: 'Squat 495 lb.',
    earned: data => heaviest(data, 'squat') >= 495 },
  { id: 'dead-585', name: 'Six Plate Deadlift', art: 'badge-dead-585.webp', size: 0.28, turn: -3,
    how: 'Deadlift 585 lb.',
    earned: data => heaviest(data, 'deadlift') >= 585 },
  { id: 'club-1000', name: '1000 Pound Club', art: 'badge-club-1000.webp', size: 0.3, turn: -5,
    how: 'Your heaviest squat, bench and deadlift add up to 1,000 lb. Real lifts, not estimates.',
    earned: data => bigThree(data) >= 1000 },
  { id: 'club-1250', name: '1250 Pound Club', art: 'badge-club-1250.webp', size: 0.3, turn: 4,
    how: 'Your heaviest squat, bench and deadlift add up to 1,250 lb.',
    earned: data => bigThree(data) >= 1250 },
  { id: 'club-1500', name: '1500 Pound Club', art: 'badge-club-1500.webp', size: 0.3, turn: -6,
    how: 'Your heaviest squat, bench and deadlift add up to 1,500 lb.',
    earned: data => bigThree(data) >= 1500 },
  { id: 'elite-squat', name: 'Elite Squat', art: 'badge-elite-squat.webp', size: 0.29, turn: -5,
    how: 'Squat at the Elite level for your bodyweight. Real lifts, not estimates. Weigh in and pick your standards on the Stats page.',
    earned: data => elite(data, 'squat') },
  { id: 'elite-bench', name: 'Elite Bench', art: 'badge-elite-bench.webp', size: 0.29, turn: 4,
    how: 'Bench press at the Elite level for your bodyweight. Real lifts, not estimates. Weigh in and pick your standards on the Stats page.',
    earned: data => elite(data, 'bench-press') },
  { id: 'elite-dead', name: 'Elite Deadlift', art: 'badge-elite-dead.webp', size: 0.29, turn: -3,
    how: 'Deadlift at the Elite level for your bodyweight. Real lifts, not estimates. Weigh in and pick your standards on the Stats page.',
    earned: data => elite(data, 'deadlift') },
  { id: 'million', name: 'Million Pound Mover', art: 'badge-million.webp', size: 0.31, turn: -3,
    how: 'Move 1,000,000 lb in total: every weight times every rep, added up for good.',
    earned: data => totalMoved(data) >= 1000000 },
  { id: 'pages-100', name: 'One Hundred Pages', art: 'badge-pages-100.webp', size: 0.28, turn: 7,
    how: 'File 100 pages.',
    earned: data => data.pages.length >= 100 },
  { id: 'bag-50', name: 'Bag Work', art: 'badge-bag-50.webp', size: 0.28, turn: 8,
    how: 'Log 50 boxing sessions.',
    earned: data => cardioEntries(data).filter(c => findCardio(c.kindId).boxing).length >= 50 },
  { id: 'road-100', name: 'Road Work', art: 'badge-road-100.webp', size: 0.29, turn: 0,
    how: 'Run 100 miles in total.',
    earned: data => cardioEntries(data).filter(c => c.kindId === 'running').reduce((sum, c) => sum + num(c.values.miles), 0) >= 100 },
];

export function findSticker(id) {
  return STICKERS.find(s => s.id === id);
}

export function hasSticker(data, sticker) {
  return !sticker.earned || !!data.earned[sticker.id];
}

// Stickers showing on the cover right now.
export function onCover(data) {
  return STICKERS.filter(s => hasSticker(data, s) && !(data.stickers[s.id] && data.stickers[s.id].off));
}

// Hand out anything newly earned. Returns the ids of the new ones.
export function collect(data) {
  const fresh = [];
  for (const sticker of STICKERS) {
    if (!sticker.earned || data.earned[sticker.id]) continue;
    let ok = false;
    try { ok = sticker.earned(data); } catch { ok = false; }
    if (!ok) continue;
    data.earned[sticker.id] = dateKey();
    fresh.push(sticker.id);
  }
  return fresh;
}
