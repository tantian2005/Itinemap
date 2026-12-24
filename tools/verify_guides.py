# -*- coding: utf-8 -*-
"""Check every guide coordinate against OpenStreetMap (Nominatim, one request a second).

    python tools/verify_guides.py [ids to skip...]

Lines marked <<< are more than 350 m from what OpenStreetMap finds: look at them, and either fix the coordinate in
tools/guides.py or add a better query to Q. Large areas (parks, mountains) often match their centre, not the entrance.
"""
import json, math, time, urllib.request, urllib.parse, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guides import G
SKIP = set(a for a in sys.argv[1:])  # guide ids to skip
Q = {  # better queries where the display name is not what OSM calls it
 'taikoo': '大慈寺 成都', 'cd_east': '成都东站', 'leshan_st': '乐山站 四川', 'leshan': '乐山大佛', 'qingcheng': '青城山 前山',
 'sanxingdui': '三星堆博物馆', 'huanglongxi': '黄龙溪古镇', 'tfu': '成都天府国际机场',
 'grossmuenster': 'Grossmünster Zürich', 'luz_pier': 'Luzern Bahnhofquai Schiffsteg', 'vitznau': 'Vitznau Bahnhof',
 'int_ost': 'Interlaken Ost', 'grindelwald': 'Grindelwald Terminal', 'jungfraujoch': 'Jungfraujoch Bahnhof',
 'kleine': 'Kleine Scheidegg', 'lauterbrunnen': 'Staubbachfall', 'muerren': 'Mürren', 'zermatt': 'Zermatt Bahnhof',
 'gornergrat': 'Gornergrat Bahnhof', 'pilatus': 'Pilatus Kulm', 'schilthorn': 'Schilthorn', 'zrh': 'Zürich Flughafen Bahnhof',
 'zurich_hb': 'Zürich HB', 'kapell': 'Kapellbrücke', 'lion': 'Löwendenkmal', 'rigi': 'Rigi Kulm',
 'bm': 'British Museum, Great Russell Street', 'ng': 'National Gallery, Trafalgar Square', 'bigben': 'Elizabeth Tower, London',
 'chinatown': 'Chinatown, London', 'kgardens': 'Italian Gardens, Westminster', 'observatory': 'Royal Observatory, Greenwich',
 'cutty': 'Cutty Sark, Greenwich',
 'times': 'Times Square, Manhattan', 'battery': 'Battery Park, Manhattan', 'wtc': '9/11 Memorial', 'met': 'The Metropolitan Museum of Art',
 'union_dc': 'Union Station, Washington', 'wharf': 'Pier 39, San Francisco', 'ggb': 'Round House Cafe Golden Gate', 'painted': 'Alamo Square',
 'seligman': 'Seligman, Arizona', 'bellagio': 'Fountains of Bellagio', 'las': 'Harry Reid International Airport Terminal 1', 'portobello': 'Portobello Road Market', 'komachi': '小町通り 鎌倉', 'hasedera': '長谷寺 鎌倉', 'kix': '関西国際空港 第1ターミナル',
}
def km(a, b, c, d):
    r = math.pi / 180; x = (d - b) * r * math.cos((a + c) / 2 * r); y = (c - a) * r; return 6371 * math.hypot(x, y)
done = set()
for g in G:
    if g['id'] in SKIP: continue
    for pid, (nz, ne, loc, lat, lng, kind, *_ ) in g['places'].items():
        if kind == 'hotel' or (g['id'], pid) in done: continue
        done.add((g['id'], pid))
        q = Q.get(pid) or loc or nz
        url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 5})
        try:
            res = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'itinemap-guide-check/1.0'}), timeout=20))
        except Exception as e:
            print(g['id'], pid, 'ERR', e); time.sleep(1.2); continue
        if not res: print(f"{g['id']:8} {pid:14} NOTFOUND ({q})")
        else:
            best = min(res, key=lambda r: km(lat, lng, float(r['lat']), float(r['lon'])))
            d = km(lat, lng, float(best['lat']), float(best['lon']))
            print(f"{g['id']:8} {pid:14} {d*1000:7.0f} m  osm {float(best['lat']):.4f},{float(best['lon']):.4f}  {best['display_name'][:55]}{'  <<<' if d > .35 else ''}")
        time.sleep(1.15)
