// Saving. Everything the app remembers lives in one object, kept on this device.
// The format number lets old saves be upgraded instead of lost.
//
//   settings     sound, units, default rest length
//   pages        every filed workout page, oldest first
//   draft        the page being written today, or null
//   customLifts  lifts the person added themselves
//   liftNotes    a standing note for each lift: id -> text
//   weighins     bodyweight in pounds by day: [{ date, w }]
//   maxes        one-rep maxes logged straight in: [{ id, liftId, w, unit, date }]
//   measures     tape measurements in inches: [{ site, date, in }]
//   stickersSince  the day the stickers started fresh, or ''
//   meet         the meet being counted down to: { date, name }, or null

import { dateKey } from './log.js';

const KEY = 'composition.app.v1';
const FORMAT = 1;

function blank() {
  return {
    version: FORMAT,
    settings: { sound: true, units: 'lb', restSeconds: 120, roundCount: 6, roundSeconds: 180, breakSeconds: 60, sex: null },
    pages: [],
    draft: null,     // the page being written today
    customLifts: [], // lifts the person added themselves
    liftNotes: {},   // a standing note for each lift
    weighins: [],    // bodyweight in pounds by day
    maxes: [],       // one-rep maxes logged straight in, outside a page
    measures: [],    // tape measurements in inches
    meet: null,      // the meet being counted down to
    stickersSince: '', // lifts from this day on count for the lifting stickers
    earned: {},      // stickers earned: id -> the day it was earned
    stickers: {},    // where each sticker sits on the cover: id -> { x, y, z, off }
  };
}

// Fill in anything missing so older or hand-edited saves still load.
function tidy(raw) {
  const base = blank();
  if (!raw || typeof raw !== 'object') return base;
  const settings = { ...base.settings, ...(raw.settings && typeof raw.settings === 'object' ? raw.settings : {}) };
  settings.restSeconds = Math.min(600, Math.max(15, Math.round(+settings.restSeconds) || 120));
  settings.roundCount = Math.min(15, Math.max(1, Math.round(+settings.roundCount) || 6));
  settings.roundSeconds = Math.min(600, Math.max(30, Math.round(+settings.roundSeconds) || 180));
  settings.breakSeconds = Math.min(300, Math.max(15, Math.round(+settings.breakSeconds) || 60));
  settings.sex = settings.sex === 'men' || settings.sex === 'women' ? settings.sex : null;
  settings.units = settings.units === 'kg' ? 'kg' : 'lb';
  settings.look = settings.look === 'garage' ? 'garage' : 'paper';
  // Bodyweight used to be a single setting; it is now the latest weigh-in.
  let weighins = Array.isArray(raw.weighins) ? raw.weighins.filter(x => x && x.date && +x.w > 0) : [];
  if (!weighins.length && +settings.bodyweight > 0) weighins = [{ date: new Date().toISOString().slice(0, 10), w: +settings.bodyweight }];
  delete settings.bodyweight;
  // The sticker list got shorter and harder in round 5. A notebook with stickers
  // from the old list starts fresh: those come off, and the four that came with
  // it stay where they are. Pages, maxes and weigh-ins are not touched.
  let earned = raw.earned && typeof raw.earned === 'object' ? raw.earned : {};
  let stickers = raw.stickers && typeof raw.stickers === 'object' ? raw.stickers : {};
  let since = typeof raw.stickersSince === 'string' ? raw.stickersSince : '';
  if (raw.stickersSince === undefined && Object.keys(earned).length) {
    stickers = Object.fromEntries(Object.entries(stickers).filter(([id]) => !earned[id]));
    earned = {};
    since = dateKey();
  }
  return {
    ...base,
    ...raw,
    version: FORMAT,
    settings,
    pages: Array.isArray(raw.pages) ? raw.pages.filter(p => p && Array.isArray(p.lifts)) : [],
    draft: raw.draft && Array.isArray(raw.draft.lifts) ? raw.draft : null,
    customLifts: Array.isArray(raw.customLifts) ? raw.customLifts.filter(l => l && l.id && l.name).map(tidyLift) : [],
    liftNotes: raw.liftNotes && typeof raw.liftNotes === 'object' ? raw.liftNotes : {},
    maxes: Array.isArray(raw.maxes) ? raw.maxes.filter(m => m && m.liftId && +m.w > 0 && m.date) : [],
    weighins,
    measures: Array.isArray(raw.measures) ? raw.measures.filter(m => m && m.site && m.date && +m.in > 0) : [],
    meet: raw.meet && /^\d{4}-\d{2}-\d{2}$/.test(raw.meet.date) ? { date: raw.meet.date, name: String(raw.meet.name || '') } : null,
    stickersSince: since,
    earned,
    stickers,
  };
}

// A lift of your own: its muscle lists are always words, or left off.
function tidyLift(lift) {
  const out = { ...lift };
  for (const key of ['works', 'helps']) if (typeof out[key] !== 'string' || !out[key].trim()) delete out[key];
  return out;
}

let persistent = true;
let data = load();

function load() {
  try {
    const text = localStorage.getItem(KEY);
    return text ? tidy(JSON.parse(text)) : blank();
  } catch {
    persistent = false;
    return blank();
  }
}

function save() {
  try {
    localStorage.setItem(KEY, JSON.stringify(data));
    persistent = true;
  } catch {
    persistent = false;
  }
}

// Check once at startup whether this browser lets us save at all.
try {
  localStorage.setItem(KEY + '.check', '1');
  localStorage.removeItem(KEY + '.check');
} catch {
  persistent = false;
}

export function get() {
  return data;
}

export function isSaving() {
  return persistent;
}

// How many times each part has been written to. A page compares these with what
// they were when it was drawn, to know whether it is out of date (router.js).
// 'draft' is today's page, which changes with every set; 'book' is all the rest.
const written = { book: 0, draft: 0 };
let listener = null;
function wrote(part) {
  written[part] += 1;
  if (listener) listener(part);
}
export function writes() {
  return written;
}
export function onWrite(fn) {
  listener = fn;
}

// Change the saved data: store.update(d => { d.settings.sound = false; })
// When only today's page changed, say so: store.update(change, 'draft')
export function update(change, part = 'book') {
  change(data);
  save();
  wrote(part);
}

// For typing: save shortly after the last keystroke instead of on every one.
let later = 0;
export function updateSoon(change, part = 'book') {
  change(data);
  wrote(part);
  clearTimeout(later);
  later = setTimeout(() => { later = 0; save(); }, 300);
}
// If the page closes with a save still waiting, do it now.
window.addEventListener('pagehide', () => {
  if (!later) return;
  clearTimeout(later);
  later = 0;
  save();
});

// A backup is plain text the person can keep anywhere.
export function exportText() {
  return JSON.stringify({ app: 'composition', format: FORMAT, savedAt: new Date().toISOString(), data });
}

// Returns the cleaned-up data if the text is a real backup, otherwise null.
export function readBackup(text) {
  try {
    const parsed = JSON.parse(String(text).trim());
    if (!parsed || parsed.app !== 'composition' || typeof parsed.data !== 'object' || !parsed.data) return null;
    if (typeof parsed.format !== 'number' || parsed.format > FORMAT) return null;
    return tidy(parsed.data);
  } catch {
    return null;
  }
}

export function importText(text) {
  const restored = readBackup(text);
  if (!restored) return false;
  data = restored;
  save();
  wrote('book');
  return true;
}
