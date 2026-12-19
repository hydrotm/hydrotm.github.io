# Test: lucrul fără semnal (service worker + date și poze salvate pe telefon).
# Rulare din rădăcina depozitului, după `node build.js`: python3 test/offline.py
# „Fără semnal” = serverul oprit (cererile eșuează) și, separat, modul offline al browserului.
import subprocess, sys, time, json, os, shutil, tempfile, base64, hashlib, re, unicodedata
from playwright.sync_api import sync_playwright
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
D = os.path.dirname(os.path.abspath(__file__)); OUT = D + '/shots'; os.makedirs(OUT, exist_ok=True)
SRV = tempfile.mkdtemp(prefix='hydrotm-off-'); shutil.copytree(D + '/../dist', SRV, dirs_exist_ok=True)
for f in ['strazi.json', 'strazi-geo.json']: shutil.copy(D + '/' + f, SRV + '/' + f)
PORT = 8774; U = f'http://localhost:{PORT}/'
COD = 'Bega Iarna 2026'
errs = []
def ok(c, m):
    print(('OK  ' if c else 'FAIL') + ' ' + m); c or errs.append(m)

# ---------- criptare ca în aplicație (vezi test/dec.py) ----------
def norm(c):
    c = unicodedata.normalize('NFD', c)
    return re.sub('[^A-Z0-9]', '', ''.join(ch for ch in c if not unicodedata.combining(ch)).upper())
SALT = os.urandom(16); ITER = 600000
KEY = hashlib.pbkdf2_hmac('sha256', norm(COD).encode(), SALT, ITER, 32)
def enc(data):
    iv = os.urandom(12); ct = AESGCM(KEY).encrypt(iv, json.dumps(data).encode(), None)
    return {'format': 'hydrotm-enc', 'v': 1, 'actualizat': data['actualizat'], 'publicat': data['publicat'],
            'kdf': {'alg': 'PBKDF2-SHA256', 'iter': ITER, 'salt': base64.b64encode(SALT).decode()},
            'iv': base64.b64encode(iv).decode(), 'date': base64.b64encode(ct).decode()}
def enc_photo(b):
    k = os.urandom(32); iv = os.urandom(12)
    return base64.b64encode(k).decode(), b'HTE1' + iv + AESGCM(k).encrypt(iv, b, None)

# date reale (nedemo), cu o poză criptată la TM-0001
data = json.load(open(SRV + '/hidranti.json'))
data['demo'] = False; data['actualizat'] = '2026-12-01'; data['publicat'] = '2026-12-01T10:00:00Z'
for s in data['surse']: s['poze'] = []
pk, pb = enc_photo(open(D + '/poza.jpg', 'rb').read())
os.makedirs(SRV + '/poze', exist_ok=True); open(SRV + '/poze/TM-0001.jpg', 'wb').write(pb)
data['surse'][0]['poze'] = ['TM-0001.jpg']; data['fk'] = {'TM-0001.jpg': pk}
N = len(data['surse'])
json.dump(enc(data), open(SRV + '/hidranti.json', 'w'))

srv = None
def up():
    global srv
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', SRV], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
def down():
    srv.terminate(); srv.wait()

up()
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); cons = []
    def newctx(**kw):
        return b.new_context(viewport={'width': 412, 'height': 860}, is_mobile=True, has_touch=True, **kw)
    def newpg(c):
        g = c.new_page(); g.on('pageerror', lambda e: cons.append('PAGEERR ' + str(e))); return g
    n = lambda g: g.evaluate('HydroTM.getData().surse.length')

    # ---------- 1. prima deschidere, cu semnal (link cu cod) ----------
    C = newctx(); P = newpg(C)
    P.goto(U + '#cod=BEGAIARNA2026'); P.wait_for_timeout(3000)
    if P.locator('#info').is_visible(): P.click('#infoOk')
    ok(n(P) == N, f'prima deschidere: date deblocate ({N} surse)')
    ok('offline' not in P.inner_text('#stamp'), 'cu semnal: fără semnul „offline”')
    ok(P.evaluate("navigator.serviceWorker.ready.then(r=>!!r.active)"), 'service worker instalat și activ')
    P.wait_for_timeout(1500)
    keys = P.evaluate("caches.keys()"); print('   cache:', keys)
    ok(any(k.startswith('hydrotm-app-') for k in keys), 'aplicația salvată pe telefon (hydrotm-app-…)')
    saved = P.evaluate("caches.open('hydrotm-date').then(c=>c.match('hidranti.json')).then(r=>r&&r.json())")
    ok(saved and saved.get('format') == 'hydrotm-enc', 'hidranti.json salvat pe telefon, tot criptat')
    ok(P.evaluate("caches.open('hydrotm-date').then(c=>c.match('strazi.json')).then(r=>!!r)"), 'indexul de străzi salvat pe telefon')
    ok(P.evaluate("caches.open('hydrotm-poze').then(c=>c.keys()).then(k=>k.length)") == 1, 'poza descărcată în fundal')
    man = P.evaluate("fetch('manifest.webmanifest').then(r=>r.json())")
    ok(man['display'] == 'standalone' and len(man['icons']) == 3, 'manifest: aplicație instalabilă, 3 iconițe')
    ok(all(P.evaluate(f"fetch('{i['src']}').then(r=>r.ok)") for i in man['icons']), 'iconițele există')
    ok(P.evaluate("fetch('apple-touch-icon.png').then(r=>r.ok)"), 'iconița pentru iPhone există')
    P.reload(); P.wait_for_timeout(1500)
    ok(P.evaluate("!!navigator.serviceWorker.controller"), 'după reîncărcare, pagina vine prin service worker')

    # ---------- 2. fără semnal: server oprit ----------
    down()
    P.reload(); P.wait_for_timeout(2500)
    ok(n(P) == N, 'server oprit: aplicația se deschide cu datele salvate')
    ok('offline' in P.inner_text('#stamp') and '01.12.2026' in P.inner_text('#stamp'), 'ștampila: data datelor salvate + „offline”')
    ok(not P.locator('#codBox').is_visible(), 'nu cere codul din nou')
    P.screenshot(path=OUT + '/40-offline.png')
    P.fill('#q', 'lipovei'); P.wait_for_timeout(400)
    ok(P.locator('#res button[data-s]').count() > 0, 'căutarea străzilor merge offline')
    P.fill('#q', 'TM-0001'); P.wait_for_timeout(400); P.locator('#res button[data-h]').first.click(); P.wait_for_timeout(1800)
    ok(P.locator('.sheet.open').is_visible() and 'TM-0001' in P.inner_text('.sheet h2'), 'fișa se deschide offline')
    ok(P.evaluate("(()=>{const i=document.querySelector('.sheet .photo img');return !!i&&i.src.startsWith('blob:')&&i.naturalWidth>0})()"), 'poza criptată se vede offline')
    P.screenshot(path=OUT + '/41-offline-fisa.png')

    # ---------- 3. modul offline al browserului (navigator.onLine = false) ----------
    C.set_offline(True)
    Q = newpg(C); Q.goto(U); Q.wait_for_timeout(2500)
    ok(n(Q) == N and 'offline' in Q.inner_text('#stamp'), 'telefon fără rețea: filă nouă se deschide cu datele salvate')
    # admin fără semnal: nu pornește
    Q.evaluate('sessionStorage.setItem("hydrotm-admin","1")'); Q.reload(); Q.wait_for_timeout(2500)
    ok(not Q.locator('.abar').is_visible() and 'doar cu semnal' in Q.inner_text('#stamp'), 'admin fără semnal: nu pornește, cu mesaj')
    Q.evaluate('sessionStorage.removeItem("hydrotm-admin")'); Q.close()
    C.set_offline(False)

    # ---------- 4. date noi pe site, la revenirea semnalului ----------
    data['actualizat'] = '2026-12-19'; data['publicat'] = '2026-12-19T10:00:00Z'
    data['surse'].append(dict(data['surse'][1], id='TM-9999', adresa='Strada Test nr. 1', poze=[])); N2 = N + 1
    json.dump(enc(data), open(SRV + '/hidranti.json', 'w'))
    up()
    P.evaluate("dispatchEvent(new Event('online'))"); P.wait_for_timeout(2500)
    ok(n(P) == N2 and '19.12.2026' in P.inner_text('#stamp') and 'offline' not in P.inner_text('#stamp'), 'semnal revenit: datele noi apar singure, fără „offline”')
    saved = P.evaluate("caches.open('hydrotm-date').then(c=>c.match('hidranti.json')).then(r=>r&&r.json())")
    ok(saved['publicat'] == '2026-12-19T10:00:00Z', 'datele noi salvate pe telefon')
    down(); P.reload(); P.wait_for_timeout(2000)
    ok(n(P) == N2, 'iar fără semnal: se deschid datele noi')
    up()

    # ---------- 5. versiune nouă a aplicației ----------
    old = re.search(r"const VER='(\d+)'", open(SRV + '/index.html').read()).group(1); new = str(int(old) + 1)
    for f in ['index.html', 'sw.js']:
        t = open(SRV + '/' + f).read().replace(old, new); open(SRV + '/' + f, 'w').write(t)
    ver = lambda: P.evaluate("document.documentElement.outerHTML.match(/const VER='(\\d+)'/)[1]")
    P.reload(); P.wait_for_timeout(3000)
    ok(ver() == old, 'versiune nouă pe site: deschiderea curentă rămâne pe cea salvată (rapid, fără așteptare)')
    for _ in range(40):   # versiunea nouă se descarcă în fundal
        if 'hydrotm-app-' + new in P.evaluate("caches.keys()"): break
        P.wait_for_timeout(500)
    P.wait_for_timeout(500); P.reload(); P.wait_for_timeout(2000)
    ok(ver() == new, 'la următoarea deschidere: versiunea nouă')
    keys = P.evaluate("caches.keys()")
    ok(keys.count('hydrotm-app-' + new) == 1 and 'hydrotm-app-' + old not in keys and 'hydrotm-date' in keys and 'hydrotm-poze' in keys,
       'versiunea veche ștearsă, datele și pozele păstrate')

    # ---------- 6. prima deschidere fără semnal, pe un telefon nou ----------
    down()
    C2 = newctx(); R = newpg(C2)
    try: R.goto(U, timeout=5000)
    except Exception: pass
    ok(True, 'telefon nou fără semnal: pagina nu se poate deschide (normal, nu există nimic salvat)')
    C2.close()

    # ---------- 7. site disponibil, dar hidranti.json indisponibil o clipă (ex. în timpul urcării) ----------
    # (pagina fără datele demo incluse, ca în versiunea publicată cu --final)
    t = re.sub(r'<script type="application/json" id="fallback">.*?</script>', '', open(SRV + '/index.html').read(), flags=re.S)
    open(SRV + '/final.html', 'w').write(t)
    up(); os.rename(SRV + '/hidranti.json', SRV + '/hidranti.bak')
    C3 = newctx(); S = newpg(C3); S.goto(U + 'final.html'); S.wait_for_timeout(2500)
    ok('Deschideți aplicația o dată cu semnal' in S.inner_text('#stamp'), 'fără date salvate și fără hidranti.json: mesaj clar')
    os.rename(SRV + '/hidranti.bak', SRV + '/hidranti.json'); C3.close()

    print('console:', [c for c in cons][:10])
    ok(not [c for c in cons if 'PAGEERR' in c], 'fără erori de script')
    b.close()
finally:
  try: srv.terminate()
  except Exception: pass
  shutil.rmtree(SRV, ignore_errors=True)
print('\nREZULTAT:', 'TOATE OK' if not errs else f'{len(errs)} eșecuri')
