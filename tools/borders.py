"""Rough borders of European countries for BORDERS in index.html (which country a rail pass belongs to).

    python tools/borders.py ne_50m_admin_0_countries.geojson

Source: Natural Earth 1:50m (public domain), geojson/ in github.com/nvkelso/natural-earth-vector.
Simplified to about 3 km, islands under about 200 km2 left out, encoded as Google polylines with 2 decimals.
Prints the line to paste into index.html.
"""
import json
import math
import sys

COUNTRIES = ('AL AD AT BY BE BA BG HR CZ DK EE FI FR DE GR HU IE IT XK LV LI LT LU MD MC ME NL MK NO PL PT RO SM RS SK SI '
             'ES SE CH TR UA GB').split()
STEP = .03  # degrees


def simplify(p):
    """Douglas-Peucker."""
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    k = math.cos(math.radians(a[1]))
    dx, dy = (b[0] - a[0]) * k, b[1] - a[1]
    length = dx * dx + dy * dy
    far, at = 0, 0
    for j in range(1, len(p) - 1):
        x, y = (p[j][0] - a[0]) * k, p[j][1] - a[1]
        t = max(0, min(1, (x * dx + y * dy) / length)) if length else 0
        q = math.hypot(x - t * dx, y - t * dy)
        if q > far:
            far, at = q, j
    return [a, b] if far <= STEP else simplify(p[:at + 1])[:-1] + simplify(p[at:])


def encode(ring):
    out, px, py = '', 0, 0
    for x, y in ring:
        x, y = round(x * 100), round(y * 100)
        for v in (y - py, x - px):
            v = v << 1 if v >= 0 else ~(v << 1)
            while v >= 32:
                out += chr((32 | v & 31) + 63)
                v >>= 5
            out += chr(v + 63)
        px, py = x, y
    return out


def rings(geometry):
    polys = geometry['coordinates'] if geometry['type'] == 'MultiPolygon' else [geometry['coordinates']]
    for poly in polys:
        r = poly[0]
        xs, ys = [p[0] for p in r], [p[1] for p in r]
        if min(xs) < -12 or max(xs) > 46 or min(ys) < 34:  # overseas parts
            continue
        area = abs(sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1))) / 2
        if area < .03 and len(polys) > 1:
            continue
        h = len(r) // 2
        yield encode((simplify(r[:h + 1])[:-1] + simplify(r[h:]))[:-1])


with open(sys.argv[1], encoding='utf-8') as f:
    data = json.load(f)
found = {x['properties']['ISO_A2_EH']: ' '.join(rings(x['geometry'])) for x in data['features']
         if x['properties']['ISO_A2_EH'] in COUNTRIES}
print('const BORDERS=' + json.dumps({c: found[c] for c in COUNTRIES}, separators=(',', ':')) + ';')
