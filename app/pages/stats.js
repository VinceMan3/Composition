// Progress, behind four dividers. Lifts: the Big Three with their levels, the
// total with Wilks and DOTS, and a chart of each. Body: bodyweight, the tape
// measure and progress photos. Then the training calendar, and the records.
// Everything is worked out in pounds and shown in the unit picked under More.

import { h, put, art, count, twoTap, framedSketch } from '../ui.js';
import { chart } from '../chart.js';
import { mark, weekKey } from '../week.js';
import { dividers } from '../dividers.js';
import { levelLine } from '../levels.js';
import { collect, findSticker } from '../awards.js';
import { dateKey, daysUntil, niceDate, findCardio, num, tidy } from '../log.js';
import { BIG_THREE, bests, history, weighins, bodyweight, scores, level, monthChange } from '../strength.js';
import { unitOf, fromLb, toLbFrom, show } from '../units.js';
import { addPhoto, listPhotos, photoUrl, removePhoto } from '../photos.js';
import { growFrom, inkIn } from '../feel.js';
import { MEASURES, lengthUnit, fromIn, toInFrom, showLength, measured, latestOf, addMeasure } from '../measures.js';

export function render(el, ctx) {
  const w = ctx.words.stats;
  const parts = dividers(ctx, 'stats', [
    { id: 'lifts', name: w.dividers.lifts, draw: () => liftsPart(ctx) },
    { id: 'body', name: w.dividers.body, draw: () => bodyPart(ctx) },
    { id: 'calendar', name: w.dividers.calendar, draw: () => calendarPart(ctx) },
    { id: 'records', name: w.dividers.records, draw: () => recordsPart(ctx) },
  ]);
  put(el, parts.bar, parts.body);
  return { onShow: parts.sync };
}

const aMonthAgo = () => dateKey(new Date(Date.now() - 30 * 86400000));

// ---------- Lifts ----------
function liftsPart(ctx) {
  const { words, store } = ctx;
  const w = words.stats;
  const data = store.get();
  const unit = unitOf(data);
  const bw = bodyweight(data);
  const sex = data.settings.sex;
  const meetIn = data.meet ? daysUntil(data.meet.date) : -1;
  const unitTag = () => h('span', { class: 'total-unit' }, ` ${unit}`);
  const monthAgo = aMonthAgo();

  const best = Object.fromEntries(BIG_THREE.map(id => [id, bests(data, id)]));
  const recentRecord = id => data.pages.some(p => p.date >= monthAgo &&
    ((p.summary && p.summary.records) || []).some(r => r.name === w.names[id] && r.kind !== 'top'));

  const sexButtons = ['men', 'women'].map(choice => h('button', {
    class: 'chip',
    type: 'button',
    'aria-pressed': String(sex === choice),
    onClick() {
      store.update(d => { d.settings.sex = choice; });
      ctx.refresh();
    },
  }, w[choice]));

  // One row: the max big on the left; name, the month's change and the level.
  const liftRow = id => {
    const b = best[id];
    const lv = level(id, b.max, bw, sex);
    const change = monthChange(data, id);
    const record = recentRecord(id);
    return h('button', {
      class: `b3-row${record ? ' is-record' : ''}`,
      type: 'button',
      'data-sound': 'none',
      onClick() { ctx.state.openLift = id; ctx.state.liftFrom = 'stats'; ctx.go('lift'); },
    },
      h('span', { class: 'b3-n' }, b.max ? show(b.isTested ? b.max : Math.round(b.max), unit) : '–', b.max ? unitTag() : null),
      h('span', { class: 'b3-info' },
        h('span', { class: 'b3-name' }, w.names[id], b.max ? h('span', { class: 'b3-source' }, b.isTested ? w.tested : w.estimated) : null),
        b.max
          ? h('span', { class: `b3-change${change > 0 ? ' up' : ''}` },
            change > 0 ? `▲ +${show(Math.round(change), unit)} ${unit} ${w.thisMonth}` : w.steady)
          : h('span', { class: 'b3-change' }, w.notYet),
      ),
      record && art('ribbon-record.png', 'b3-ribbon', 240, 326),
      b.max
        ? h('span', { class: 'b3-level' }, lv ? levelLine(lv, w, unit) : h('span', { class: 'quiet' }, sex ? w.needBody : w.needSex))
        : null,
    );
  };

  const total = BIG_THREE.reduce((sum, id) => sum + best[id].top, 0);
  const sc = scores(total, bw, sex);
  // The three above can be estimates; a total only counts what was really lifted, and says so.
  const banner = h('div', { class: 'b3-total' },
    h('span', { class: 'b3-total-label' }, BIG_THREE.some(id => best[id].max > best[id].top + 0.5) ? w.totalLifted : w.totalLabel),
    h('span', { class: 'b3-total-n' }, show(total, unit), h('span', { class: 'total-unit' }, ` ${unit}`)),
    h('span', { class: 'b3-scores' }, sc ? [h('span', null, `${w.wilks} ${sc.wilks}`), h('span', null, `${w.dots} ${sc.dots}`)] : bw > 0 ? w.scoresNeedStandards : w.scoresNeed),
  );

  // ---------- one lift over time ----------
  let shownLift = BIG_THREE.find(id => history(data, id).length >= 2) || 'squat';
  const chartArt = h('div', { class: 'chart-art' });
  function drawChart() {
    const points = history(data, shownLift).map(p => ({ date: p.date, value: fromLb(p.value, unit) }));
    if (points.length >= 2) chartArt.innerHTML = chart(points, unit, { chartLabel: `${w.names[shownLift]}: ${w.chartLabel}` }, 'big');
    else chartArt.replaceChildren(h('p', { class: 'hand chart-empty' }, w.chartEmpty));
  }
  const liftChips = BIG_THREE.map(id => {
    const chip = h('button', {
      class: 'chip',
      type: 'button',
      'aria-pressed': String(id === shownLift),
      onClick() {
        shownLift = id;
        for (const c of liftChips) c.setAttribute('aria-pressed', String(c === chip));
        drawChart();
      },
    }, w.names[id]);
    return chip;
  });
  drawChart();

  const month = new Date().toLocaleDateString('en-US', { month: 'long' });
  return [
    framedSketch('sketch-back-double-biceps.webp', w.figure),
    h('div', { class: 'head-block beside-fig' },
      h('p', { class: 'kicker' }, `${w.chartNo} · ${month}`),
      h('h1', { class: 'heading' }, w.bigThree),
    ),
    // asked once; after that it lives with the settings under More
    !sex && h('div', { class: 'row standards-row' },
      h('span', { class: 'label' }, w.standardsFor),
      h('div', { class: 'chips' }, sexButtons),
    ),
    BIG_THREE.every(id => !best[id].max) && h('p', { class: 'quiet empty-note' }, w.liftsEmpty),
    h('div', { class: 'b3' }, BIG_THREE.map(liftRow)),
    banner,
    h('div', { class: 'wrap' },
      h('a', { class: 'btn btn-line btn-small', href: '#calc' }, w.calcButton),
      h('a', { class: 'btn btn-line btn-small', href: '#meet' }, words.meet.button, meetIn >= 0 && ` · ${meetIn ? count(meetIn, words.meet.buttonDays) : words.meet.isToday}`),
    ),
    h('section', { class: 'stats-part' },
      h('h2', { class: 'part-title' }, w.chartLabel),
      h('div', { class: 'chart panel' }, chartArt, h('div', { class: 'chips' }, liftChips)),
    ),
  ];
}

// ---------- Body ----------
function bodyPart(ctx) {
  const { words, store, sound, toast } = ctx;
  const w = words.stats;
  const data = store.get();
  const unit = unitOf(data);
  const unitTag = () => h('span', { class: 'total-unit' }, ` ${unit}`);
  const monthAgo = aMonthAgo();

  const list = weighins(data);
  const latest = list[list.length - 1];
  const before = [...list].reverse().find(x => x.date <= monthAgo) || list[0];
  const change = latest && before && before !== latest ? num(latest.w) - num(before.w) : null;
  const weighBox = h('input', {
    class: 'write-in weigh-in',
    type: 'text',
    inputmode: 'decimal',
    autocomplete: 'off',
    placeholder: unit,
    'aria-label': w.bodyLabel,
    enterkeyhint: 'done',
    onKeydown(e) { if (e.key === 'Enter') weighIn(); },
  });
  function weighIn() {
    const value = num(weighBox.value.replace(',', '.'));
    const lb = toLbFrom(value, unit);
    if (!(lb > 40 && lb < 1000)) { sound.play('tap'); toast(w.weighNeed); weighBox.focus(); return; }
    let fresh = [];
    store.update(d => {
      const today = dateKey();
      d.weighins = (d.weighins || []).filter(x => x.date !== today);
      d.weighins.push({ date: today, w: Math.round(lb * 10) / 10 });
      fresh = collect(d);
    });
    sound.play('pencil');
    if (fresh.length) {
      ctx.state.newStickers = [...(ctx.state.newStickers || []), ...fresh];
      sound.play('stamp');
      toast(`${w.newSticker} ${fresh.map(id => findSticker(id).name).join(', ')}`);
    } else {
      toast(w.weighSaved);
    }
    ctx.refresh();
  }
  const bodyChart = list.length >= 2 ? h('div', { class: 'chart-art' }) : null;
  if (bodyChart) bodyChart.innerHTML = chart(list.map(x => ({ date: x.date, value: fromLb(x.w, unit) })), unit, { chartLabel: w.bodyChart }, 'bw');
  const recent = [...list].reverse().slice(0, 4).map(x => h('div', { class: 'compare-row' },
    h('span', { class: 'compare-name' }, niceDate(x.date)),
    h('span', { class: 'compare-best' }, `${show(x.w, unit)} ${unit}`),
    twoTap(h('button', { class: 'lift-remove', type: 'button' }, w.remove), w.removeConfirm, () => {
      store.update(d => { d.weighins = d.weighins.filter(y => !(y.date === x.date && y.w === x.w)); });
      ctx.refresh();
    }),
  ));

  // ---------- the tape measure ----------
  const len = lengthUnit(unit);
  const hasAny = id => measured(data, id).length > 0;
  let site = ctx.state.tapeSite || '';      // the place whose box is open
  let every = !!ctx.state.tapeAll;          // every place, or the ones you use
  const tapeArea = h('div', { class: 'tape-area' });
  const tapeBox = h('input', {
    class: 'write-in weigh-in tape-in',
    type: 'text',
    inputmode: 'decimal',
    autocomplete: 'off',
    placeholder: len,
    enterkeyhint: 'done',
    onKeydown(e) { if (e.key === 'Enter') measureIt(); },
  });
  function measureIt() {
    const inches = toInFrom(num(tapeBox.value.replace(',', '.')), unit);
    if (!(inches > 3 && inches < 90)) { sound.play('tap'); toast(w.tapeNeed); tapeBox.focus(); return; }
    store.update(d => addMeasure(d, site, inches, dateKey()));
    sound.play('pencil');
    toast(w.tapeSaved);
    ctx.state.tapeSite = site;
    ctx.refresh();
  }
  // One line for each place: what it measured last. Tap it to write a new one.
  const tapeRows = h('div', { class: 'tape-rows' });
  function drawRows() {
    const used = MEASURES.filter(m => hasAny(m.id));
    const usual = used.length ? used : MEASURES.filter(m => ['arms', 'chest', 'waist'].includes(m.id));
    const shown = every ? MEASURES : MEASURES.filter(m => usual.includes(m) || m.id === site);
    tapeRows.replaceChildren(...shown.flatMap(m => {
      const last = latestOf(data, m.id);
      const open = m.id === site;
      return [h('button', {
        class: 'tape-row', type: 'button', 'data-site': m.id, 'aria-expanded': String(open),
        onClick() { site = ctx.state.tapeSite = open ? '' : m.id; drawRows(); },
      },
        h('span', { class: 'label' }, m.name),
        h('span', { class: 'hand' }, last ? `${showLength(last.in, unit)} ${len}` : w.tapeMeasure),
      ), open && tapeArea].filter(Boolean);
    }), ...(shown.length < MEASURES.length || every ? [h('button', {
      class: 'link-btn tape-all', type: 'button', onClick() { every = ctx.state.tapeAll = !every; drawRows(); },
    }, every ? w.tapeFewer : w.tapeMore)] : []));
    if (site) drawTape();
  }
  function drawTape() {
    const m = MEASURES.find(x => x.id === site);
    const list = measured(data, site);
    const last = latestOf(data, site);
    tapeBox.setAttribute('aria-label', `${m.name} (${len})`);
    const chartBox = h('div', { class: 'chart-art' });
    if (list.length >= 2) {
      const pts = list.map(x => ({ date: x.date, value: fromIn(x.in, unit) }));
      chartBox.innerHTML = chart(pts, len, { chartLabel: `${m.name} ${w.tapeChart}`, minSpan: unit === 'kg' ? 5 : 2, step: unit === 'kg' ? 1 : 0.5, ring: false }, 'tape');
    }
    const ch = last && last.change;
    tapeArea.replaceChildren(...[
      h('p', { class: 'quiet tape-how' }, m.how),
      ch ? h('p', { class: 'hand tape-change' }, `${ch > 0 ? '+' : '−'}${showLength(Math.abs(ch), unit)} ${len} ${w.tapeSince}`) : null,
      h('div', { class: 'weigh-row' }, tapeBox, h('button', { class: 'btn btn-small', type: 'button', 'data-sound': 'none', onClick: measureIt }, w.tapeWrite)),
      list.length >= 2 ? chartBox : list.length === 1 ? h('p', { class: 'quiet' }, w.tapeChartEmpty) : null,
      list.length > 0 && h('div', { class: 'compare' }, [...list].reverse().slice(0, 4).map(x => h('div', { class: 'compare-row' },
        h('span', { class: 'compare-name' }, niceDate(x.date)),
        h('span', { class: 'compare-best' }, `${showLength(x.in, unit)} ${len}`),
        twoTap(h('button', { class: 'lift-remove', type: 'button' }, w.remove), w.removeConfirm, () => {
          store.update(d => { d.measures = d.measures.filter(y => !(y.site === x.site && y.date === x.date)); });
          ctx.state.tapeSite = site;
          ctx.refresh();
        }),
      ))),
    ].filter(Boolean));
  }
  drawRows();

  // ---------- progress photos (kept on this phone only) ----------
  const shelf = h('div', { class: 'photo-shelf' });
  const photosButton = h('button', {
    class: 'btn btn-line photos-open', type: 'button', 'aria-expanded': String(!!ctx.state.photosOpen),
    onClick() {
      photosBox.hidden = !photosBox.hidden;
      ctx.state.photosOpen = !photosBox.hidden;
      photosButton.setAttribute('aria-expanded', String(!photosBox.hidden));
      drawShelf();
    },
  }, w.photosLabel);
  const urls = [];
  const keepUrl = u => { urls.push(u); return u; };
  const picker = h('input', {
    class: 'photo-pick',
    type: 'file',
    accept: 'image/*',
    onChange: async () => {
      const file = picker.files && picker.files[0];
      picker.value = '';
      if (!file) return;
      try {
        await addPhoto(file);
        sound.play('pencil');
        toast(w.photosSaved);
      } catch {
        sound.play('tap');
        toast(w.photosFailed);
      }
      drawShelf();
    },
  });
  async function drawShelf() {
    let list = [];
    try { list = await listPhotos(); } catch { list = []; }
    photosButton.textContent = list.length ? `${w.photosLabel} · ${list.length}` : w.photosLabel;
    if (photosBox.hidden) return;             // nothing is read off the phone until the album is open
    if (!list.length) { shelf.replaceChildren(h('p', { class: 'hand' }, w.photosNone)); return; }
    const tiles = await Promise.all([...list].reverse().map(async p => {
      const src = keepUrl(await photoUrl(p.id));
      return h('button', { class: 'photo-tile', type: 'button', 'data-id': p.id, 'aria-label': `${w.photosOpen} ${niceDate(p.date)}`, onClick: e => view(p, list, e.currentTarget) },
        inkIn(h('img', { src, alt: '', loading: 'lazy' }), null),
        h('span', { class: 'photo-date' }, niceDate(p.date)));
    }));
    shelf.replaceChildren(...tiles);
  }
  // One photo, big, with the first one beside it if asked.
  async function view(p, list, tile) {
    const first = list[0];
    const src = keepUrl(await photoUrl(p.id));
    const firstSrc = first && first.id !== p.id ? keepUrl(await photoUrl(first.id)) : '';
    let side = false;
    const pics = h('div', { class: 'photo-pics' });
    const draw = () => {
      pics.classList.toggle('is-pair', side);
      pics.replaceChildren(...[
        ...(side ? [h('figure', null, h('img', { src: firstSrc, alt: '' }), h('figcaption', null, `${w.photosFirst} · ${niceDate(first.date)}`))] : []),
        h('figure', null, h('img', { src, alt: '' }), h('figcaption', null, niceDate(p.date))),
      ]);
      if (compare) compare.textContent = side ? w.photosAlone : w.photosCompare;
    };
    const compare = firstSrc ? h('button', { class: 'btn btn-line btn-small', type: 'button', onClick() { side = !side; draw(); } }) : null;
    let shrink = () => Promise.resolve();
    const close = async () => { window.removeEventListener('hashchange', close); await shrink(); box.remove(); };
    window.addEventListener('hashchange', close);
    const box = h('div', { class: 'photo-view', role: 'dialog', 'aria-modal': 'true' },
      pics,
      h('div', { class: 'photo-actions' },
        compare,
        twoTap(h('button', { class: 'lift-remove', type: 'button' }, w.remove), w.removeConfirm, async () => {
          await removePhoto(p.id);
          close();
          drawShelf();
        }),
        h('button', { class: 'btn btn-small', type: 'button', onClick: close }, w.photosClose),
      ));
    draw();
    document.body.append(box);
    shrink = growFrom(tile, pics, box);
  }
  const photosBox = h('div', { class: 'panel photos', hidden: !ctx.state.photosOpen },
    h('p', { class: 'quiet' }, w.photosNote),
    h('label', { class: 'btn btn-line btn-small photo-add' }, w.photosAdd, picker),
    shelf,
  );
  drawShelf();

  return [
    h('div', { class: 'head-block is-tight' },
      h('p', { class: 'kicker' }, w.bodyLabel),
      h('h1', { class: 'heading' }, latest ? [show(latest.w, unit), unitTag()] : w.bodyNone),
      change ? h('p', { class: 'hand' }, `${change > 0 ? '+' : '−'}${show(Math.abs(change), unit)} ${unit} ${w.inDays}`) : null,
    ),
    h('div', { class: 'weigh-row' },
      weighBox,
      h('button', { class: 'btn btn-small', type: 'button', 'data-sound': 'none', onClick: weighIn }, w.weighIn),
    ),
    h('div', { class: 'panel tape' }, tapeRows),
    photosButton,
    photosBox,
    list.length > 0 && h('section', { class: 'stats-part' },
      h('h2', { class: 'part-title' }, w.bodyChart),
      h('div', { class: 'panel' }, bodyChart, h('div', { class: 'compare' }, recent)),
    ),
  ];
}

// ---------- Calendar ----------
function calendarPart(ctx) {
  const { words, store } = ctx;
  const w = words.stats;
  const data = store.get();
  const calBox = h('div', { class: 'cal-box' });
  let month = ctx.state.calendarMonth || new Date(new Date().getFullYear(), new Date().getMonth(), 1);
  function drawCalendar() {
    const first = new Date(month.getFullYear(), month.getMonth(), 1);
    const days = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
    const lead = (first.getDay() + 6) % 7;
    const todayKey = dateKey();
    const cells = [];
    for (let i = 0; i < lead; i++) cells.push(h('span', { class: 'cal-day is-blank' }));
    for (let d = 1; d <= days; d++) {
      const key = dateKey(new Date(month.getFullYear(), month.getMonth(), d));
      const pages = data.pages.filter(p => p.date === key);
      const cardio = pages.flatMap(p => p.cardio || []);
      const marks = [
        pages.some(p => p.lifts.length) && mark('lift'),
        cardio.some(c => findCardio(c.kindId).boxing) && mark('box'),
        cardio.some(c => !findCardio(c.kindId).boxing) && mark('cardio'),
      ].filter(Boolean);
      const cls = `cal-day${key === todayKey ? ' is-today' : ''}${pages.length ? ' has-page' : ''}`;
      const inside = [h('span', { class: 'cal-n' }, String(d)), h('span', { class: 'cal-marks' }, marks)];
      cells.push(pages.length
        ? h('button', {
          class: cls,
          type: 'button',
          'aria-label': `${niceDate(key)}: ${pages.map(p => p.title).join(', ')}`,
          onClick() { ctx.state.openPage = pages[pages.length - 1].id; ctx.state.fixing = false; ctx.go('page'); },
        }, inside)
        : h('span', { class: cls }, inside));
    }
    const shift = n => {
      month = new Date(month.getFullYear(), month.getMonth() + n, 1);
      ctx.state.calendarMonth = month;
      drawCalendar();
    };
    const trained = new Set(data.pages.filter(p => p.date.startsWith(dateKey(first).slice(0, 7))).map(p => p.date)).size;
    calBox.replaceChildren(
      h('div', { class: 'cal-head' },
        h('h1', { class: 'heading cal-month' }, first.toLocaleDateString('en-US', { month: 'long' }), h('span', { class: 'cal-year' }, ` ${first.getFullYear()}`)),
        h('button', { class: 'cal-arrow', type: 'button', 'aria-label': w.prevMonth, onClick: () => shift(-1) }, '‹'),
        h('button', { class: 'cal-arrow', type: 'button', 'aria-label': w.nextMonth, onClick: () => shift(1) }, '›'),
      ),
      h('p', { class: 'hand cal-count' }, count(trained, [words.notebook.week.day, words.notebook.week.days])),
      h('div', { class: 'cal-grid' },
        ['M', 'T', 'W', 'T', 'F', 'S', 'S'].map(d => h('span', { class: 'cal-name' }, d)),
        cells,
      ),
    );
  }
  drawCalendar();

  return [h('p', { class: 'kicker' }, w.calendarLabel), calBox, weekKey(words.notebook.week)];
}

// ---------- Records ----------
function recordsPart(ctx) {
  const w = ctx.words.stats;
  const data = ctx.store.get();
  const records = [];
  for (const page of data.pages) {
    for (const r of (page.summary && page.summary.records) || []) records.push({ ...r, date: page.date, id: page.id });
  }
  records.reverse();

  return [
    h('div', { class: 'head-block is-tight' },
      h('p', { class: 'kicker' }, w.recordsKicker),
      h('h1', { class: 'heading' }, w.recordsLabel),
    ),
    records.length
      ? h('div', { class: 'compare' }, records.slice(0, 40).map(r => h('button', {
        class: 'compare-row record-row',
        type: 'button',
        onClick() { ctx.state.openPage = r.id; ctx.state.fixing = false; ctx.go('page'); },
      },
        h('span', { class: 'compare-name' }, art('ribbon-record.png', 'record-ribbon', 240, 326), r.name),
        h('span', { class: 'compare-best' }, `${r.now} ${r.unit || 'lb'}`),
        h('span', { class: 'compare-change hand' }, `${niceDate(r.date)} · ${w.was} ${r.was}`),
      )))
      : h('p', { class: 'hand' }, w.recordsNone),
  ];
}
