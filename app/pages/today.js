// Today's page. Before a page is started it puts the workout that is most likely
// next on top, one tap away. After that it is the page you write your sets on:
// the lift you are on is open, and the others wait folded on one line each.

import { h, put, titleBox, count, icon, shortDate, framedSketch, twoTap, noteField, holdStill } from '../ui.js';
import * as log from '../log.js';
import { clock } from '../rest.js';
import { poseFor } from '../poses.js';
import { collect } from '../awards.js';
import { CARDIO, CARDIO_UNITS } from '../../content/cardio.js';

export function render(el, ctx) {
  return ctx.store.get().draft ? writing(el, ctx) : starting(el, ctx);
}

// ---------- no page yet ----------

function starting(el, ctx) {
  const { words, store, sound } = ctx;
  const w = words.today;
  const { next, others } = log.nextUp(store.get());

  function begin(page) {
    store.update(d => { d.draft = page; }, 'draft');
    sound.play('pencil');
    ctx.refresh();
  }

  const nameBox = h('input', {
    class: 'write-in',
    type: 'text',
    maxlength: '40',
    placeholder: w.titlePlaceholder,
    'aria-label': w.titleLabel,
    enterkeyhint: 'go',
    autocomplete: 'off',
    onKeydown(e) { if (e.key === 'Enter') startBlank(); },
  });
  const units = store.get().settings.units;
  const startBlank = () => begin(log.newPage(nameBox.value.trim() || w.untitled, units));

  // "last Friday", "yesterday", or the date when it was longer ago
  function when(page) {
    const ago = log.daysUntil(log.dateKey(), page.date);
    const weekday = new Date(`${page.date}T12:00:00`).toLocaleDateString('en-US', { weekday: 'long' });
    if (ago <= 0) return w.whenToday;
    if (ago === 1) return w.whenYesterday;
    return ago <= 7 ? w.whenLast.replace('{day}', weekday) : log.niceDate(page.date).split(' · ')[1];
  }
  const liftNames = page => [...page.lifts.map(e => log.findLift(store.get(), e.liftId).name), ...(page.cardio || []).map(c => log.findCardio(c.kindId).name)].join(', ');
  const repeat = page => begin(log.repeatPage(store.get(), page));

  const fresh = h('div', { class: 'start fresh', hidden: !!next },
    nameBox,
    h('div', { class: 'chips' }, w.titleIdeas.map(idea =>
      h('button', { class: 'chip', type: 'button', 'data-sound': 'none', onClick: () => begin(log.newPage(idea, units)) }, idea))),
    h('button', { class: 'btn', type: 'button', 'data-sound': 'none', onClick: startBlank }, w.blankButton),
  );
  // The first time anyone opens it: how a page works, in three lines. Gone once a page is filed.
  const isNew = !store.get().pages.length;
  const welcome = isNew && h('div', { class: 'welcome' },
    h('h2', { class: 'welcome-title' }, w.welcomeTitle),
    h('ol', { class: 'welcome-steps' }, w.welcomeSteps.map(text => h('li', { class: 'hand' }, text))),
  );
  const freshButton = next && h('button', {
    class: 'btn btn-line fresh-open', type: 'button', 'aria-expanded': 'false',
    onClick() {
      freshButton.hidden = true;
      fresh.hidden = false;
      fresh.scrollIntoView({ block: 'nearest' });
    },
  }, w.freshButton);

  put(el,
    framedSketch('sketch-front-double-biceps.webp', w.figure),
    h('div', { class: 'head-block beside-fig' },
      h('p', { class: 'kicker' }, shortDate()),
      h('h1', { class: 'heading' }, w.title),
      !next && h('p', { class: 'hand' }, w.note),
    ),
    next && h('button', { class: 'repeat is-next', type: 'button', 'data-sound': 'none', onClick: () => repeat(next) },
      h('span', { class: 'kicker' }, w.nextLabel.replace('{when}', when(next))),
      h('span', { class: 'repeat-title' }, next.title),
      h('span', { class: 'repeat-meta' }, liftNames(next)),
      h('span', { class: 'btn repeat-go' }, w.repeatGo),
    ),
    others.length > 0 && h('div', { class: 'start' },
      h('p', { class: 'label' }, w.othersLabel),
      others.map(page => h('button', { class: 'repeat', type: 'button', 'data-sound': 'none', onClick: () => repeat(page) },
        h('span', { class: 'repeat-title' }, page.title),
        h('span', { class: 'repeat-meta' }, when(page).replace(w.whenLast.replace('{day}', ''), '')),
      )),
    ),
    !next && h('p', { class: 'label' }, w.startLabel),
    freshButton,
    fresh,
    welcome,
  );
  return { subject: 'start' };
}

// ---------- writing the page ----------

function writing(el, ctx) {
  const { words, store, sound, toast } = ctx;
  const w = words.today;
  const data = store.get();
  const page = data.draft;
  const unit = page.unit;
  const save = () => store.update(() => {}, 'draft'); // the page is changed in place, then saved

  let rows = [];      // rows[lift][set] = the pieces of that row on screen; only the open lift has any
  let blocks = [];    // one element per lift: its card when it is open, one line when it is folded
  let active = firstOpen();              // the set you are on
  let openLi = active ? active.li : -1;  // the lift that is open; -1 when all are folded
  let folding = 0;                       // the moment between finishing a lift and folding it away

  function firstOpen(from = 0) {
    for (let li = from; li < page.lifts.length; li++) {
      const si = page.lifts[li].sets.findIndex(s => !s.done);
      if (si >= 0) return { li, si };
    }
    return from > 0 ? firstOpen(0) : null;
  }

  const liftOf = li => log.findLift(data, page.lifts[li].liftId);
  const prevOf = li => log.lastTime(data, page.lifts[li].liftId, page.unit);
  const cleanNumber = text => text.replace(',', '.').replace(/[^0-9.]/g, '');

  // ----- the tools under the set you are on -----
  const plateLine = h('div', { class: 'plates' });
  // warm-ups up to the set you are on (barbell lifts only)
  const warmList = h('div', { class: 'warmups', hidden: true });
  const warmButton = h('button', {
    class: 'btn btn-line btn-small warm-btn',
    type: 'button',
    'aria-expanded': 'false',
    onClick() {
      ctx.state.warmOpen = !ctx.state.warmOpen;
      showPlates();
    },
  }, w.warmups);
  const stepButton = (label, name, field, sign) =>
    h('button', { type: 'button', 'aria-label': name, onClick: () => nudge(field, sign) }, label);
  const weightMinus = stepButton(`−${log.STEP[unit]}`, 'Less weight', 'w', -1);
  const weightPlus = stepButton(`+${log.STEP[unit]}`, 'More weight', 'w', 1);
  const repsMinus = stepButton('−1', 'Fewer reps', 'r', -1);
  const repsPlus = stepButton('+1', 'More reps', 'r', 1);
  // How hard it was, for the set you are on.
  const rpeBox = h('input', {
    class: 'rpe', type: 'text', inputmode: 'decimal', autocomplete: 'off', 'aria-label': w.cols.rpe,
    onInput() {
      if (!active) return;
      const { li, si } = active;
      const clean = cleanNumber(rpeBox.value);
      if (clean !== rpeBox.value) rpeBox.value = clean;
      page.lifts[li].sets[si].rpe = clean;
      save();
      showNote(li, si);
    },
  });
  const tools = h('div', { class: 'set-tools' },
    h('div', { class: 'set-keys' }, weightMinus, weightPlus, repsMinus, repsPlus),
    plateLine,
    h('div', { class: 'set-extras' },
      h('button', {
        class: 'btn btn-line btn-small rest-btn',
        type: 'button',
        onClick: () => ctx.rest.start(store.get().settings.restSeconds),
      }, `${w.rest} ${clock(data.settings.restSeconds)}`),
      warmButton,
      h('label', { class: 'rpe-box' }, w.cols.rpe, rpeBox),
    ),
    warmList,
  );

  function nudge(field, sign) {
    if (!active) return;
    const { li, si } = active;
    const entry = page.lifts[li];
    const set = entry.sets[si];
    const timed = liftOf(li).kind === 'timed';
    const step = field === 'w' ? log.STEP[unit] : timed ? 5 : 1;
    const start = set[field] !== '' ? log.num(set[field]) : log.num(log.ghost(entry, si, prevOf(li))[field]);
    set[field] = log.tidy(Math.max(0, start + sign * step));
    save();
    const input = field === 'w' ? rows[li][si].weight : rows[li][si].reps;
    input.value = set[field];
    input.classList.remove('is-bumped');
    void input.offsetWidth; // lets the little jump replay
    input.classList.add('is-bumped');
    afterEdit(li, si);
  }

  function showPlates() {
    plateLine.replaceChildren();
    warmButton.hidden = true;
    warmList.hidden = true;
    if (!active) return;
    const { li, si } = active;
    const lift = liftOf(li);
    const timed = lift.kind === 'timed';
    rpeBox.value = page.lifts[li].sets[si].rpe || '';
    repsMinus.textContent = timed ? '−5' : '−1';
    repsPlus.textContent = timed ? '+5' : '+1';
    if (!log.isBarbell(lift)) return;
    const entry = page.lifts[li];
    const total = entry.sets[si].w || log.ghost(entry, si, prevOf(li)).w;
    const load = log.plates(total, unit);
    showWarmups(total);
    if (!load) return;
    if (!load.list.length) {
      plateLine.append(`${w.barOnly}: ${load.bar} ${unit}`);
      return;
    }
    plateLine.append(w.eachSide, ...load.list.map(p => h('span', { class: 'plate' }, log.tidy(p))), `${w.onA} ${load.bar} ${unit} ${w.bar}`);
  }

  function showWarmups(total) {
    const steps = log.warmups(total, unit);
    warmButton.hidden = !steps.length;
    const open = !!ctx.state.warmOpen && steps.length > 0;
    warmButton.textContent = open ? w.warmupsHide : w.warmups;
    warmButton.setAttribute('aria-expanded', String(open));
    warmList.hidden = !open;
    if (!open) return;
    const plateText = p => (p && p.list.length ? p.list.map(x => h('span', { class: 'plate' }, log.tidy(x))) : [h('span', { class: 'warm-bar' }, w.barOnly)]);
    warmList.replaceChildren(
      h('p', { class: 'label warm-title' }, w.warmupFor.replace('{w}', `${log.tidy(log.num(total))} ${unit}`)),
      h('ol', { class: 'warm-steps' }, steps.map(x => h('li', { class: 'warm-step' },
        h('span', { class: 'warm-n' }, `${log.tidy(x.w)} × ${x.r}`),
        h('span', { class: 'plates warm-plates' }, plateText(x.plates))))),
      h('p', { class: 'quiet warm-note' }, w.warmupNote),
    );
  }

  function placeTools() {
    for (const liftRows of rows) for (const r of liftRows || []) r.row.classList.remove('is-active');
    if (!active || !rows[active.li] || !rows[active.li][active.si]) {
      tools.remove();
      return;
    }
    const r = rows[active.li][active.si];
    r.row.classList.add('is-active');
    r.row.after(tools);
    showPlates();
  }

  function setActive(li, si) {
    clearTimeout(folding);
    if (active && active.li === li && active.si === si) return;
    active = { li, si };
    holdStill(rows[li][si].row, placeTools);
  }

  // ----- one set -----

  // The handwritten note under a finished set: how it compares with last time.
  function showNote(li, si) {
    const r = rows[li][si];
    const set = page.lifts[li].sets[si];
    const prev = prevOf(li);
    const then = prev && prev.sets[si];
    const result = set.done && then ? log.compare(set, then, unit, liftOf(li)) : null;
    const bits = [result && (result.dir ? `${result.text} ${w.onLastTime}` : w.same), set.rpe && `${w.cols.rpe} ${set.rpe}`].filter(Boolean);
    r.note.hidden = !bits.length;
    r.note.textContent = bits.join(' · ');
    r.note.className = `set-note ${result && result.dir > 0 ? 'up' : result && result.dir < 0 ? 'down' : 'hand'}`;
  }

  // The pencilled-in numbers for a lift, which shift as sets get written.
  function showGhosts(li) {
    const entry = page.lifts[li];
    const lift = liftOf(li);
    entry.sets.forEach((set, si) => {
      const g = log.ghost(entry, si, prevOf(li));
      rows[li][si].weight.placeholder = g.w || (lift.kind === 'bodyweight' ? 'BW' : '');
      rows[li][si].reps.placeholder = g.r;
    });
  }

  function afterEdit(li, si) {
    showGhosts(li);
    showNote(li, si);
    if (active && active.li === li) showPlates();
  }

  function toggle(li, si) {
    clearTimeout(folding);
    const entry = page.lifts[li];
    const set = entry.sets[si];
    const r = rows[li][si];
    if (set.done) {
      set.done = false;
      save();
      sound.play('tap');
    } else {
      // An empty box takes the pencilled-in number.
      const g = log.ghost(entry, si, prevOf(li));
      const repsNow = set.r === '' ? g.r : set.r;
      if (!log.num(repsNow)) {
        setActive(li, si);
        toast(w.needReps);
        r.reps.focus();
        return;
      }
      set.r = repsNow;
      if (set.w === '') set.w = g.w;
      set.done = true;
      save();
      r.weight.value = set.w;
      r.reps.value = set.r;
      sound.play('pencil');
    }
    r.check.setAttribute('aria-pressed', String(set.done));
    r.row.classList.toggle('is-done', set.done);
    afterEdit(li, si);
    showCount();
    if (!set.done) {
      active = { li, si };
    } else {
      // Move on to the next open set in this lift. When it was the last one, the
      // lift folds away after a moment, long enough to read how it went, and the
      // next one opens under it.
      let next = entry.sets.findIndex((s, i) => i > si && !s.done);
      if (next < 0) next = entry.sets.findIndex(s => !s.done);
      active = next >= 0 ? { li, si: next } : null;
      if (next < 0) folding = setTimeout(() => {
        const then = firstOpen(li + 1);
        openUp(then ? then.li : -1, li);
      }, 650);
    }
    holdStill(r.row, placeTools);
  }

  // Opens one lift and folds the rest. `anchor` is the lift that keeps its place on
  // the screen while the others move around it.
  function openUp(li, anchor = li) {
    clearTimeout(folding);
    const scroller = el.parentElement;
    const was = openLi;
    const before = blocks[anchor] && blocks[anchor].getBoundingClientRect().top;
    tools.remove();
    openLi = li;
    const si = li < 0 ? -1 : page.lifts[li].sets.findIndex(s => !s.done);
    active = si < 0 ? null : { li, si };
    for (const i of new Set([was, li])) {
      if (i < 0 || !blocks[i]) continue;
      const fresh = blockFor(i);
      blocks[i].replaceWith(fresh);
      blocks[i] = fresh;
      settle(i);
    }
    placeTools();
    if (!scroller || !blocks[anchor]) return;
    scroller.scrollTop += blocks[anchor].getBoundingClientRect().top - before;
    // and all of the open lift is in sight, above the bar at the bottom
    const card = blocks[li < 0 ? anchor : li].getBoundingClientRect();
    const top = scroller.getBoundingClientRect().top + 10, bottom = foot.getBoundingClientRect().top - 10;
    if (card.bottom > bottom) scroller.scrollTop += Math.min(card.bottom - bottom, card.top - top);
    else if (card.top < top) scroller.scrollTop -= top - card.top;
  }

  // Once a lift's block is on the page: its pencilled numbers and its notes.
  function settle(li) {
    if (li !== openLi) return;
    showGhosts(li);
    page.lifts[li].sets.forEach((_, si) => showNote(li, si));
  }

  function setRow(li, si) {
    const set = page.lifts[li].sets[si];
    const lift = liftOf(li);
    const field = (key, label, mode, extra) => {
      const input = h('input', {
        type: 'text',
        inputmode: mode,
        autocomplete: 'off',
        class: extra,
        value: set[key],
        'aria-label': `${lift.name}, set ${si + 1}, ${label}`,
        onFocus: () => setActive(li, si),
        onInput() {
          const clean = cleanNumber(input.value);
          if (clean !== input.value) input.value = clean;
          set[key] = clean;
          save();
          afterEdit(li, si);
        },
      });
      return input;
    };
    const weight = field('w', unit, 'decimal');
    const reps = field('r', lift.kind === 'timed' ? 'seconds' : 'reps', 'numeric');
    const check = h('button', {
      class: 'check',
      type: 'button',
      'aria-pressed': String(set.done),
      'aria-label': `${lift.name}, set ${si + 1} done`,
      'data-sound': 'none',
      onClick: () => toggle(li, si),
    }, icon('M5 13l4.5 4.5L19 7'));
    const note = h('p', { class: 'set-note', hidden: true });
    const row = h('div', { class: `set-row${set.done ? ' is-done' : ''}` },
      h('button', { class: 'set-n', type: 'button', 'aria-label': `Go to set ${si + 1}`, onClick: () => setActive(li, si) }, String(si + 1)),
      weight, reps, check, note,
    );
    return { row, weight, reps, check, note };
  }

  // ----- one lift -----

  // The standing note for a lift: cues, seat settings, anything worth
  // remembering. It belongs to the lift, so it shows on every page.
  function liftNote(lift) {
    return noteField({
      get: () => store.get().liftNotes[lift.id],
      set: text => store.updateSoon(d => {
        if (text.trim()) d.liftNotes[lift.id] = text;
        else delete d.liftNotes[lift.id];
      }, 'draft'),
      placeholder: w.notePlaceholder,
      addLabel: w.addNote,
      doneLabel: w.noteDone,
      label: `${lift.name}: ${w.noteLabel}`,
    });
  }

  const blockFor = li => (li === openLi ? liftBlock(page.lifts[li], li) : foldedLift(page.lifts[li], li));

  // A lift waiting its turn, or done with: one line. Tap it to open it.
  function foldedLift(entry, li) {
    rows[li] = null;
    const lift = liftOf(li);
    const done = entry.sets.filter(s => s.done).length;
    const all = done > 0 && done === entry.sets.length;
    const best = all && log.bestSet(entry);
    const says = best ? log.setText(best, lift) : done ? `${done} ${w.of} ${entry.sets.length}` : count(entry.sets.length, words.count.set);
    return h('button', { class: `lift is-folded${all ? ' is-done' : ''}`, type: 'button', 'aria-expanded': 'false', onClick: () => openUp(li) },
      h('span', { class: 'fold-tick', 'aria-hidden': 'true' }, all ? icon('M5 13l4.5 4.5L19 7') : null),
      h('span', { class: 'lift-name' }, lift.name),
      h('span', { class: 'fold-note' }, says),
    );
  }

  function liftBlock(entry, li) {
    const lift = liftOf(li);
    const prev = prevOf(li);
    rows[li] = entry.sets.map((_, si) => setRow(li, si));

    const remove = twoTap(
      h('button', { class: 'lift-remove', type: 'button' }, w.removeLift),
      w.removeLiftConfirm,
      () => { page.lifts.splice(li, 1); save(); active = firstOpen(); openLi = active ? active.li : -1; draw(); },
    );
    const standing = liftNote(lift);
    const written = !!(store.get().liftNotes[lift.id] || '').trim();
    const block = h('section', { class: 'lift is-open' },
      h('div', { class: 'lift-head' },
        h('h2', { class: 'lift-name' }, lift.name),
        page.lifts.length > 1 && h('span', { class: 'kicker lift-place' }, w.place.replace('{n}', w.nth[li] || String(li + 1)).replace('{all}', page.lifts.length)),
        h('p', { class: 'lift-last' }, prev ? `${w.lastTime}: ${log.setsText(prev.sets, lift)}` : w.firstTime),
        written && standing,
      ),
      h('div', { class: 'set-cols', 'aria-hidden': 'true' },
        h('span'),
        h('span', null, lift.kind === 'bodyweight' ? w.cols.added : unit),
        h('span', null, lift.kind === 'timed' ? w.cols.seconds : w.cols.reps),
        h('span'),
      ),
      rows[li].map(r => r.row),
      h('div', { class: 'lift-foot' },
        h('button', {
          class: 'btn btn-line btn-small',
          type: 'button',
          onClick() {
            clearTimeout(folding);
            entry.sets.push({ w: '', r: '', rpe: '', done: false });
            save();
            if (!active) active = { li, si: entry.sets.length - 1 };
            redraw(li);
          },
        }, w.addSet),
        entry.sets.length > 1 && h('button', {
          class: 'btn btn-line btn-small',
          type: 'button',
          onClick() {
            entry.sets.pop();
            save();
            if (active && active.si >= entry.sets.length) {
              const si = entry.sets.findIndex(s => !s.done);
              active = si < 0 ? null : { li, si };
            }
            redraw(li);
          },
        }, w.removeSet),
        remove,
      ),
      // A note about this lift today only ("left shoulder felt off").
      h('div', { class: 'day-note' }, !written && standing, noteField({
        get: () => entry.note,
        set: text => { if (text.trim()) entry.note = text; else delete entry.note; store.updateSoon(() => {}, 'draft'); },
        placeholder: w.dayNotePlaceholder,
        addLabel: w.addDayNote,
        doneLabel: w.noteDone,
        label: `${lift.name}: ${w.dayNoteLabel}`,
      })),
    );
    return block;
  }

  const listEl = h('div', { class: 'lifts' });

  // ----- cardio: boxing, running and the rest -----
  page.cardio = page.cardio || [];
  const cardioEl = h('div', { class: 'lifts' });

  function cardioBlock(entry, ci) {
    const kind = log.findCardio(entry.kindId);
    const boxes = kind.fields.map(name => {
      const input = h('input', {
        type: 'text',
        inputmode: 'decimal',
        autocomplete: 'off',
        value: entry.values[name] || '',
        'aria-label': `${kind.name}, ${name}`,
        onInput() {
          const clean = cleanNumber(input.value);
          if (clean !== input.value) input.value = clean;
          entry.values[name] = clean;
          save();
        },
      });
      return h('label', { class: 'cardio-box' }, input, h('span', null, CARDIO_UNITS[name]));
    });
    const check = h('button', {
      class: 'check',
      type: 'button',
      'aria-pressed': String(entry.done),
      'aria-label': `${kind.name} done`,
      'data-sound': 'none',
      onClick() {
        if (!entry.done && !log.hasNumbers(entry)) {
          toast(w.needCardio);
          boxes[0].querySelector('input').focus();
          return;
        }
        entry.done = !entry.done;
        save();
        sound.play(entry.done ? 'pencil' : 'tap');
        check.setAttribute('aria-pressed', String(entry.done));
        block.classList.toggle('is-done', entry.done);
      },
    }, icon('M5 13l4.5 4.5L19 7'));
    const remove = twoTap(
      h('button', { class: 'lift-remove', type: 'button' }, w.removeLift),
      w.removeLiftConfirm,
      () => { page.cardio.splice(ci, 1); save(); drawCardio(); },
    );
    const block = h('section', { class: `lift cardio${kind.boxing ? ' is-boxing' : ''}${entry.done ? ' is-done' : ''}` },
      h('div', { class: 'lift-head' }, h('div', null, h('h2', { class: 'lift-name' }, kind.name)), remove),
      h('div', { class: 'cardio-row' }, boxes, check),
      kind.boxing && h('div', { class: 'lift-foot' },
        h('button', {
          class: 'btn btn-small',
          type: 'button',
          onClick() {
            const s = store.get().settings;
            ctx.rest.startRounds({
              rounds: s.roundCount,
              work: s.roundSeconds,
              rest: s.breakSeconds,
              // Each finished round is written into this entry, even if the
              // page has been flipped away from.
              onRound(done, seconds) {
                entry.values.rounds = String(done);
                entry.values.minutes = log.tidy(Math.round(seconds / 6) / 10);
                store.update(() => {}, 'draft');
                window.dispatchEvent(new CustomEvent('composition:rounds'));
              },
            });
          },
        }, `${w.roundsButton} ${data.settings.roundCount} × ${clock(data.settings.roundSeconds)}`),
      ),
    );
    return block;
  }

  let cardioBlocks = [];
  function drawCardio() {
    cardioBlocks = page.cardio.map(cardioBlock);
    cardioEl.replaceChildren(...cardioBlocks);
    emptyNote.hidden = page.lifts.length + page.cardio.length > 0;
  }

  // The choices that open under "+ Add cardio".
  const cardioTray = h('div', { class: 'chips', hidden: true }, CARDIO.map(kind =>
    h('button', {
      class: `chip${kind.boxing ? ' is-boxing' : ''}`,
      type: 'button',
      'data-sound': 'none',
      onClick() {
        log.addCardio(page, kind.id);
        save();
        sound.play('pencil');
        cardioTray.hidden = true;
        drawCardio();
        cardioBlocks[cardioBlocks.length - 1].scrollIntoView({ block: 'center' });
      },
    }, kind.name)));

  // One lift gained or lost a set: only that lift is drawn again, and its name
  // stays where it is on the screen.
  function redraw(li) {
    holdStill(blocks[li].querySelector('.lift-name'), () => {
      tools.remove();
      const fresh = blockFor(li);
      blocks[li].replaceWith(fresh);
      blocks[li] = fresh;
      settle(li);
      showCount();
      placeTools();
    });
  }

  function draw() {
    rows = [];
    blocks = page.lifts.map((_, li) => blockFor(li));
    listEl.replaceChildren(...blocks);
    emptyNote.hidden = page.lifts.length + page.cardio.length > 0;
    if (openLi >= 0) settle(openLi);
    showCount();
    placeTools();
  }

  // ----- the page around the lifts -----

  const title = titleBox({
    maxlength: '40',
    value: page.title,
    'aria-label': w.titleLabel,
    autocomplete: 'off',
    onInput() { page.title = title.value; save(); },
    onBlur() { if (!title.value.trim()) { title.value = page.title = w.untitled; save(); } },
  });
  const emptyNote = h('p', { class: 'hand' }, w.empty);
  const countLine = h('p', { class: 'hand set-count' });
  function showCount() {
    const all = page.lifts.reduce((n, e) => n + e.sets.length, 0);
    const done = page.lifts.reduce((n, e) => n + e.sets.filter(s => s.done).length, 0);
    countLine.textContent = all ? `${done} ${w.of} ${count(all, words.count.set)}` : '';
  }

  const doneCount = () => page.lifts.reduce((n, e) => n + e.sets.filter(s => s.done).length, 0) + page.cardio.filter(c => c.done).length;
  const openCount = () => page.lifts.reduce((n, e) => n + e.sets.filter(s => !s.done).length, 0) + page.cardio.filter(c => !c.done).length;
  function fileIt() {
    ctx.rest.stop();
    store.update(d => {
      const summary = log.fileDraft(d);
      summary.stickers = collect(d);
      ctx.state.newStickers = [...(ctx.state.newStickers || []), ...summary.stickers];
    });
    ctx.state.justFiled = true;
    ctx.go('filed');
  }
  const fileButton = h('button', { class: 'btn', type: 'button', 'data-sound': 'none' }, w.file);
  twoTap(fileButton, w.fileConfirm, fileIt, () => {
    if (!doneCount()) { sound.play('tap'); toast(w.needOneSet); return false; }
    const open = openCount();
    if (!open) { fileIt(); return false; }
    sound.play('tap');
    toast(`${open} ${w.leftOff}`);
    return true;
  });

  const tear = twoTap(h('button', { class: 'link-btn', type: 'button' }, w.tear), w.tearConfirm, () => {
    ctx.rest.stop();
    store.update(d => { d.draft = null; }, 'draft');
    toast(w.torn);
    ctx.refresh();
  });

  // The bar along the bottom, always in reach.
  const foot = h('div', { class: 'page-foot' },
    cardioTray,
    h('a', { class: 'btn btn-line', href: '#add' }, w.addLift),
    h('button', { class: 'btn btn-line btn-cardio', type: 'button', 'aria-expanded': 'false', onClick(e) {
      cardioTray.hidden = !cardioTray.hidden;
      e.currentTarget.setAttribute('aria-expanded', String(!cardioTray.hidden));
    } }, w.addCardio),
    fileButton,
  );

  put(el,
    h('div', { class: 'small-fig' }, framedSketch(poseFor(data, page), '')),
    h('div', { class: 'head-block beside-fig' },
      h('p', { class: 'kicker' }, shortDate()),
      title,
      countLine,
    ),
    emptyNote,
    listEl,
    cardioEl,
    tear,
    foot,
  );
  // Coming back from "add a lift": open the new lift, and bring it into view.
  const focusLift = ctx.state.focusLift;
  ctx.state.focusLift = null;
  if (focusLift != null && page.lifts[focusLift]) {
    openLi = focusLift;
    const si = page.lifts[focusLift].sets.findIndex(s => !s.done);
    active = si < 0 ? null : { li: focusLift, si };
  }
  draw();
  drawCardio();

  // The round timer writes rounds into a boxing entry; show them as they land.
  const onRounds = () => drawCardio();
  window.addEventListener('composition:rounds', onRounds);

  return {
    subject: page.id,
    keepsUp: () => store.get().draft === page,
    cleanUp() { clearTimeout(folding); window.removeEventListener('composition:rounds', onRounds); },
    onAttached() {
      if (focusLift == null || !blocks[focusLift]) return;
      title.grow();   // a long title wraps and pushes the lifts down, so size it first
      const scroller = el.parentElement;
      const show = () => { scroller.scrollTop = Math.max(0, blocks[focusLift].offsetTop - 12); };
      show();
      // iPhones may put a page back to the top as the keyboard folds away from the
      // search box. Once the turn is over, look again, unless a finger is at work.
      const again = setTimeout(show, 320);
      scroller.addEventListener('pointerdown', () => clearTimeout(again), { once: true, passive: true });
    },
  };
}
