// Progress: the Big Three with their levels, the total with Wilks and DOTS,
// a chart of each lift, bodyweight, the tape measure, the training calendar,
// and records.
// Everything is worked out in pounds and shown in the unit picked under More.

import { h, put, art, count, twoTap } from '../ui.js';
import { chart } from '../chart.js';
import { mark } from '../week.js';
import { levelStrip } from '../levels.js';
import { collect, findSticker } from '../awards.js';
import { dateKey, daysUntil, niceDate, findCardio, num, tidy } from '../log.js';
import { BIG_THREE, bests, history, weighins, bodyweight, scores, level, monthChange } from '../strength.js';
import { unitOf, fromLb, toLbFrom, show } from '../units.js';
import { addPhoto, listPhotos, photoUrl, removePhoto } from '../photos.js';
import { growFrom, inkIn } from '../feel.js';
import { MEASURES, lengthUnit, fromIn, toInFrom, showLength, measured, latestOf, addMeasure } from '../measures.js';

export function render(el, ctx) {
  const { words, store, sound, toast } = ctx;
  const w = words.stats;
  const data = store.get();
  const unit = unitOf(data);
  const bw = bodyweight(data);
  const sex = data.settings.sex;
  const meetIn = data.meet ? daysUntil(data.meet.date) : -1;
  const unitTag = () => h('span', { class: 'total-unit' }, ` ${unit}`);
  const monthAgo = dateKey(new Date(Date.now() - 30 * 86400000));

  // ---------- the Big Three ----------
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
        h('span', { class: 'b3-name' }, w.names[id]),
        b.max
          ? h('span', { class: `b3-change${change > 0 ? ' up' : ''}` },
            change > 0 ? `▲ +${show(Math.round(change), unit)} ${unit} ${w.thisMonth}` : w.steady)
          : h('span', { class: 'b3-change' }, w.notYet),
        b.max ? h('span', { class: 'b3-source' }, b.isTested ? w.tested : w.estimated) : null,
      ),
      record && art('ribbon-record.png', 'b3-ribbon', 240, 326),
      b.max
        ? h('span', { class: 'b3-level' }, lv ? levelStrip(lv, w, unit) : h('span', { class: 'quiet' }, sex ? w.needBody : w.needSex))
        : null,
    );
  };

  const total = BIG_THREE.reduce((sum, id) => sum + best[id].top, 0);
  const sc = scores(total, bw, sex);
  const banner = h('div', { class: 'b3-total' },
    h('span', { class: 'b3-total-label' }, w.totalLabel),
    h('span', { class: 'b3-total-n' }, show(total, unit), h('span', { class: 'total-unit' }, ` ${unit}`)),
    h('span', { class: 'b3-scores' }, sc ? `${w.wilks} ${sc.wilks} · ${w.dots} ${sc.dots}` : bw > 0 ? w.scoresNeedStandards : w.scoresNeed),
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

  // ---------- bodyweight ----------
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
    twoTap(h('button', { class: 'lift-remove', type: 'button', style: 'grid-column:1 / -1;justify-self:start' }, w.remove), w.removeConfirm, () => {
      store.update(d => { d.weighins = d.weighins.filter(y => !(y.date === x.date && y.w === x.w)); });
      ctx.refresh();
    }),
  ));

  // ---------- the tape measure ----------
  const len = lengthUnit(unit);
  const hasAny = id => measured(data, id).length > 0;
  let site = ctx.state.tapeSite || (MEASURES.find(m => hasAny(m.id)) || MEASURES.find(m => m.id === 'arms') || MEASURES[0]).id;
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
  const siteChips = MEASURES.map(m => {
    const last = latestOf(data, m.id);
    return h('button', {
      class: 'chip tape-chip',
      type: 'button',
      'data-site': m.id,
      'aria-pressed': String(m.id === site),
      onClick() {
        site = m.id;
        ctx.state.tapeSite = site;
        for (const c of siteChips) c.setAttribute('aria-pressed', String(c.dataset.site === site));
        drawTape();
      },
    }, m.name, last && h('span', { class: 'tape-chip-n' }, ` ${showLength(last.in, unit)}`));
  });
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
      last
        ? h('div', { class: 'row' },
          h('p', { class: 'big-n' }, showLength(last.in, unit), h('span', { class: 'total-unit' }, ` ${len}`)),
          ch ? h('p', { class: 'hand tape-change' }, `${ch > 0 ? '+' : '−'}${showLength(Math.abs(ch), unit)} ${len} ${w.tapeSince}`) : null)
        : h('p', { class: 'hand' }, w.tapeNone),
      h('div', { class: 'weigh-row' }, tapeBox, h('button', { class: 'btn btn-small', type: 'button', 'data-sound': 'none', onClick: measureIt }, w.tapeWrite)),
      list.length >= 2 ? chartBox : list.length === 1 ? h('p', { class: 'quiet' }, w.tapeChartEmpty) : null,
      list.length > 0 && h('div', { class: 'compare' }, [...list].reverse().slice(0, 4).map(x => h('div', { class: 'compare-row' },
        h('span', { class: 'compare-name' }, niceDate(x.date)),
        h('span', { class: 'compare-best' }, `${showLength(x.in, unit)} ${len}`),
        twoTap(h('button', { class: 'lift-remove', type: 'button', style: 'grid-column:1 / -1;justify-self:start' }, w.remove), w.removeConfirm, () => {
          store.update(d => { d.measures = d.measures.filter(y => !(y.site === x.site && y.date === x.date)); });
          ctx.state.tapeSite = site;
          ctx.refresh();
        }),
      ))),
    ].filter(Boolean));
  }
  drawTape();

  // ---------- progress photos (kept on this phone only) ----------
  const shelf = h('div', { class: 'photo-shelf' });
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
  drawShelf();

  // ---------- the training calendar ----------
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
        h('button', { class: 'cal-arrow', type: 'button', 'aria-label': w.prevMonth, onClick: () => shift(-1) }, '‹'),
        h('span', { class: 'cal-month' }, first.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })),
        h('button', { class: 'cal-arrow', type: 'button', 'aria-label': w.nextMonth, onClick: () => shift(1) }, '›'),
      ),
      h('div', { class: 'cal-grid' },
        ['M', 'T', 'W', 'T', 'F', 'S', 'S'].map(d => h('span', { class: 'cal-name' }, d)),
        cells,
      ),
      h('p', { class: 'hand cal-count' }, `${trained} ${trained === 1 ? words.notebook.week.day : words.notebook.week.days}`),
    );
  }
  drawCalendar();

  // ---------- records and ribbons ----------
  const records = [];
  for (const page of data.pages) {
    for (const r of (page.summary && page.summary.records) || []) records.push({ ...r, date: page.date, id: page.id });
  }
  records.reverse();

  const monthName = new Date().toLocaleDateString('en-US', { month: 'long' });

  put(el,
    h('div', { class: 'b3-head' },
      h('div', { class: 'b3-title' },
        h('p', { class: 'kicker' }, `${w.chartNo} · ${monthName}`),
        h('h1', { class: 'b3-heading' }, w.bigThree),
        h('p', { class: 'b3-sub' }, w.bigNote),
      ),
      h('figure', { class: 'b3-fig' },
        h('span', { class: 'b3-frame' }, art('sketch-back-double-biceps.webp', '', 550, 720)),
        h('figcaption', null, w.figure),
      ),
    ),
    h('div', { class: 'row standards-row' },
      h('span', { class: 'label' }, w.standardsFor),
      h('div', { class: 'chips' }, sexButtons),
    ),
    h('div', { class: 'b3' }, BIG_THREE.map(liftRow)),
    banner,
    h('p', { class: 'quiet' }, w.tapToLog),
    h('div', { class: 'wrap' },
      h('a', { class: 'btn btn-line btn-small', href: '#calc' }, w.calcButton),
      h('a', { class: 'btn btn-line btn-small', href: '#meet' }, words.meet.button, meetIn >= 0 && ` · ${meetIn ? count(meetIn, words.meet.buttonDays) : words.meet.isToday}`),
    ),

    h('section', { class: 'stats-part' },
      h('h2', { class: 'part-title' }, w.chartLabel),
      h('div', { class: 'chart panel' }, chartArt, h('div', { class: 'chips' }, liftChips)),
    ),

    h('section', { class: 'stats-part' },
      h('h2', { class: 'part-title' }, w.bodyLabel),
      h('div', { class: 'panel' },
        latest
          ? h('div', { class: 'row' },
            h('p', { class: 'big-n' }, show(latest.w, unit), unitTag()),
            change != null && h('p', { class: `hand ${change < 0 ? 'down-weight' : 'up-weight'}` }, `${change > 0 ? '+' : change < 0 ? '−' : ''}${show(Math.abs(change), unit)} ${unit} ${w.inDays}`),
          )
          : h('p', { class: 'hand' }, w.bodyNone),
        h('div', { class: 'weigh-row' },
          weighBox,
          h('button', { class: 'btn btn-small', type: 'button', 'data-sound': 'none', onClick: weighIn }, w.weighIn),
        ),
        bodyChart,
        recent.length > 0 && h('div', { class: 'compare' }, recent),
      ),
    ),

    h('section', { class: 'stats-part tape' },
      h('h2', { class: 'part-title' }, w.tapeLabel),
      h('div', { class: 'panel' },
        h('p', { class: 'quiet' }, w.tapeNote),
        h('div', { class: 'chips tape-chips' }, siteChips),
        tapeArea,
      ),
    ),

    h('section', { class: 'stats-part photos' },
      h('h2', { class: 'part-title' }, w.photosLabel),
      h('div', { class: 'panel' },
        h('p', { class: 'quiet' }, w.photosNote),
        h('label', { class: 'btn btn-line btn-small photo-add' }, w.photosAdd, picker),
        shelf,
      ),
    ),

    h('section', { class: 'stats-part' },
      h('h2', { class: 'part-title' }, w.calendarLabel),
      h('div', { class: 'panel' }, calBox),
    ),

    h('section', { class: 'stats-part' },
      h('h2', { class: 'part-title' }, w.recordsLabel),
      records.length
        ? h('div', { class: 'compare' }, records.slice(0, 12).map(r => h('button', {
          class: 'compare-row record-row',
          type: 'button',
          onClick() { ctx.state.openPage = r.id; ctx.state.fixing = false; ctx.go('page'); },
        },
          h('span', { class: 'compare-name' }, art('ribbon-record.png', 'record-ribbon', 240, 326), r.name),
          h('span', { class: 'compare-best' }, `${r.now} ${r.unit || 'lb'}`),
          h('span', { class: 'compare-change hand' }, `${niceDate(r.date)} · ${w.was} ${r.was}`),
        )))
        : h('p', { class: 'hand', style: 'font-size:18px' }, w.recordsNone),
    ),
  );
}
