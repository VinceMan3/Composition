// Keeps a copy of the app on the phone so it opens and works with no signal.
//
// Every file is answered from the saved copy straight away (fast, and fine
// offline). Once the app is open, the whole app is checked for a newer version in the
// background, and it goes in all together or not at all, for the next launch. (File by
// file, a launch in between would get half of the old app and half of the new one.)
//
// The page tells this worker which files it loaded on the very first visit
// (app/offline.js), so everything is saved after one launch.

const CACHE = 'composition-v20';

// Big files that never change under the same name (the 3D model and three.js):
// once saved they are served from the phone with no fresh copy fetched in the
// background. A new model means a new CACHE name above.
const KEEP = /\/(model\/|app\/figure\/three\.)/;

// Every drawing, saved up front so pages not opened yet still have their
// art offline. A check in the tests fails if a file in art/ is missing here.
const ART = [
  './art/card-abs-blue.webp',
  './art/card-abs.webp',
  './art/card-adductor-longus-blue.webp',
  './art/card-adductor-longus.webp',
  './art/card-adductor-magnus-blue.webp',
  './art/card-adductor-magnus.webp',
  './art/card-biceps-femoris-blue.webp',
  './art/card-biceps-femoris.webp',
  './art/card-biceps-long.webp',
  './art/card-biceps-short.webp',
  './art/card-brachialis.webp',
  './art/card-brachioradialis-blue.webp',
  './art/card-brachioradialis.webp',
  './art/card-chest-lower.webp',
  './art/card-chest-middle.webp',
  './art/card-chest-upper.webp',
  './art/card-external-oblique-blue.webp',
  './art/card-external-oblique.webp',
  './art/card-front-delts.webp',
  './art/card-gastroc-lateral.webp',
  './art/card-gastroc-medial.webp',
  './art/card-glute-max-blue.webp',
  './art/card-glute-max.webp',
  './art/card-glute-med-blue.webp',
  './art/card-glute-med.webp',
  './art/card-gracilis-blue.webp',
  './art/card-gracilis.webp',
  './art/card-hip-flexors-blue.webp',
  './art/card-hip-flexors.webp',
  './art/card-infraspinatus.webp',
  './art/card-lats-blue.webp',
  './art/card-lats.webp',
  './art/card-lower-back-blue.webp',
  './art/card-lower-back.webp',
  './art/card-pectineus-blue.webp',
  './art/card-pectineus.webp',
  './art/card-rear-delts.webp',
  './art/card-rectus-femoris-blue.webp',
  './art/card-rectus-femoris.webp',
  './art/card-rhomboids.webp',
  './art/card-sartorius-blue.webp',
  './art/card-sartorius.webp',
  './art/card-semimembranosus-blue.webp',
  './art/card-semimembranosus.webp',
  './art/card-semitendinosus-blue.webp',
  './art/card-semitendinosus.webp',
  './art/card-serratus.webp',
  './art/card-side-delts.webp',
  './art/card-soleus.webp',
  './art/card-teres-major.webp',
  './art/card-teres-minor.webp',
  './art/card-tfl-blue.webp',
  './art/card-tfl.webp',
  './art/card-tibialis-anterior.webp',
  './art/card-traps-lower.webp',
  './art/card-traps-middle.webp',
  './art/card-traps-upper.webp',
  './art/card-triceps-lateral.webp',
  './art/card-triceps-long.webp',
  './art/card-triceps-medial.webp',
  './art/card-vastus-lateralis-blue.webp',
  './art/card-vastus-lateralis.webp',
  './art/card-vastus-medialis-blue.webp',
  './art/card-vastus-medialis.webp',
  './art/card-wrist-extensors-blue.webp',
  './art/card-wrist-extensors.webp',
  './art/card-wrist-flexors.webp',
  './art/coffee-ring.png',
  './art/cover-wear.webp',
  './art/garage-down-brick-soft.webp',
  './art/garage-down-brick-wide-soft.webp',
  './art/garage-down-brick-wide.webp',
  './art/garage-down-brick.webp',
  './art/garage-down-concrete-soft.webp',
  './art/garage-down-concrete-wide-soft.webp',
  './art/garage-down-concrete-wide.webp',
  './art/garage-down-concrete.webp',
  './art/garage-down-hall-soft.webp',
  './art/garage-down-hall-wide-soft.webp',
  './art/garage-down-hall-wide.webp',
  './art/garage-down-hall.webp',
  './art/garage-down-soft.webp',
  './art/garage-down-tin-soft.webp',
  './art/garage-down-tin-wide-soft.webp',
  './art/garage-down-tin-wide.webp',
  './art/garage-down-tin.webp',
  './art/garage-down-wide-soft.webp',
  './art/garage-down-wide.webp',
  './art/garage-down.webp',
  './art/garage-up-brick-soft.webp',
  './art/garage-up-brick-wide-soft.webp',
  './art/garage-up-brick-wide.webp',
  './art/garage-up-brick.webp',
  './art/garage-up-concrete-soft.webp',
  './art/garage-up-concrete-wide-soft.webp',
  './art/garage-up-concrete-wide.webp',
  './art/garage-up-concrete.webp',
  './art/garage-up-hall-soft.webp',
  './art/garage-up-hall-wide-soft.webp',
  './art/garage-up-hall-wide.webp',
  './art/garage-up-hall.webp',
  './art/garage-up-soft.webp',
  './art/garage-up-tin-soft.webp',
  './art/garage-up-tin-wide-soft.webp',
  './art/garage-up-tin-wide.webp',
  './art/garage-up-tin.webp',
  './art/garage-up-wide-soft.webp',
  './art/garage-up-wide.webp',
  './art/garage-up.webp',
  './art/gym-bag-down.webp',
  './art/gym-bag.webp',
  './art/gym-bar-black-down.webp',
  './art/gym-bar-black.webp',
  './art/gym-bar-chrome-down.webp',
  './art/gym-bar-chrome.webp',
  './art/gym-bar-down.webp',
  './art/gym-bar-gold-down.webp',
  './art/gym-bar-gold.webp',
  './art/gym-bar.webp',
  './art/gym-bells-down.webp',
  './art/gym-bells-gold-down.webp',
  './art/gym-bells-gold.webp',
  './art/gym-bells.webp',
  './art/gym-bench-chrome-down.webp',
  './art/gym-bench-chrome.webp',
  './art/gym-bench-down.webp',
  './art/gym-bench-gold-down.webp',
  './art/gym-bench-gold.webp',
  './art/gym-bench.webp',
  './art/gym-cable-down.webp',
  './art/gym-cable.webp',
  './art/gym-cables-left-down.webp',
  './art/gym-cables-left.webp',
  './art/gym-cables-right-down.webp',
  './art/gym-cables-right.webp',
  './art/gym-cables-wall-down.webp',
  './art/gym-cables-wall.webp',
  './art/gym-calf-down.webp',
  './art/gym-calf.webp',
  './art/gym-calves-chrome-down.webp',
  './art/gym-calves-chrome.webp',
  './art/gym-calves-down.webp',
  './art/gym-calves-gold-down.webp',
  './art/gym-calves-gold.webp',
  './art/gym-calves.webp',
  './art/gym-chalk-down.webp',
  './art/gym-chalk.webp',
  './art/gym-crossover-chrome-down.webp',
  './art/gym-crossover-chrome.webp',
  './art/gym-crossover-down.webp',
  './art/gym-crossover-gold-down.webp',
  './art/gym-crossover-gold.webp',
  './art/gym-crossover.webp',
  './art/gym-cup-chrome-down.webp',
  './art/gym-cup-chrome.webp',
  './art/gym-cup-down.webp',
  './art/gym-cup-gold-down.webp',
  './art/gym-cup-gold.webp',
  './art/gym-cup.webp',
  './art/gym-dips-chrome-down.webp',
  './art/gym-dips-chrome.webp',
  './art/gym-dips-down.webp',
  './art/gym-dips-gold-down.webp',
  './art/gym-dips-gold.webp',
  './art/gym-dips.webp',
  './art/gym-dumbbell-down.webp',
  './art/gym-dumbbell.webp',
  './art/gym-dumbbell2-down.webp',
  './art/gym-dumbbell2.webp',
  './art/gym-floorbar-chrome-down.webp',
  './art/gym-floorbar-chrome.webp',
  './art/gym-floorbar-down.webp',
  './art/gym-floorbar-gold-down.webp',
  './art/gym-floorbar-gold.webp',
  './art/gym-floorbar.webp',
  './art/gym-gloves-down.webp',
  './art/gym-gloves-gold-down.webp',
  './art/gym-gloves-gold.webp',
  './art/gym-gloves-red-down.webp',
  './art/gym-gloves-red.webp',
  './art/gym-gloves.webp',
  './art/gym-handles-down.webp',
  './art/gym-handles-gold-down.webp',
  './art/gym-handles-gold.webp',
  './art/gym-handles.webp',
  './art/gym-iron-left-down.webp',
  './art/gym-iron-left.webp',
  './art/gym-iron-right-down.webp',
  './art/gym-iron-right.webp',
  './art/gym-iron-wall-down.webp',
  './art/gym-iron-wall.webp',
  './art/gym-kettle-chrome-down.webp',
  './art/gym-kettle-chrome.webp',
  './art/gym-kettle-down.webp',
  './art/gym-kettle-gold-down.webp',
  './art/gym-kettle-gold.webp',
  './art/gym-kettle.webp',
  './art/gym-kettle2-down.webp',
  './art/gym-kettle2.webp',
  './art/gym-legcurl-chrome-down.webp',
  './art/gym-legcurl-chrome.webp',
  './art/gym-legcurl-down.webp',
  './art/gym-legcurl-gold-down.webp',
  './art/gym-legcurl-gold.webp',
  './art/gym-legcurl.webp',
  './art/gym-legext-chrome-down.webp',
  './art/gym-legext-chrome.webp',
  './art/gym-legext-down.webp',
  './art/gym-legext-gold-down.webp',
  './art/gym-legext-gold.webp',
  './art/gym-legext.webp',
  './art/gym-legs-left-down.webp',
  './art/gym-legs-left.webp',
  './art/gym-legs-right-down.webp',
  './art/gym-legs-right.webp',
  './art/gym-legs-wall-down.webp',
  './art/gym-legs-wall.webp',
  './art/gym-pecdec-chrome-down.webp',
  './art/gym-pecdec-chrome.webp',
  './art/gym-pecdec-down.webp',
  './art/gym-pecdec-gold-down.webp',
  './art/gym-pecdec-gold.webp',
  './art/gym-pecdec.webp',
  './art/gym-photo-down.webp',
  './art/gym-photo-gold-down.webp',
  './art/gym-photo-gold.webp',
  './art/gym-photo-hung-down.webp',
  './art/gym-photo-hung.webp',
  './art/gym-photo.webp',
  './art/gym-plates-chrome-down.webp',
  './art/gym-plates-chrome.webp',
  './art/gym-plates-down.webp',
  './art/gym-plates-gold-down.webp',
  './art/gym-plates-gold.webp',
  './art/gym-plates.webp',
  './art/gym-platform-left-down.webp',
  './art/gym-platform-left.webp',
  './art/gym-platform-right-down.webp',
  './art/gym-platform-right.webp',
  './art/gym-platform-wall-down.webp',
  './art/gym-platform-wall.webp',
  './art/gym-preacher-down.webp',
  './art/gym-preacher.webp',
  './art/gym-press-down.webp',
  './art/gym-press.webp',
  './art/gym-pulldown-chrome-down.webp',
  './art/gym-pulldown-chrome.webp',
  './art/gym-pulldown-down.webp',
  './art/gym-pulldown-gold-down.webp',
  './art/gym-pulldown-gold.webp',
  './art/gym-pulldown.webp',
  './art/gym-rack-chrome-down.webp',
  './art/gym-rack-chrome.webp',
  './art/gym-rack-down.webp',
  './art/gym-rack-gold-down.webp',
  './art/gym-rack-gold.webp',
  './art/gym-rack-wall-down.webp',
  './art/gym-rack-wall.webp',
  './art/gym-rack.webp',
  './art/gym-rope-down.webp',
  './art/gym-rope-gold-down.webp',
  './art/gym-rope-gold.webp',
  './art/gym-rope.webp',
  './art/gym-row-chrome-down.webp',
  './art/gym-row-chrome.webp',
  './art/gym-row-down.webp',
  './art/gym-row-gold-down.webp',
  './art/gym-row-gold.webp',
  './art/gym-row.webp',
  './art/gym-sled-chrome-down.webp',
  './art/gym-sled-chrome.webp',
  './art/gym-sled-down.webp',
  './art/gym-sled-gold-down.webp',
  './art/gym-sled-gold.webp',
  './art/gym-sled.webp',
  './art/gym-spot-cables-down.webp',
  './art/gym-spot-cables.webp',
  './art/gym-spot-iron-down.webp',
  './art/gym-spot-iron.webp',
  './art/gym-spot-legs-down.webp',
  './art/gym-spot-legs.webp',
  './art/gym-spot-platform-down.webp',
  './art/gym-spot-platform.webp',
  './art/gym-spot-rack-down.webp',
  './art/gym-spot-rack.webp',
  './art/gym-stands-chrome-down.webp',
  './art/gym-stands-chrome.webp',
  './art/gym-stands-down.webp',
  './art/gym-stands-gold-down.webp',
  './art/gym-stands-gold.webp',
  './art/gym-stands.webp',
  './art/gym-tbar-chrome-down.webp',
  './art/gym-tbar-chrome.webp',
  './art/gym-tbar-down.webp',
  './art/gym-tbar-gold-down.webp',
  './art/gym-tbar-gold.webp',
  './art/gym-tbar.webp',
  './art/gym-tree-down.webp',
  './art/gym-tree.webp',
  './art/gym-tree2-down.webp',
  './art/gym-tree2.webp',
  './art/gym-wall-brick-down.webp',
  './art/gym-wall-brick.webp',
  './art/gym-wall-concrete-down.webp',
  './art/gym-wall-concrete.webp',
  './art/gym-wall-hall-down.webp',
  './art/gym-wall-hall.webp',
  './art/gym-wall-planks-down.webp',
  './art/gym-wall-planks.webp',
  './art/gym-wall-tin-down.webp',
  './art/gym-wall-tin.webp',
  './art/him-down.webp',
  './art/him-up.webp',
  './art/icon/icon-180.png',
  './art/icon/icon-192.png',
  './art/icon/icon-512.png',
  './art/ink-stamp.webp',
  './art/muscle-back-ink.webp',
  './art/muscle-back-light.webp',
  './art/muscle-back-map.svg',
  './art/muscle-back-shade.webp',
  './art/muscle-front-ink.webp',
  './art/muscle-front-light.webp',
  './art/muscle-front-map.svg',
  './art/muscle-front-shade.webp',
  './art/pad-front-down.webp',
  './art/pad-front.webp',
  './art/pad-mark-down.webp',
  './art/pad-mark.webp',
  './art/pad-name-down.webp',
  './art/pad-name.webp',
  './art/pad-rings-down.webp',
  './art/pad-rings.webp',
  './art/pad-rings2-down.webp',
  './art/pad-rings2.webp',
  './art/pad-strip-down.webp',
  './art/pad-strip.webp',
  './art/pad-under-down.webp',
  './art/pad-under.webp',
  './art/page-lay-down.webp',
  './art/page-lay.webp',
  './art/paper-grain.webp',
  './art/poses-blue.webp',
  './art/poses.webp',
  './art/ribbon-record.png',
  './art/shade-cables-down-wide.webp',
  './art/shade-cables-down.webp',
  './art/shade-cables-wide.webp',
  './art/shade-cables.webp',
  './art/shade-iron-down-wide.webp',
  './art/shade-iron-down.webp',
  './art/shade-iron-wide.webp',
  './art/shade-iron.webp',
  './art/shade-legs-down-wide.webp',
  './art/shade-legs-down.webp',
  './art/shade-legs-wide.webp',
  './art/shade-legs.webp',
  './art/shade-platform-down-wide.webp',
  './art/shade-platform-down.webp',
  './art/shade-platform-wide.webp',
  './art/shade-platform.webp',
  './art/shade-rack-down-wide.webp',
  './art/shade-rack-down.webp',
  './art/shade-rack-wide.webp',
  './art/shade-rack.webp',
  './art/sketch-abs-and-thighs.webp',
  './art/sketch-back-double-biceps.webp',
  './art/sketch-front-double-biceps.webp',
  './art/sketch-front-lat-spread.webp',
  './art/sketch-side-chest.webp',
  './art/sketch-side-triceps.webp',
  './art/sketch-three-quarter-back.webp',
  './art/sketch-vacuum.webp',
];

// Asks whether there is a newer one, instead of trusting what the phone happens to have.
const fresh = url => new Request(url, { cache: 'no-cache' });

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(['./', './index.html', './manifest.webmanifest'].map(fresh));
    // One missing drawing should not stop the rest from saving.
    await Promise.all(ART.map(url => cache.add(fresh(url)).catch(() => {})));
  })());
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) if (name !== CACHE) await caches.delete(name);
    await self.clients.claim();
  })());
});

// Save a response if it is worth keeping.
async function keep(request, response) {
  if (!response || (response.status !== 200 && response.type !== 'opaque')) return;
  const cache = await caches.open(CACHE);
  await cache.put(request, response);
}

// The newest version of everything already saved, fetched first and only then put away.
async function renew(urls) {
  const cache = await caches.open(CACHE);
  const ours = url => new URL(url).origin === self.location.origin && !KEEP.test(new URL(url).pathname);
  const all = new Set([...(await cache.keys()).map(r => r.url), ...urls].filter(ours));
  const list = [...all], got = [];
  async function next() {                              // a few at a time, so it never crowds the connection
    for (let url; (url = list.pop());) {
      const response = await fetch(fresh(url));
      if (response.status === 404) continue;           // gone from the new version
      if (!response.ok) throw new Error(`${url}: ${response.status}`);
      got.push([url, response]);
    }
  }
  await Promise.all([1, 2, 3, 4, 5, 6].map(next));
  for (const one of got) await cache.put(...one);
}

// The page's list of files it has already loaded.
self.addEventListener('message', event => {
  const urls = (event.data && event.data.save) || [];
  if (event.data && event.data.renew) event.waitUntil(renew(urls).catch(() => {}));   // no signal: next time
  event.waitUntil((async () => {
    for (const url of urls) {
      try {
        if (await caches.match(url)) continue;
        const sameSite = new URL(url).origin === self.location.origin;
        const response = await fetch(sameSite ? fresh(url) : url, sameSite ? {} : { mode: 'no-cors' });
        await keep(url, response);
      } catch {
        // Skip anything that cannot be fetched right now.
      }
    }
  })());
});

// The browser keeps code it has seen in a pocket of its own. This tells it to ask here each
// time, or a new launch could mix its old pieces with the new version.
function askAgain(saved) {
  const headers = new Headers(saved.headers);
  headers.set('Cache-Control', 'no-cache');
  return new Response(saved.body, { status: saved.status, statusText: saved.statusText, headers });
}

self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  const ours = url.origin === self.location.origin;
  const fonts = /fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (!ours && !fonts) return;

  event.respondWith((async () => {
    // Opening the app at any address inside it serves the app's page.
    const key = request.mode === 'navigate' ? './index.html' : request;
    const saved = await caches.match(key, { ignoreSearch: request.mode === 'navigate' });
    if (saved) return /\.(js|css|html)$|\/$/.test(url.pathname) && ours ? askAgain(saved) : saved;
    const answer = fetch(ours ? fresh(request.url) : request).then(async response => {
      await keep(key, response.clone());
      return response;
    }).catch(() => null);
    return (await answer) || new Response('Offline', { status: 503, statusText: 'Offline' });
  })());
});
