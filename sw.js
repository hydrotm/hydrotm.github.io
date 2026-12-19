// HydroTM — service worker: ține aplicația pe telefon, ca să se deschidă și fără semnal.
// Doar „carcasa” aplicației (index.html, manifestul, iconițele). Datele (hidranti.json, strazi.json)
// și pozele le salvează pagina însăși în Cache Storage („hydrotm-date”, „hydrotm-poze”); aici nu se ating.
// O versiune nouă (alt VER la build) se descarcă în fundal și intră la următoarea deschidere a aplicației.
const VER = '202612191920';
const APP = 'hydrotm-app-' + VER;
const SHELL = ['manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(APP);
    // ?v= ocolește și cache-ul serverului (GitHub Pages), ca să nu se salveze o pagină veche sub versiunea nouă
    const get = async u => { const r = await fetch(u + '?v=' + VER, { cache: 'reload' }); if (!r.ok) throw new Error(u + ' ' + r.status); return r; };
    const page = await get('index.html');
    const html = await page.clone().text();
    if (!html.includes("VER='" + VER + "'")) throw new Error('index.html nu e versiunea ' + VER);
    await c.put('./', page);
    for (const u of SHELL) await c.put(u, await get(u));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('hydrotm-app-') && k !== APP) await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;               // harta (Esri etc.), Google Maps, Waze: neatinse
  const base = new URL(self.registration.scope).pathname;
  if (!u.pathname.startsWith(base)) return;
  const p = u.pathname.slice(base.length);
  if (r.mode === 'navigate' && (p === '' || p === 'index.html')) { e.respondWith(page(r)); return; }
  if (SHELL.includes(p)) e.respondWith(caches.match(p, { cacheName: APP }).then(h => h || fetch(r)));
  // restul (hidranti.json, strazi*.json, poze/, admin.js, heic.js, sw.js) merge direct la rețea
});

async function page(r) {
  const hit = await caches.match('./', { cacheName: APP });
  if (hit) return hit;
  return fetch(r);
}
