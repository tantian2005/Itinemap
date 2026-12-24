# -*- coding: utf-8 -*-
"""Metro lines of cities that Transitous does not cover, from OpenStreetMap, as lib/metro/<city>-<date>.js.

    python tools/metro.py fetch DIR [city…]   ask overpass-api.de once per city, keep the raw answers in DIR (not committed)
    python tools/metro.py build DIR [city…]   raw answers in DIR → lib/metro/, with a report of what was left out

The app never asks Overpass itself: its operators ask apps not to use the public server as a backend. After a build,
put the new date and the lines into METRO in index.html; tests.html checks that the two agree.
Data © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright); the files made here are too.
"""
import collections, datetime, glob, gzip, heapq, io, json, math, os, re, sys, time, unicodedata, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'lib', 'metro')
# city: box to ask for (south, west, north, east), and the kinds of transport to keep
CITY = {
    'ist': ((40.75, 28.45, 41.35, 29.50), ('subway', 'light_rail', 'tram', 'funicular', 'train')),
    'mad': ((40.20, -4.00, 40.65, -3.40), ('subway', 'light_rail', 'tram')),
    'sha': ((30.65, 120.80, 31.60, 122.00), ('subway', 'light_rail', 'monorail', 'tram', 'train')),
    'bjs': ((39.40, 115.90, 40.45, 116.95), ('subway', 'light_rail', 'monorail', 'tram', 'train')),
    'ctu': ((30.05, 103.40, 31.05, 104.70), ('subway', 'light_rail', 'monorail', 'tram', 'train')),
}
# lines of a neighbouring city that reach into the box
SKIP = {'sha': re.compile('苏州|昆山|嘉兴|Suzhou|Jiaxing')}
# line names as the maps write them; None: left out (inside an airport, a second record of the same line, too few of its
# stops recorded, or not on the operator's list of lines in service)
NAME = {
    'ist': {'B1': 'Marmaray', 'U3': 'T6', 'Cevizli-Üsküdar': None, 'Üsküdar-Cevizli': None},
    'mad': {'ML4': None},
    'sha': {'浦东机场捷运东线': None, '浦东机场捷运西线': None, 'T1': None, 'T2': None},
    'bjs': {'24;L2': '亦庄', '25N': '房山', '25S': '燕房', '27': '昌平', '4S': None, '1E': None, 'L1': '首都机场', 'S1;26': 'S1',
            '地铁 12号线': '12', '地铁 大兴机场线': '大兴机场', '八达岭地面缆车': None, '前门大街有轨电车': None},
    'ctu': {'成都市域铁路S3资阳线': None, 'APM': None},
}
QUERY = '''[out:json][timeout:180];
(rel[type=route][route~"^(subway|light_rail|tram|monorail|funicular)$"]({b});
rel[type=route][route=train][service~"commuter|suburban|urban"]({b});
rel[type=route][route=train][name~"Marmaray|Kazlıçeşme|Maglev|磁浮"]({b});
rel[type=route][route=train][ref~"^(T6|U3)$"]({b});)->.r;
.r out body geom;
node(r.r);out body;'''


def fetch(d, cities):
    os.makedirs(d, exist_ok=True)
    for c in cities:
        q = QUERY.replace('{b}', ','.join(map(str, CITY[c][0])))
        r = urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': q}).encode(),
                                   headers={'User-Agent': 'metro-extract/1.0'})
        raw = urllib.request.urlopen(r, timeout=240).read()
        j = json.loads(raw)
        if j.get('remark'): sys.exit(f'{c}: {j["remark"]}')
        with gzip.open(os.path.join(d, c + '.json.gz'), 'wb') as f: f.write(raw)
        print(c, len(j['elements']), 'elements', j['osm3s']['timestamp_osm_base'], flush=True)
        time.sleep(20)


def metres(a, b):
    k = math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * k)


def length(c): return sum(metres(a, b) for a, b in zip(c, c[1:]))


def thin(c, tol=5):
    """Douglas-Peucker, tolerance in metres"""
    if len(c) < 3: return c
    k = math.cos(math.radians(c[0][0]))
    P = [((y - c[0][1]) * 111320 * k, (x - c[0][0]) * 111320) for x, y in c]
    keep, todo = {0, len(c) - 1}, [(0, len(c) - 1)]
    while todo:
        a, b = todo.pop()
        (ax, ay), (bx, by) = P[a], P[b]
        dx, dy = bx - ax, by - ay
        n, far, at = dx * dx + dy * dy, tol, None
        for i in range(a + 1, b):
            t = max(0, min(1, ((P[i][0] - ax) * dx + (P[i][1] - ay) * dy) / n)) if n else 0
            d = math.hypot(P[i][0] - ax - t * dx, P[i][1] - ay - t * dy)
            if d > far: far, at = d, i
        if at is not None: keep.add(at); todo += [(a, at), (at, b)]
    return [c[i] for i in sorted(keep)]


def encode(c):
    """Google's encoded polyline, 5 decimals (ptDec in index.html reads it)"""
    out, last = [], (0, 0)
    for p in c:
        now = (round(p[0] * 1e5), round(p[1] * 1e5))
        for d in (now[0] - last[0], now[1] - last[1]):
            v = ~(d << 1) if d < 0 else d << 1
            while v >= 32: out.append(chr((32 | v & 31) + 63)); v >>= 5
            out.append(chr(v + 63))
        last = now
    return ''.join(out)


def norm(s):
    s = unicodedata.normalize('NFD', s.replace('ı', 'i')).lower()
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\W+|站$', '', s)


class Track:
    """the ways of one route as a graph; between two stops the shortest way along them"""
    def __init__(self, ways):
        self.g = collections.defaultdict(dict)
        for w in ways:
            for a, b in zip(w, w[1:]):
                if a != b: d = metres(a, b); self.g[a][b] = d; self.g[b][a] = d
        ends = {p for w in ways for p in (w[0], w[-1]) if len(self.g[p]) == 1}  # ways that miss each other by a few metres
        for a in ends:
            for b in ends:
                if a < b and metres(a, b) < 40: self.g[a][b] = self.g[b][a] = metres(a, b)

    def snap(self, p):
        if p in self.g: return p
        q = min(self.g, key=lambda x: metres(x, p), default=None)
        return q if q and metres(q, p) < 150 else None

    def way(self, a, b, most):
        best, back, q = {a: 0}, {}, [(0, a)]
        while q:
            d, x = heapq.heappop(q)
            if x == b:
                c = [b]
                while c[-1] != a: c.append(back[c[-1]])
                return c[::-1]
            if d > best[x] or d > most: continue
            for y, e in self.g[x].items():
                if d + e < best.get(y, 1e18): best[y] = d + e; back[y] = x; heapq.heappush(q, (d + e, y))
        return None


def kind(t, ref):
    r = t['route']
    if re.search('Maglev|磁浮', t.get('name', '')): return 'train'
    if r == 'light_rail' and ref.startswith('F'): return 'cable'
    if r == 'light_rail': return 'tram' if re.match(r'T\d', ref) else 'subway'
    if ref == 'T6': return 'tram'
    return {'subway': 'subway', 'monorail': 'subway', 'funicular': 'cable', 'tram': 'tram', 'train': 'train'}[r]


def colour(c):
    c = {'white': '#ffffff', 'red': '#ff0000', 'blue': '#0000ff', 'green': '#008000', 'yellow': '#ffff00', 'black': '#000000'}.get(c.lower(), c.lower())
    c = re.sub(r'^#(\w)(\w)(\w)$', r'#\1\1\2\2\3\3', c)
    return c[1:] if re.fullmatch('#[0-9a-f]{6}', c) else ''


def line_name(t):
    ref = t.get('ref', '').strip()
    return ref or re.split(r'[:：(（]| - ', t.get('name', ''))[0].strip()


def build(d, c):
    with gzip.open(os.path.join(d, c + '.json.gz'), 'rt', encoding='utf-8') as f: j = json.load(f)
    date = j['osm3s']['timestamp_osm_base'][:10]
    node = {e['id']: e for e in j['elements'] if e['type'] == 'node'}
    S, lines, notes = [], {}, []

    def station(m):
        t = m.get('tags') or node.get(m['ref'], {}).get('tags', {}); p = (m['lat'], m['lon'])
        bare = lambda n: re.sub(r'\s*[(（][^)）]*线[)）]$', '', n.strip())  # 木樨地（1号线）
        name = bare(t.get('name', '')); names = {n for n in (bare(t.get(k, '')) for k in ('name', 'name:zh-Hans', 'name:zh', 'name:en', 'name:tr', 'name:es')) if n}
        keys = {norm(n) for n in names} - {''}
        for i, s in enumerate(S):
            if metres(s['p'][0], p) < (500 if keys & s['keys'] else 0 if keys else 80):
                s['p'].append(p); s['names'].update(names); s['keys'] |= keys; s['name'] = s['name'] or name; return i
        S.append({'p': [p], 'name': name, 'names': set(names), 'keys': keys}); return len(S) - 1

    def ends(t, ways):
        """a funicular drawn without its stops, named "F1: Taksim → Kabataş": its two ends, the way round that fits the stations known by those names"""
        x = re.search(r'[:：]\s*(.+?)\s*(?:→|->|=>|–)\s*(.+)$', t.get('name', ''))
        n = [p for p, e in Track(ways).g.items() if len(e) == 1]
        if t['route'] not in ('funicular', 'light_rail') or not x or len(n) < 2: return []
        a, b = max(((p, q) for p in n for q in n), key=lambda pq: metres(*pq))
        off = lambda p, name: min((metres(s['p'][0], p) for s in S if norm(name) in s['keys']), default=1e4)
        if off(a, x[2]) + off(b, x[1]) < off(a, x[1]) + off(b, x[2]): a, b = b, a
        notes.append(f"ends taken as stops: {t['name']}, {off(a, x[1]):.0f} m and {off(b, x[2]):.0f} m from the other lines' stations")
        return [{'type': 'node', 'ref': 0, 'lat': p[0], 'lon': p[1], 'tags': {'name': name}} for p, name in ((a, x[1]), (b, x[2]))]

    bare_last = lambda e: (not any(m['type'] == 'node' and m['role'].startswith('stop') for m in e['members']), e['id'])
    for r in sorted((e for e in j['elements'] if e['type'] == 'relation'), key=bare_last):
        t = r['tags']; ref = line_name(t); label = f"{t['route']} {ref} [{t.get('name', '')}] r{r['id']}"
        if t['route'] not in CITY[c][1]: continue
        if t.get('state') in ('proposed', 'construction', 'planned') or re.search('在建|规划|未开通|inşaat', t.get('name', '')):
            notes.append('not open: ' + label); continue
        if c in SKIP and SKIP[c].search(' '.join(t.get(k, '') for k in ('name', 'network', 'operator'))):
            notes.append('other city: ' + label); continue
        stops = [m for m in r['members'] if m['type'] == 'node' and m['role'].startswith('stop')]
        ways = [[(g['lat'], g['lon']) for g in m['geometry'] if g] for m in r['members']
                if m['type'] == 'way' and m.get('geometry') and not m['role'].startswith(('platform', 'station', 'entrance'))]
        if NAME[c].get(ref, ref) is None: notes.append('left out: ' + label); continue
        ref = NAME[c].get(ref, ref)
        if not stops and ways: stops = ends(t, ways)
        if len(stops) < 2 or not ways:
            notes.append(f'no stops or no track ({len(stops)} stops, {len(ways)} ways): {label}'); continue
        L = lines.setdefault((kind(t, ref), ref), {'e': {}, 'col': t.get('colour', ''), 'rel': []}); L['rel'].append(r['id'])
        T = Track(ways); prev = None
        for m in stops:
            if not (m.get('tags') or node.get(m['ref'], {}).get('tags', {})).get('name'):
                notes.append(f'stop without a name, passed over: {label} node {m["ref"]}'); continue
            i, at = station(m), T.snap((m['lat'], m['lon']))
            if prev and prev[0] != i:
                k = (min(i, prev[0]), max(i, prev[0]))
                if k not in L['e']:
                    far = metres(S[i]['p'][0], S[prev[0]]['p'][0])
                    w = at and prev[1] and T.way(prev[1], at, far * 3 + 1500)
                    if w: L['e'][k] = w if prev[0] < i else w[::-1]
                    else: notes.append(f"gap: {label}: {S[prev[0]]['name']} – {S[i]['name']}, {far:.0f} m")
            prev = (i, at)
    out = []
    for (m, ref), L in sorted(lines.items()):
        kept = {}  # a train that skips stops adds nothing to the line it runs along
        for k, w in sorted(L['e'].items(), key=lambda x: length(x[1])):
            n, q, seen = length(w), [(0, k[0])], {}
            while q:
                x, s = heapq.heappop(q)
                if s in seen: continue
                seen[s] = x
                for (a, b), v in kept.items():
                    if s in (a, b): heapq.heappush(q, (x + length(v), b if s == a else a))
            if seen.get(k[1], 1e18) <= n * 1.15: continue
            kept[k] = w
        if kept: out.append((m, ref, L, kept))
    used = sorted({s for *_, kept in out for k in kept for s in k}); at = {s: i for i, s in enumerate(used)}
    st = []
    for s in used:
        p = [sum(x) / len(S[s]['p']) for x in zip(*S[s]['p'])]
        st.append([round(p[0], 5), round(p[1], 5), S[s]['name'], *sorted(S[s]['names'] - {S[s]['name']})])
    D = {'id': c, 'date': date, 'S': st, 'L': [{'n': ref, 'm': m, 'c': colour(L['col']), 'e': [[at[a], at[b], encode(thin(w))] for (a, b), w in sorted(kept.items())]} for m, ref, L, kept in out]}
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, c + '-*.js')): os.remove(f)
    f = os.path.join(OUT, f'{c}-{date}.js')
    with io.open(f, 'w', encoding='utf-8', newline='\n') as h:
        h.write('/* © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. Made by tools/metro.py. */\nmetroData('
                + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ');\n')
    print(f'== {c} {date}: {len(st)} stations, {os.path.getsize(f)} bytes')
    for m, ref, L, kept in out:
        n = len({s for k in kept for s in k})
        print(f"{m:7} {ref:10} {n:3} stations {sum(map(length, kept.values())) / 1000:6.1f} km  {len(kept)} pieces  {L['col']} relations {len(L['rel'])}")
    for x, k in collections.Counter(notes).items(): print('  -', x, f'×{k}' if k > 1 else '')


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('fetch', 'build'): sys.exit(__doc__)
    cities = sys.argv[3:] or list(CITY)
    if sys.argv[1] == 'fetch': fetch(sys.argv[2], cities)
    else: [build(sys.argv[2], c) for c in cities]


if __name__ == '__main__': main()
