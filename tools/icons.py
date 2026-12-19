# Generează iconițele aplicației (instalare pe telefon) din logo-ul HydroTM (picătura).
# Rulare din rădăcina depozitului: python3 tools/icons.py  → src/icons/*.png
import os
from playwright.sync_api import sync_playwright

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'icons')
os.makedirs(D, exist_ok=True)
RED = '#b3161b'
DROP = 'M12 2c3.6 4.3 6.5 8 6.5 11.5A6.5 6.5 0 0 1 5.5 13.5C5.5 10 8.4 6.3 12 2z'  # viewBox 24, picătura: x 5.5–18.5, y 2–20

def svg(size, radius, drop):
    # drop = fracțiunea din latură ocupată de înălțimea picăturii (18 unități din 24)
    s = size * drop / 18
    tx = size / 2 - 12 * s
    ty = size / 2 - 11 * s
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<rect width="{size}" height="{size}" rx="{size*radius}" fill="{RED}"/>'
            f'<path d="{DROP}" fill="#fff" transform="translate({tx} {ty}) scale({s})"/></svg>')

ICONS = [  # nume, latură, colțuri rotunjite, cât din înălțime ocupă picătura
    ('icon-192.png', 192, .22, .62),
    ('icon-512.png', 512, .22, .62),
    ('icon-maskable-512.png', 512, 0, .50),   # zona sigură pentru „maskable” = cercul de 80%
    ('apple-touch-icon.png', 180, 0, .58),    # iOS rotunjește singur colțurile
]
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, size, r, d in ICONS:
        pg = b.new_page(viewport={'width': size, 'height': size})
        pg.set_content(f'<html><body style="margin:0;background:transparent">{svg(size, r, d)}</body></html>')
        pg.screenshot(path=os.path.join(D, name), omit_background=True, clip={'x': 0, 'y': 0, 'width': size, 'height': size})
        pg.close()
        print(name, size)
    b.close()
