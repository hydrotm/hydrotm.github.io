# Harta offline HydroTM: din extrasul OpenStreetMap al României → harta/timis-AAAALLZZ.pmtiles + fonturi + harta/harta.json
# Rulare din rădăcina depozitului:
#   python3 tools/harta/build.py <romania-AAMMZZ.osm.pbf> <folder fonturi basemaps-assets>
# Necesită: osmium-tool, tilemaker 2.4 (apt), pip: shapely pyproj pmtiles.
# Fonturile: https://github.com/protomaps/basemaps-assets (folderul fonts/, licență OFL) — se copiază doar intervalele latine.
import json, os, re, shutil, subprocess, sys, tempfile
from shapely.geometry import shape, mapping
from shapely import transform as shp_transform
import pyproj
from pmtiles.tile import deserialize_header, serialize_header

PBF, FONTS = sys.argv[1], sys.argv[2]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'harta')
BUF_M = 3000                       # marginea în jurul județului (m)
FONT_STACKS = ['Noto Sans Regular', 'Noto Sans Medium', 'Noto Sans Italic']
RANGES = ['0-255', '256-511', '512-767', '8192-8447']   # latin, latin extins (ă ș ț), punctuație („” –)

m = re.search(r'(\d{2})(\d{2})(\d{2})\.osm\.pbf$', PBF)
VER = '20%s%s%s' % m.groups() if m else '00000000'
tmp = tempfile.mkdtemp(prefix='harta-')
run = lambda *a: subprocess.run(a, check=True)

# 1) conturul județului Timiș (admin_level 4) + margine
run('osmium', 'tags-filter', PBF, 'r/boundary=administrative', '-o', tmp + '/adm.pbf', '-O')
run('osmium', 'export', tmp + '/adm.pbf', '-f', 'geojsonseq', '-o', tmp + '/adm.geojsonseq', '-O', '--geometry-types=polygon')
g = None
for l in open(tmp + '/adm.geojsonseq'):
    f = json.loads(l.lstrip('\x1e')); p = f['properties']
    if p.get('admin_level') == '4' and p.get('name') == 'Timiș': g = shape(f['geometry']); break
assert g is not None, 'Nu am găsit conturul județului Timiș'
to = pyproj.Transformer.from_crs(4326, 3844, always_xy=True)
back = pyproj.Transformer.from_crs(3844, 4326, always_xy=True)
buf = shp_transform(shp_transform(g, lambda c: __import__('numpy').column_stack(to.transform(c[:, 0], c[:, 1]))).buffer(BUF_M).simplify(100),
                    lambda c: __import__('numpy').column_stack(back.transform(c[:, 0], c[:, 1])))
json.dump({'type': 'Feature', 'properties': {}, 'geometry': mapping(buf)}, open(tmp + '/poly.geojson', 'w'))
b = buf.bounds

# 2) decupare + plăci vectoriale (schema OpenMapTiles)
run('osmium', 'extract', '-p', tmp + '/poly.geojson', PBF, '-o', tmp + '/timis.osm.pbf', '-O', '-s', 'smart')
run('tilemaker', '--input', tmp + '/timis.osm.pbf', '--output', tmp + '/timis.mbtiles',
    '--config', HERE + '/config.json', '--process', HERE + '/process.lua')

# 3) mbtiles → pmtiles, cu limitele și centrul scrise în antet (convertorul Python le lasă 0)
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.pmtiles'): os.remove(os.path.join(OUT, f))
dst = os.path.join(OUT, 'timis-%s.pmtiles' % VER)
run('pmtiles-convert', tmp + '/timis.mbtiles', dst)
with open(dst, 'r+b') as fh:
    h = deserialize_header(fh.read(127))
    h.update(min_lon_e7=int(b[0] * 1e7), min_lat_e7=int(b[1] * 1e7), max_lon_e7=int(b[2] * 1e7), max_lat_e7=int(b[3] * 1e7),
             center_zoom=12, center_lon_e7=int(21.2257 * 1e7), center_lat_e7=int(45.7537 * 1e7))
    fh.seek(0); fh.write(serialize_header(h))

# 4) fonturi (doar intervalele necesare)
fd = os.path.join(OUT, 'fonts'); shutil.rmtree(fd, ignore_errors=True)
for s in FONT_STACKS:
    os.makedirs(os.path.join(fd, s))
    for r in RANGES: shutil.copy(os.path.join(FONTS, s, r + '.pbf'), os.path.join(fd, s, r + '.pbf'))
shutil.copy(os.path.join(FONTS, 'OFL.txt'), os.path.join(fd, 'OFL.txt'))

size = os.path.getsize(dst)
json.dump({'v': VER, 'f': 'harta/' + os.path.basename(dst), 'size': size, 'fonts': FONT_STACKS, 'ranges': RANGES,
           'bounds': [round(x, 5) for x in b], 'sursa': os.path.basename(PBF)}, open(os.path.join(OUT, 'harta.json'), 'w'), ensure_ascii=False, indent=1)
print('Harta:', dst, round(size / 1e6, 1), 'MB; versiunea', VER)
shutil.rmtree(tmp, ignore_errors=True)
