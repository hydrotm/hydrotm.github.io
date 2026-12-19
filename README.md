# HydroTM

Adresa aplicației: **https://hydrotm.github.io/** (organizația GitHub `hydrotm`).

Hartă interactivă cu hidranții și sursele de apă din Timișoara și împrejurimi, pentru pompierii ISU Timiș.
Instrument informativ: verificați starea și poziția hidrantului la fața locului.

- Aplicația: `index.html` · modulul de administrare: `admin.js` · datele: `hidranti.json`
- Sursele: `src/` · build: `npm install && node build.js --final`, apoi se copiază `dist/*` în rădăcină (`--final` nu mai scrie `hidranti.json`, ca să nu suprascrie datele publicate).
- Datele reale și pozele se publică doar **criptate** (AES-256-GCM, cheie derivată cu PBKDF2-SHA256 din codul de acces comun). Codul se setează din admin → Publică.
- **Offline:** `sw.js` (service worker) ține aplicația pe telefon; pagina salvează ultimul `hidranti.json` deschis (criptat), `strazi.json` și pozele (criptate) în Cache Storage (`hydrotm-date`, `hydrotm-poze`). Fără semnal se deschid datele salvate, cu „offline” lângă dată. Harta de fundal: `harta/timis-AAAALLZZ.pmtiles` (din OpenStreetMap, `python3 tools/harta/build.py <romania-AAMMZZ.osm.pbf> <fonts basemaps-assets>`), stil în `src/harta-stil.js`; se descarcă o dată și se citește din telefon (cache `hydrotm-harta`). Activă în aplicație doar cu `node build.js --harta`; `harta-test.html` o folosește mereu. `manifest.webmanifest` + iconițele (`tools/icons.py` → `src/icons/`) fac aplicația instalabilă.
- Teste: `test/run.py`, `test/form.py`, `test/swipe.py` (din rădăcină), `test/cod.py` (cod de acces), `test/offline.py` (fără semnal, versiune nouă, date noi), `test/harta.py` (harta offline).
