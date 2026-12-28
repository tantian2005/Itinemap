#!/usr/bin/env python3
"""The small trains between an airport's terminals, its car parks and the railway station, as lib/metro/<id>-<date>.js.

    python tools/people_movers.py [id…]

Transitous has none of these, and they are too short to be worth an Overpass answer each: their tracks (OpenStreetMap)
are read from the map tiles the app itself uses, zoom 14. The stations are written here by hand, checked against the
same tiles. Only what a traveller can take without a boarding pass; trains behind security are left out.
"""
import datetime, gzip, io, json, math, os, sys, time, urllib.request
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metro import OUT, Track, encode, length, metres, thin

MONO = ('monorail',)
# id: name of the line, kinds of track in the tiles, stations in order (name, latitude, longitude; None where one train ends and the next begins)
A = {
    'xdu': ('SkyTrain', MONO, (('Flughafen Terminal C', 51.27750, 6.76565), ('Flughafen Terminal A/B', 51.27942, 6.76633), ('Flughafen Parkhaus 4', 51.28026, 6.77436), ('Düsseldorf Flughafen Bahnhof', 51.29097, 6.78598))),
    'xfr': ('SkyLine', MONO, (('Terminal 1', 50.05082, 8.57885), ('Terminal 2', 50.05213, 8.58685), None, ('Terminal 1 (Bahnhof)', 50.05150, 8.57227), ('Terminal 3', 50.02830, 8.58260))),
    'xsf': ('AirTrain', MONO, (('Long Term Parking', 37.63510, -122.40037), ('Rental Car Center', 37.62818, -122.40122), ('West Field Road', 37.62170, -122.39949), ('Garage G & BART', 37.61592, -122.39275), ('International Terminal G', 37.61663, -122.38962), ('Terminal 3', 37.61752, -122.38661), ('Terminals 2 and 3', 37.61675, -122.38460), ('Terminal 1', 37.61519, -122.38567), ('International Terminal A', 37.61459, -122.38880), ('Garage A', 37.61383, -122.39191), ('Grand Hyatt', 37.61346, -122.39341))),
    'xew': ('AirTrain', MONO, (('Newark Liberty Airport Station', 40.70418, -74.19009), ('P4', 40.69675, -74.18218), ('Terminal C', 40.69600, -74.17752), ('Terminal B', 40.69076, -74.17663), ('P3', 40.68965, -74.18737), ('Terminal A', 40.68735, -74.19077))),
    'xph': ('Sky Train', ('light_rail', 'tram'), (('44th Street', 33.44695, -111.99031), ('East Economy Parking', 33.43462, -111.98501), ('Terminal 4', 33.43476, -111.99806), ('Terminal 3', 33.43474, -112.01007), ('24th Street', 33.43520, -112.03250), ('Rental Car Center', 33.43080, -112.04440))),
    'xor': ('ATS', ('light_rail', 'monorail'), (('Terminal 1', 41.97927, -87.90554), ('Terminal 2', 41.97732, -87.90496), ('Terminal 3', 41.97712, -87.90184), ('Terminal 5', 41.97497, -87.89024), ('Multi-Modal Facility', 41.99294, -87.88234))),
    'xmi': ('MIA Mover', MONO, (('MIA Station', 25.79512, -80.27698), ('Miami Intermodal Center', 25.79699, -80.25918))),
    'xsi': ('Skytrain', MONO, (('Terminal 3 (B)', 1.35838, 103.98738), ('Terminal 1 (C)', 1.36198, 103.98896), None, ('Terminal 1 (D)', 1.36102, 103.99182), ('Terminal 2 (E)', 1.35701, 103.99004), None, ('Terminal 3 (A)', 1.35392, 103.98546), ('Terminal 2 (F)', 1.35336, 103.98860))),
    'xlg': ('Shuttle', MONO, (('South Terminal', 51.15750, -0.16170), ('North Terminal', 51.16125, -0.17530))),
    'xbh': ('Air-Rail Link', ('funicular',), (('Birmingham Airport', 52.45298, -1.73266), ('Birmingham International', 52.45042, -1.72635))),
    'xcd': ('CDGVAL', ('subway',), (('Terminal 1', 49.01328, 2.54198), ('Parking PR', 49.00897, 2.54479), ('Terminal 3', 49.01003, 2.56131), ('Parking PX', 49.01005, 2.57060), ('Terminal 2', 49.00471, 2.57164))),
    'xyy': ('Terminal Link', ('funicular',), (('Terminal 1', 43.68263, -79.61288), ('Terminal 3', 43.68610, -79.61978), ('Viscount', 43.68989, -79.61570))),
    'xat': ('SkyTrain', MONO, (('Airport', 33.64084, -84.44683), ('Gateway Center', 33.64389, -84.45667), ('Rental Car Center', 33.63987, -84.46445))),
    'xlt': ('DART', ('light_rail',), (('Luton Airport Parkway', 51.87260, -0.39520), ('Central Terminal', 51.87860, -0.37380))),
}
GAP = {'xfr': 60}  # metres between pieces of track that belong together
PAD = {'xfr': .018}  # degrees beyond the outermost stations, for a track that swings out
Z = 14
TILES = 'https://tiles.openfreemap.org/planet'


def get(u):
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'metro-extract/1.0'}), timeout=30).read()
            return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        except OSError as e: err = e; time.sleep(2)
    raise err


def varints(b):
    r = s = 0
    for c in b:
        r |= (c & 127) << s; s += 7
        if c < 128: yield r; r = s = 0


def fields(b):
    """a protocol buffer's fields: (number, value or bytes)"""
    i = 0
    def one():
        nonlocal i; r = s = 0
        while True:
            c = b[i]; i += 1; r |= (c & 127) << s; s += 7
            if c < 128: return r
    while i < len(b):
        k = one()
        if k & 7 == 0: v = one()
        else: n = {1: 8, 5: 4}.get(k & 7) or one(); v = b[i:i + n]; i += n
        yield k >> 3, v


def rails(tile, X, Y, kinds):
    """the tracks of these kinds in one vector tile, as lists of (latitude, longitude)"""
    for f, layer in fields(tile):
        if f != 3: continue
        name, keys, vals, feats, size = '', [], [], [], 4096
        for g, x in fields(layer):
            if g == 1: name = x.decode()
            elif g == 2: feats.append(x)
            elif g == 3: keys.append(x.decode())
            elif g == 4: vals.append(next((y.decode() if h == 1 else y for h, y in fields(x)), None))
            elif g == 5: size = x
        if name != 'transportation': continue
        for f in feats:
            d = dict(fields(f)); t = list(varints(d.get(2, b''))); p = {keys[a]: vals[b] for a, b in zip(t[::2], t[1::2])}
            if d.get(3) != 2 or p.get('subclass') not in kinds: continue
            g = list(varints(d[4])); i = x = y = 0; line = []
            while i < len(g):
                c, n = g[i] & 7, g[i] >> 3; i += 1
                for _ in range(n):
                    x += g[i] >> 1 ^ -(g[i] & 1); y += g[i + 1] >> 1 ^ -(g[i + 1] & 1); i += 2
                    if c == 1:
                        if len(line) > 1: yield line
                        line = []
                    line.append((round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (Y + y / size) / 2 ** Z)))), 6), round((X + x / size) / 2 ** Z * 360 - 180, 6)))
            if len(line) > 1: yield line


def build(c, tiles, date):
    name, kinds, st = A[c]; col = lambda lo: int((lo + 180) / 360 * 2 ** Z); row = lambda la: int((1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * 2 ** Z)
    cut = {i - st[:i].count(None) for i, x in enumerate(st) if x is None}; st = [x for x in st if x]
    m = PAD.get(c, .003); la, lo = [s[1] for s in st], [s[2] for s in st]
    ways = [w for X in range(col(min(lo) - m), col(max(lo) + m) + 1) for Y in range(row(max(la) + m), row(min(la) - m) + 1)
            for w in rails(get(tiles.replace('{z}', str(Z)).replace('{x}', str(X)).replace('{y}', str(Y))), X, Y, kinds)]
    """tiles cut the tracks a little past their edges: points every 10 m, and each end joined to the tracks beside it"""
    P = []
    for w in ways:
        q = [w[0]]
        for u, v in zip(w, w[1:]):
            n = max(1, round(metres(u, v) / 10)); q += [(u[0] + (v[0] - u[0]) * i / n, u[1] + (v[1] - u[1]) * i / n) for i in range(1, n + 1)]
        P.append(q)
    T = Track(P, 1); E = []; all_ = list(T.g)
    def join(x, near, cost):
        for y in near:
            if y != x: T.g[x][y] = T.g[y][x] = max(1, metres(x, y)) * cost
    for e in {e for q in P for e in (q[0], q[-1])}: join(e, [y for y in all_ if metres(e, y) < GAP.get(c, 22)], 1.5)
    for s in st:  # a station is reached from every track beside it
        n = min(metres(s[1:], y) for y in all_)
        if n < 150: join(s[1:], [y for y in all_ if metres(s[1:], y) < n + 20], 3)
    for i, (a, b) in enumerate(zip(st, st[1:])):
        if i + 1 in cut: continue
        w = a[1:] in T.g and b[1:] in T.g and T.way(a[1:], b[1:], 12000)
        if not w: print(f'  ! no track: {a[0]} – {b[0]}'); continue
        w = w[1:-1]; n, d = length(w), metres(a[1:], b[1:]); print(f"  {'!' if n > d * 1.8 + 300 else ' '} {a[0]} – {b[0]}: {n:.0f} m for {d:.0f} m, off {metres(w[0], a[1:]):.0f} and {metres(w[-1], b[1:]):.0f} m")
        E.append([i, i + 1, encode(thin(w, 3))])
    D = {'id': c, 'date': date, 'S': [[s[1], s[2], s[0]] for s in st], 'L': [{'n': name, 'm': 'train', 'c': '', 'e': E}]}
    with io.open(os.path.join(OUT, f'{c}-{date}.js'), 'w', encoding='utf-8', newline='\n') as h:
        h.write('/* © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. Made by tools/people_movers.py. */\nmetroData(' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ');\n')


def main():
    tiles = json.loads(get(TILES))['tiles'][0]; date = datetime.date.today().isoformat()
    for c in sys.argv[1:] or A: print('==', c, A[c][0]); build(c, tiles, date)


if __name__ == '__main__': main()
