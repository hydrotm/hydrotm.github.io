# Test: harta offline proprie (pmtiles + fonturi salvate pe telefon).
# Rulare din rădăcina depozitului, după `node build.js` (are nevoie de harta/ generată cu tools/harta/build.py).
# Aplicația de test = harta-test.html pusă ca index.html (așa cum va fi cu `node build.js --harta`).
import subprocess, sys, time, json, os, shutil, tempfile
from playwright.sync_api import sync_playwright
D = os.path.dirname(os.path.abspath(__file__)); OUT = D + '/shots'; os.makedirs(OUT, exist_ok=True)
SRV = tempfile.mkdtemp(prefix='hydrotm-harta-'); shutil.copytree(D + '/../dist', SRV, dirs_exist_ok=True)
shutil.copy(SRV + '/harta-test.html', SRV + '/index.html')
for f in ['strazi.json']: shutil.copy(D + '/' + f, SRV + '/' + f)
H = json.load(open(SRV + '/harta/harta.json'))
PORT = 8775; U = f'http://localhost:{PORT}/'
errs = []
def ok(c, m):
    print(('OK  ' if c else 'FAIL') + ' ' + m); c or errs.append(m)
srv = None
def up():
    global srv
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', SRV], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def down(): srv.terminate(); srv.wait()
vec = lambda g: g.evaluate("!!HydroTM.map.getSource('h')")
def rendered(g, layers):
    g.wait_for_function('HydroTM.map.loaded()', timeout=20000); g.wait_for_timeout(500)
    return g.evaluate(f"HydroTM.map.queryRenderedFeatures({{layers:{json.dumps(layers)}}}).length")

up()
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); cons = []
    C = b.new_context(viewport={'width': 412, 'height': 860}, is_mobile=True, has_touch=True)
    P = C.new_page(); P.on('pageerror', lambda e: cons.append(str(e)))
    stamps = []
    P.goto(U);
    for i in range(80):
        st = P.inner_text('#stamp')
        if 'hartă offline' in st: stamps.append(st)
        if vec(P): break
        P.wait_for_timeout(250)
    if P.locator('#info').is_visible(): P.click('#infoOk')
    ok(vec(P), 'prima deschidere: harta se descarcă și pornește singură')
    ok(not P.evaluate("HydroTM.map.getSource('base')"), 'harta online (Esri) nu mai e folosită')
    print('   în timpul descărcării:', stamps[-1] if stamps else '(prea rapid pentru a vedea procentul)')
    ok('hartă offline' not in P.inner_text('#stamp'), 'după descărcare, procentul dispare')
    keys = P.evaluate("caches.open('hydrotm-harta').then(c=>c.keys()).then(k=>k.map(r=>decodeURIComponent(new URL(r.url).pathname)))")
    ok(any(k.endswith(H['f']) for k in keys), 'fișierul hărții salvat pe telefon')
    ok(sum('/harta/fonts/' in k for k in keys) == len(H['fonts']) * len(H['ranges']), f"fonturile salvate ({len(H['fonts'])*len(H['ranges'])})")
    P.evaluate("HydroTM.map.jumpTo({center:[21.2257,45.7537],zoom:12})")
    ok(rendered(P, ['road-primary', 'road-secondary']) > 0, 'Timișoara z12: străzile se desenează')
    ok(rendered(P, ['place-suburb', 'place-city']) > 0, 'Timișoara z12: etichetele (fonturi) se desenează')
    P.evaluate("HydroTM.map.jumpTo({center:[21.2280,45.7560],zoom:16.5})")
    ok(rendered(P, ['building']) > 0, 'z16: clădirile se desenează')

    # fără semnal
    down(); P.reload(); P.wait_for_timeout(2500)
    ok(vec(P), 'fără semnal: pornește direct cu harta salvată')
    P.evaluate("HydroTM.map.jumpTo({center:[21.905,45.688],zoom:14})")
    ok(rendered(P, ['road-name-minor', 'road-name-major', 'road-minor']) > 0, 'fără semnal: Lugoj z14, străzi și nume')
    P.evaluate("HydroTM.map.jumpTo({center:[21.2190,45.7570],zoom:17.5})")
    ok(rendered(P, ['housenumber']) > 0, 'fără semnal: numerele de casă (z17+)')
    P.screenshot(path=OUT + '/50-harta-offline.png')
    C.set_offline(True)
    Q = C.new_page(); Q.goto(U); Q.wait_for_timeout(2500)
    ok(vec(Q) and rendered(Q, ['road-primary', 'road-secondary', 'road-tertiary']) > 0, 'telefon fără rețea, filă nouă: harta merge')
    Q.emulate_media(color_scheme='dark'); Q.wait_for_timeout(1500)
    ok(Q.evaluate("HydroTM.map.getStyle().layers[0].paint['background-color']") == '#1b1e22', 'modul întunecat: stilul întunecat, tot offline')
    ok(rendered(Q, ['road-primary', 'road-secondary', 'road-tertiary']) > 0, 'modul întunecat: harta se desenează')
    Q.screenshot(path=OUT + '/51-harta-offline-dark.png'); Q.close(); C.set_offline(False)
    up()

    # descărcare întreruptă: fișierul trunchiat nu se folosește și nu rămâne salvat
    C2 = b.new_context(viewport={'width': 412, 'height': 860}); R = C2.new_page()
    hf = SRV + '/' + H['f']; shutil.move(hf, hf + '.bak'); open(hf, 'wb').write(open(hf + '.bak', 'rb').read()[:3_000_000])
    R.goto(U); R.wait_for_timeout(4000)
    ok(not vec(R) and R.evaluate("!!HydroTM.map.getSource('base')"), 'hartă incompletă: rămâne harta online')
    ok(not any(k.endswith(H['f']) for k in R.evaluate("caches.open('hydrotm-harta').then(c=>c.keys()).then(k=>k.map(r=>r.url))")), 'hartă incompletă: nu rămâne salvată')
    shutil.move(hf + '.bak', hf)
    R.evaluate("dispatchEvent(new Event('online'))")
    for i in range(40):
        if vec(R): break
        R.wait_for_timeout(250)
    ok(vec(R), 'la următoarea încercare (semnal revenit) se descarcă bine')
    C2.close()

    # aplicația fără harta proprie (HARTA_ON=false, ca acum pentru colegi): nu descarcă nimic
    shutil.copy(D + '/../dist/index.html', SRV + '/index.html')
    C3 = b.new_context(); S = C3.new_page(); S.goto(U); S.wait_for_timeout(3000)
    ok(not vec(S) and S.evaluate("caches.has('hydrotm-harta')") is False, 'aplicația fără --harta: nu descarcă harta')
    C3.close()
    ok(not cons, 'fără erori de script ' + str(cons[:3]))
    b.close()
finally:
  try: srv.terminate()
  except Exception: pass
  shutil.rmtree(SRV, ignore_errors=True)
print('\nREZULTAT:', 'TOATE OK' if not errs else f'{len(errs)} eșecuri')
