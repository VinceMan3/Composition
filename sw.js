// Keeps a copy of the app on the phone so it opens and works with no signal.
//
// Every file is answered from the saved copy straight away (fast, and fine
// offline), and fetched fresh in the background whenever there is a
// connection, so the next launch has the latest version.
//
// The page tells this worker which files it loaded on the very first visit
// (app/offline.js), so everything is saved after one launch.

const CACHE = 'composition-v13';

// Big files that never change under the same name (the 3D model and three.js):
// once saved they are served from the phone with no fresh copy fetched in the
// background. A new model means a new CACHE name above.
const KEEP = /\/(model\/|app\/figure\/three\.)/;

// Every drawing, saved up front so pages not opened yet still have their
// art offline. A check in the tests fails if a file in art/ is missing here.
const ART = [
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
  './art/badge-bag-5.webp',
  './art/badge-bench-225.webp',
  './art/badge-bw-bench.webp',
  './art/badge-bw-dead.webp',
  './art/badge-elite-bench.webp',
  './art/badge-elite-dead.webp',
  './art/badge-elite-squat.webp',
  './art/badge-bw-squat.webp',
  './art/badge-club-1000.webp',
  './art/badge-club-1250.webp',
  './art/badge-club-1500.webp',
  './art/badge-dead-405.webp',
  './art/badge-first-page.webp',
  './art/badge-million.webp',
  './art/badge-pages-10.webp',
  './art/badge-pages-50.webp',
  './art/badge-record.webp',
  './art/badge-road-10.webp',
  './art/badge-squat-315.webp',
  './art/badge-week-3.webp',
  './art/card-abs.webp',
  './art/card-adductor-longus.webp',
  './art/card-adductor-magnus.webp',
  './art/card-biceps-femoris.webp',
  './art/card-biceps-long.webp',
  './art/card-biceps-short.webp',
  './art/card-brachialis.webp',
  './art/card-brachioradialis.webp',
  './art/card-chest-lower.webp',
  './art/card-chest-middle.webp',
  './art/card-chest-upper.webp',
  './art/card-external-oblique.webp',
  './art/card-front-delts.webp',
  './art/card-gastroc-lateral.webp',
  './art/card-gastroc-medial.webp',
  './art/card-glute-max.webp',
  './art/card-glute-med.webp',
  './art/card-gracilis.webp',
  './art/card-hip-flexors.webp',
  './art/card-infraspinatus.webp',
  './art/card-lats.webp',
  './art/card-lower-back.webp',
  './art/card-pectineus.webp',
  './art/card-rear-delts.webp',
  './art/card-rectus-femoris.webp',
  './art/card-rhomboids.webp',
  './art/card-sartorius.webp',
  './art/card-semimembranosus.webp',
  './art/card-semitendinosus.webp',
  './art/card-serratus.webp',
  './art/card-side-delts.webp',
  './art/card-soleus.webp',
  './art/card-teres-major.webp',
  './art/card-teres-minor.webp',
  './art/card-tfl.webp',
  './art/card-tibialis-anterior.webp',
  './art/card-traps-lower.webp',
  './art/card-traps-middle.webp',
  './art/card-traps-upper.webp',
  './art/card-triceps-lateral.webp',
  './art/card-triceps-long.webp',
  './art/card-triceps-medial.webp',
  './art/card-vastus-lateralis.webp',
  './art/card-vastus-medialis.webp',
  './art/card-wrist-extensors.webp',
  './art/card-wrist-flexors.webp',
  './art/coffee-ring.png',
  './art/cover-wear.webp',
  './art/garage-down-wide.webp',
  './art/garage-down.webp',
  './art/garage-map-down-soft.webp',
  './art/garage-map-down.webp',
  './art/garage-map-up-soft.webp',
  './art/garage-map-up.webp',
  './art/garage-up-wide.webp',
  './art/garage-up.webp',
  './art/ink-stamp.webp',
  './art/muscle-back-ink.webp',
  './art/muscle-back-light.webp',
  './art/muscle-back-map.svg',
  './art/muscle-back-shade.webp',
  './art/muscle-front-ink.webp',
  './art/muscle-front-light.webp',
  './art/muscle-front-map.svg',
  './art/muscle-front-shade.webp',
  './art/paper.webp',
  './art/ribbon-record.png',
  './art/poses.webp',
  './art/sketch-back-double-biceps.webp',
  './art/sketch-front-double-biceps.webp',
  './art/sketch-front-lat-spread.webp',
  './art/sketch-side-chest.webp',
  './art/sketch-side-triceps.webp',
  './art/sketch-abs-and-thighs.webp',
  './art/sketch-vacuum.webp',
  './art/sketch-three-quarter-back.webp',
  './art/sticker-barbell.webp',
  './art/sticker-gloves.png',
  './art/sticker-pose.webp',
  './art/sticker-ribbons.png',
  './art/icon/icon-180.png',
  './art/icon/icon-192.png',
  './art/icon/icon-512.png',
];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(['./', './index.html', './manifest.webmanifest']);
    // One missing drawing should not stop the rest from saving.
    await Promise.all(ART.map(url => cache.add(url).catch(() => {})));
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

// The page's list of files it has already loaded.
self.addEventListener('message', event => {
  const urls = (event.data && event.data.save) || [];
  event.waitUntil((async () => {
    for (const url of urls) {
      try {
        if (await caches.match(url)) continue;
        const sameSite = new URL(url).origin === self.location.origin;
        const response = await fetch(url, sameSite ? {} : { mode: 'no-cors' });
        await keep(url, response);
      } catch {
        // Skip anything that cannot be fetched right now.
      }
    }
  })());
});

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
    if (saved && KEEP.test(url.pathname)) return saved;
    const fresh = fetch(request).then(async response => {
      await keep(key, response.clone());
      return response;
    }).catch(() => null);
    if (saved) {
      event.waitUntil(fresh);
      return saved;
    }
    return (await fresh) || new Response('Offline', { status: 503, statusText: 'Offline' });
  })());
});
