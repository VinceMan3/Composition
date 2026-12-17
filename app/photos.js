// Progress photos, kept on this device only (in the browser's IndexedDB, which
// holds pictures far better than the main save). They are not in backups.
//
//   addPhoto(file)   shrinks a picked picture and keeps it, dated today
//   listPhotos()     [{ id, date }], oldest first
//   photoUrl(id)     a short-lived address for showing one
//   removePhoto(id)

import { dateKey } from './log.js';

const DB = 'composition.photos';
const STORE = 'photos';
const LONG_SIDE = 1400; // pixels; plenty for a phone, small enough to keep many

function open() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE, { keyPath: 'id' });
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

function run(mode, work) {
  return open().then(db => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, mode);
    const out = work(tx.objectStore(STORE));
    tx.oncomplete = () => { db.close(); resolve(out && 'result' in out ? out.result : out); };
    tx.onerror = () => { db.close(); reject(tx.error); };
  }));
}

// Shrink to a JPEG no longer than LONG_SIDE on its long side.
async function shrink(file) {
  const bmp = await createImageBitmap(file);
  const scale = Math.min(1, LONG_SIDE / Math.max(bmp.width, bmp.height));
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(bmp.width * scale);
  canvas.height = Math.round(bmp.height * scale);
  canvas.getContext('2d').drawImage(bmp, 0, 0, canvas.width, canvas.height);
  bmp.close && bmp.close();
  return new Promise(resolve => canvas.toBlob(resolve, 'image/jpeg', 0.82));
}

export async function addPhoto(file, date = dateKey()) {
  const blob = await shrink(file);
  const id = `${date}-${Date.now().toString(36)}`;
  await run('readwrite', s => s.put({ id, date, blob }));
  return id;
}

export async function listPhotos() {
  const all = await run('readonly', s => s.getAll());
  return (all || []).map(({ id, date }) => ({ id, date })).sort((a, b) => (a.id < b.id ? -1 : 1));
}

export async function photoUrl(id) {
  const rec = await run('readonly', s => s.get(id));
  return rec ? URL.createObjectURL(rec.blob) : '';
}

export function removePhoto(id) {
  return run('readwrite', s => s.delete(id));
}
