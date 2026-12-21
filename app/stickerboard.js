// The back cover of the notebook: a piece of the cover's own board with your
// stickers on it, to drag wherever you like. It lies at the top of the sticker
// book (app/pages/stickers.js). A sticker earned since you last looked is
// slapped on when it opens.
//   stickerBoard(ctx) gives { el, refresh }

import { tilter } from './feel.js';
import { h, sticker } from './ui.js';
import { onCover } from './awards.js';

// Where a sticker goes before anyone has moved it: how far across and how far
// down the board its middle sits. The first four are the ones that come with it.
const SPOTS = [
  [.21, .17], [.73, .21], [.30, .50], [.77, .56], [.50, .80], [.19, .80], [.82, .84], [.50, .32],
  [.12, .36], [.90, .38], [.55, .60], [.34, .92], [.66, .94], [.47, .10], [.10, .62], [.92, .70],
];
const SIZE = .82;     // they are a little smaller here than they were on the front

export function stickerBoard(ctx) {
  const { words, store, sound, toast } = ctx;
  const layer = h('div', { class: 'sticker-layer' });
  const el = h('div', { class: 'back-cover', role: 'group', 'aria-label': words.stickers.boardLabel }, layer);
  let shown = [], topZ = 1;

  function arrange() {
    const W = layer.clientWidth, H = layer.clientHeight;
    if (!W) return;
    const saved = store.get().stickers;
    let spot = 0;
    for (const { def, node } of shown) {
      const width = def.size * SIZE * W;
      node.style.width = `${width}px`;
      const tall = node.offsetHeight || width;
      const own = saved[def.id];
      let x, y;
      if (own && typeof own.x === 'number') { x = own.x * W; y = own.y * H; }
      else {
        const [a, b] = SPOTS[spot % SPOTS.length], again = Math.floor(spot / SPOTS.length) * 14;
        x = a * W - width / 2 + again; y = b * H - tall / 2 + again; spot += 1;
      }
      node.style.left = `${Math.min(Math.max(x, 0), W - width)}px`;
      node.style.top = `${Math.min(Math.max(y, 0), Math.max(0, H - tall))}px`;
      node.style.setProperty('--turn', `${def.turn}deg`);
    }
  }

  // Dragging: press, move, let go. A press without a move is a tap.
  function makeMovable({ def, node }) {
    let grip = null;
    const lean = tilter(node);
    node.addEventListener('pointerdown', e => {
      if (e.button) return;
      node.setPointerCapture(e.pointerId);
      grip = { x: e.clientX, y: e.clientY, left: node.offsetLeft, top: node.offsetTop, moved: false };
      node.style.zIndex = String(topZ++); // on top while held, and after
    });
    node.addEventListener('pointermove', e => {
      if (!grip) return;
      const dx = e.clientX - grip.x, dy = e.clientY - grip.y;
      if (!grip.moved && Math.hypot(dx, dy) < 6) return;
      grip.moved = true;
      node.classList.add('is-held');
      const x = Math.min(Math.max(grip.left + dx, 0), layer.clientWidth - node.offsetWidth);
      const y = Math.min(Math.max(grip.top + dy, 0), layer.clientHeight - node.offsetHeight);
      // Slide it as its own layer while held (no repainting, so phones leave
      // no smears behind); its real position is set once it is let go.
      lean.move(e.clientX, e.clientY, e.timeStamp);
      grip.x2 = x;
      grip.y2 = y;
      node.style.translate = `${x - grip.left}px ${y - grip.top}px`;
    });
    const drop = () => {
      if (!grip) return;
      const moved = grip.moved;
      if (moved) {
        node.style.left = `${grip.x2}px`;
        node.style.top = `${grip.y2}px`;
      }
      node.style.translate = '';
      lean.drop();
      grip = null;
      node.classList.remove('is-held');
      if (moved) {
        const top = Math.max(0, ...Object.values(store.get().stickers).map(s => s.z || 0)) + 1;
        store.update(d => {
          d.stickers[def.id] = { ...d.stickers[def.id], x: node.offsetLeft / layer.clientWidth, y: node.offsetTop / layer.clientHeight, z: top };
        });
      } else {
        node.classList.remove('is-wiggling');
        void node.offsetWidth;
        node.classList.add('is-wiggling');
        toast(def.name);
      }
      sound.play('tap');
    };
    node.addEventListener('pointerup', drop);
    node.addEventListener('pointercancel', drop);
  }

  // Puts out whatever belongs on it: again after one is peeled off or stuck back on.
  function refresh() {
    const saved = store.get().stickers;
    shown = onCover(store.get()).map(def => {
      const node = sticker(def.art, '', null, null);
      node.setAttribute('role', 'img');
      node.setAttribute('aria-label', `${def.name} sticker`);
      return { def, node };
    });
    // Stack them in the order they were last touched.
    shown.sort((a, b) => ((saved[a.def.id] || {}).z || 0) - ((saved[b.def.id] || {}).z || 0));
    topZ = 1;
    for (const s of shown) s.node.style.zIndex = String(topZ++);
    layer.replaceChildren(...shown.map(s => s.node));
    shown.forEach(makeMovable);
    // Art that has not loaded yet has no height, so they are set out again when it arrives.
    for (const { node } of shown) {
      const img = node.querySelector('img');
      if (!img.naturalWidth) img.addEventListener('load', arrange, { once: true });
    }
    arrange();
  }
  refresh();

  const fresh = ctx.state.newStickers || [];
  ctx.state.newStickers = [];
  const news = shown.filter(s => fresh.includes(s.def.id));
  if (news.length) {
    for (const s of news) s.node.style.visibility = 'hidden';
    setTimeout(() => {
      for (const s of news) {
        s.node.style.visibility = '';
        s.node.classList.add('is-slapped');
      }
      sound.play('stamp');
    }, 420);
  }
  new ResizeObserver(arrange).observe(layer);
  return { el, refresh };
}
