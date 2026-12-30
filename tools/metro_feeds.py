# -*- coding: utf-8 -*-
"""Lines and stations of cities whose timetable Transitous has, as lib/metro/<city>-<date>.js: for choosing a line and its stations from a
list, and for drawing that ride, also without a network (METRO in index.html, part:3).

    python tools/metro_feeds.py fetch DIR [city…]   ask api.transitous.org for the lines around each city, keep the raw answers in DIR (not committed)
    python tools/metro_feeds.py names DIR [city…]   names in Chinese and Latin letters for stations written in another script (map tiles, OpenStreetMap)
    python tools/metro_feeds.py build DIR [city…]   raw answers in DIR → lib/metro/, with a report; prints the entries for METRO

Ask rarely, a few times a year: Transitous is run by volunteers (https://transitous.org/api/). tests.html checks that METRO and the files agree.
The timetables belong to the cities' transport companies: https://transitous.org/sources/
"""
import collections, datetime, glob, gzip, heapq, io, json, math, os, re, sys, time, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metro import OUT, metres, length, thin, encode, norm

API = 'https://api.transitous.org/api/experimental/map/routes'
# city: name in Chinese and English, middle, kilometres around it to keep, half the height and width of the box to ask for
CITY = {
    'par': ('巴黎', 'Paris', 48.86, 2.35, 32, .12, .2), 'lon': ('伦敦', 'London', 51.51, -.12, 45, .2, .4), 'man': ('曼彻斯特', 'Manchester', 53.48, -2.24, 25, .15, .22), 'edi': ('爱丁堡', 'Edinburgh', 55.95, -3.2, 20, .06, .15),
    'gla': ('格拉斯哥', 'Glasgow', 55.86, -4.26, 15, .06, .1), 'dub': ('都柏林', 'Dublin', 53.34, -6.26, 35, .12, .2), 'lys': ('里昂', 'Lyon', 45.76, 4.85, 25, .1, .15), 'mrs': ('马赛', 'Marseille', 43.3, 5.39, 15, .08, .1),
    'nce': ('尼斯', 'Nice', 43.7, 7.25, 15, .06, .1), 'bod': ('波尔多', 'Bordeaux', 44.84, -.58, 20, .12, .16), 'tls': ('图卢兹', 'Toulouse', 43.6, 1.44, 20, .1, .12), 'sxb': ('斯特拉斯堡', 'Strasbourg', 48.58, 7.75, 15, .08, .1),
    'mpl': ('蒙彼利埃', 'Montpellier', 43.61, 3.88, 15, .07, .1), 'bru': ('布鲁塞尔', 'Brussels', 50.85, 4.36, 20, .1, .15), 'anr': ('安特卫普', 'Antwerp', 51.21, 4.42, 20, .09, .13), 'lux': ('卢森堡', 'Luxembourg', 49.61, 6.14, 15, .05, .08),
    'ams': ('阿姆斯特丹', 'Amsterdam', 52.36, 4.9, 25, .09, .14), 'ber': ('柏林', 'Berlin', 52.52, 13.4, 45, .18, .33), 'muc': ('慕尼黑', 'Munich', 48.14, 11.57, 45, .13, .2), 'fra': ('法兰克福', 'Frankfurt', 50.11, 8.67, 40, .12, .17),
    'ham': ('汉堡', 'Hamburg', 53.56, 10.0, 45, .15, .25), 'cgn': ('科隆', 'Cologne', 50.94, 6.96, 35, .11, .15), 'dus': ('杜塞尔多夫', 'Düsseldorf', 51.23, 6.79, 30, .09, .12), 'nue': ('纽伦堡', 'Nuremberg', 49.45, 11.05, 25, .07, .1),
    'drs': ('德累斯顿', 'Dresden', 51.05, 13.74, 40, .08, .14), 'lej': ('莱比锡', 'Leipzig', 51.34, 12.38, 35, .08, .12), 'vie': ('维也纳', 'Vienna', 48.2, 16.37, 35, .12, .18), 'inn': ('因斯布鲁克', 'Innsbruck', 47.26, 11.4, 25, .05, .1),
    'grz': ('格拉茨', 'Graz', 47.07, 15.44, 15, .05, .07), 'zrh': ('苏黎世', 'Zurich', 47.38, 8.54, 30, .07, .1), 'gva': ('日内瓦', 'Geneva', 46.2, 6.14, 15, .06, .09), 'bsl': ('巴塞尔', 'Basel', 47.55, 7.59, 20, .07, .09),
    'brn': ('伯尔尼', 'Bern', 46.95, 7.44, 25, .05, .08), 'prg': ('布拉格', 'Prague', 50.08, 14.43, 20, .1, .17), 'bud': ('布达佩斯', 'Budapest', 47.5, 19.07, 30, .12, .17), 'waw': ('华沙', 'Warsaw', 52.23, 21.0, 35, .13, .17),
    'krk': ('克拉科夫', 'Kraków', 50.06, 19.96, 20, .07, .14), 'gdn': ('格但斯克', 'Gdańsk', 54.36, 18.62, 50, .08, .12), 'wro': ('弗罗茨瓦夫', 'Wrocław', 51.11, 17.02, 15, .07, .1), 'zag': ('萨格勒布', 'Zagreb', 45.8, 15.97, 15, .06, .12),
    'beg': ('贝尔格莱德', 'Belgrade', 44.8, 20.45, 15, .06, .1), 'sof': ('索非亚', 'Sofia', 42.69, 23.33, 20, .08, .12), 'otp': ('布加勒斯特', 'Bucharest', 44.43, 26.1, 20, .09, .12), 'ath': ('雅典', 'Athens', 37.97, 23.74, 30, .12, .18),
    'skg': ('塞萨洛尼基', 'Thessaloniki', 40.62, 22.95, 15, .05, .07), 'cph': ('哥本哈根', 'Copenhagen', 55.68, 12.55, 40, .14, .2), 'sto': ('斯德哥尔摩', 'Stockholm', 59.33, 18.05, 45, .13, .25), 'got': ('哥德堡', 'Gothenburg', 57.7, 11.97, 20, .08, .14),
    'osl': ('奥斯陆', 'Oslo', 59.92, 10.76, 30, .09, .2), 'bgo': ('卑尔根', 'Bergen', 60.36, 5.33, 20, .08, .1), 'hel': ('赫尔辛基', 'Helsinki', 60.19, 24.93, 40, .08, .2), 'tll': ('塔林', 'Tallinn', 59.43, 24.74, 12, .04, .08),
    'rix': ('里加', 'Riga', 56.95, 24.13, 15, .07, .12), 'svq': ('塞维利亚', 'Seville', 37.38, -5.98, 20, .07, .1), 'bio': ('毕尔巴鄂', 'Bilbao', 43.3, -2.95, 25, .12, .13), 'flr': ('佛罗伦萨', 'Florence', 43.78, 11.23, 15, .05, .08),
    'nap': ('那不勒斯', 'Naples', 40.85, 14.25, 20, .07, .12), 'trn': ('都灵', 'Turin', 45.07, 7.67, 15, .08, .1), 'goa': ('热那亚', 'Genoa', 44.41, 8.93, 15, .04, .07), 'cta': ('卡塔尼亚', 'Catania', 37.51, 15.08, 15, .04, .05),
    'tyo': ('东京', 'Tokyo', 35.69, 139.75, 62, .16, .24), 'sel': ('首尔', 'Seoul', 37.55, 126.98, 55, .2, .35), 'pus': ('釜山', 'Busan', 35.17, 129.06, 50, .15, .2), 'tae': ('大邱', 'Daegu', 35.87, 128.6, 35, .09, .14),
    'kmj': ('熊本', 'Kumamoto', 32.8, 130.72, 10, .04, .06), 'hkg': ('香港', 'Hong Kong', 22.35, 114.13, 35, .17, .24), 'izm': ('伊兹密尔', 'İzmir', 38.42, 27.14, 30, .15, .15), 'ank': ('安卡拉', 'Ankara', 39.93, 32.8, 30, .1, .2),
    'tlv': ('特拉维夫', 'Tel Aviv', 32.07, 34.8, 20, .08, .08), 'cai': ('开罗', 'Cairo', 30.05, 31.25, 35, .16, .22), 'bos': ('波士顿', 'Boston', 42.35, -71.08, 25, .14, .18), 'phl': ('费城', 'Philadelphia', 39.96, -75.15, 30, .1, .17),
    'was': ('华盛顿', 'Washington', 38.9, -77.04, 50, .2, .4), 'mia': ('迈阿密', 'Miami', 25.78, -80.22, 20, .13, .15), 'atl': ('亚特兰大', 'Atlanta', 33.77, -84.38, 30, .17, .14), 'chi': ('芝加哥', 'Chicago', 41.88, -87.7, 35, .2, .2),
    'sea': ('西雅图', 'Seattle', 47.6, -122.32, 45, .25, .2), 'pdx': ('波特兰', 'Portland', 45.52, -122.68, 35, .12, .3), 'sfo': ('旧金山', 'San Francisco', 37.72, -122.3, 80, .3, .35), 'lax': ('洛杉矶', 'Los Angeles', 34.02, -118.25, 60, .25, .4),
    'san': ('圣迭戈', 'San Diego', 32.75, -117.1, 30, .21, .15), 'hnl': ('檀香山', 'Honolulu', 21.35, -157.97, 25, .06, .12), 'yul': ('蒙特利尔', 'Montreal', 45.52, -73.63, 35, .13, .2), 'yvr': ('温哥华', 'Vancouver', 49.24, -123.0, 30, .1, .25),
    'yyc': ('卡尔加里', 'Calgary', 51.05, -114.07, 25, .12, .15), 'scl': ('圣地亚哥', 'Santiago', -33.46, -70.65, 25, .15, .15), 'syd': ('悉尼', 'Sydney', -33.85, 151.1, 45, .2, .25), 'mel': ('墨尔本', 'Melbourne', -37.83, 145.0, 50, .2, .25),
    'ool': ('黄金海岸', 'Gold Coast', -28.0, 153.4, 25, .12, .08), 'cbr': ('堪培拉', 'Canberra', -35.25, 149.13, 15, .07, .05), 'adl': ('阿德莱德', 'Adelaide', -34.93, 138.58, 15, .06, .09),
}
# cities with too much in one box: asked in 2 × 2 parts from farther away, which leaves out most trams, so these little boxes ask for them close up
BIG = {
    'par': '48.755,2.36,48.80,2.42 48.93,2.32,48.965,2.37 48.826,2.27,48.84,2.295 48.90,2.48,48.92,2.52 48.785,2.25,48.81,2.30 48.75,2.26,48.77,2.31 48.72,2.25,48.735,2.28 48.885,2.23,48.90,2.26',
    'lon': '51.37,-0.11,51.38,-0.09', 'sfo': '37.76,-122.43,37.80,-122.39', 'syd': '-33.89,151.19,-33.86,151.215 -33.83,150.99,-33.80,151.02', 'hkg': '22.38,113.96,22.41,113.98 22.43,114.0,22.47,114.035', 'yul': '', 'sel': '',
}
# the line's name in the timetable → kind and name here; the first pattern that fits counts, None leaves it out. Kinds not listed: subway, tram and cable
# as Transitous says, trains only where a pattern names them
S = [(r'S ?\d+[A-Z]?', 'train', None)]
HK = {'AEL': '機場快線', 'DRL': '迪士尼線', 'EAL': '東鐵線', 'ISL': '港島線', 'KTL': '觀塘線', 'SIL': '南港島線', 'TCL': '東涌線', 'TKL': '將軍澳線', 'TML': '屯馬線', 'TWL': '荃灣線'}
TK = {'JY': '山手線', 'JK': '京浜東北線', 'JC': '中央快速線', 'JB': '総武線', 'JA': '埼京線', 'JS': '湘南新宿ライン', 'JE': '京葉線', 'JO': '横須賀・総武快速線', 'JN': '南武線', 'JM': '武蔵野線', 'JJ': '常磐快速線', 'JL': '常磐緩行線', 'JT': '東海道線',
      'U': 'ゆりかもめ', 'R': 'りんかい線', 'TX': 'つくばエクスプレス', 'MO': '東京モノレール', 'IN': '京王井の頭線', 'TY': '東急東横線', 'ME': '東急目黒線', 'DT': '東急田園都市線', 'OM': '東急大井町線', 'IK': '東急池上線', 'TM': '東急多摩川線',
      'OH': '小田急小田原線', 'TS': '東武スカイツリーライン', 'TJ': '東武東上線'}
TK2 = {'Keiō Line': '京王線', 'Keikyū Main Line': '京急本線', 'Keikyū Airport Line': '京急空港線', 'Keisei Main Line': '京成本線', 'Keisei Oshiage Line': '京成押上線', 'Seibu Shinjuku Line': '西武新宿線', 'Seibu Ikebukuro Line': '西武池袋線'}  # one letter code for several lines
LINES = {
    'par': [('REGIONAL_RAIL:([ABCDE])', 'train', r'RER \1'), ('REGIONAL_RAIL:([HJKLNPRU])', 'train', None), ('TRAM:ORLYVAL', 'train', 'Orlyval')],
    'lon': [('SUBWAY:.*', 'subway', None), ('REGIONAL_RAIL:DLR', 'subway', 'DLR'), ('REGIONAL_RAIL:Elizabeth line', 'subway', 'Elizabeth'), ('REGIONAL_RAIL:(Lioness|Mildmay|Windrush|Weaver|Suffragette|Liberty)', 'train', None), ('TRAM:.*', 'tram', 'Tram')],
    'man': [(r'TRAM:(\w+) Line', 'tram', r'\1')], 'edi': [('TRAM:.*', 'tram', 'Tram')], 'gla': [('TRAM:SUB', 'subway', 'Subway')], 'dub': [('REGIONAL_RAIL:DART', 'train', None)],
    'lys': [('TRAM:(RX)', 'train', 'Rhônexpress'), ('TRAM:TS', None, None)], 'cph': [('SUBURBAN:(A|B|Bx|C|E|F|H)', 'train', None), ('TRAM:L', None, None)],
    'cgn': S, 'dus': S + [(r'SUBWAY:E', None, None), (r'TRAM:E\d+', None, None)], 'ber': S, 'muc': S + [('SUBWAY:U', None, None), (r'TRAM:\d+/\d+', None, None)], 'fra': S, 'ham': S, 'nue': S + [(r'TRAM:(?!(?:4|5|6|7|8|10|11)$).*', None, None)], 'drs': S + [('TRAM:98B', None, None)], 'lej': S,
    'vie': S + [('TRAM:BB', 'tram', 'Badner Bahn')], 'inn': S, 'grz': [('TRAM:3/5', None, None), ('FUNICULAR:SBL', None, None), ('FUNICULAR:SBB', 'cable', 'Schloßbergbahn')], 'zrh': S + [('TRAM:E', None, None), ('FUNICULAR:23', 'cable', 'Dolderbahn'), ('FUNICULAR:24', 'cable', 'Polybahn'), ('FUNICULAR:25', 'cable', 'Rigiblick')], 'bsl': S, 'brn': S + [('FUNICULAR:2350', 'cable', 'Marzilibahn'), ('FUNICULAR:2351', 'cable', 'Gurtenbahn')],
    'prg': [('FUNICULAR:LD', 'cable', 'Petřín'), (r'TRAM:9\d', None, None)], 'bud': [(r'SUBURBAN:H\d', 'train', None), (r'TRAM:(.*❆|KT01|14-41|4-6|.*A)', None, None)], 'waw': [(r'SUBURBAN:S\d+', 'train', None)], 'krk': [('TRAM:6\\d', None, None)], 'gdn': [(r'SUBURBAN:S\d', 'train', None)],
    'anr': [('TRAM:[AF]\\d+', None, None)], 'ams': [('SUBWAY:Metro ipv.*', None, None)], 'got': [('TRAM:X', None, None)], 'zag': [('TRAM:3[1-5]', None, None), ('FUNICULAR:.*', 'cable', 'Uspinjača')], 'sto': [(r'REGIONAL_RAIL:(4[0138])', 'train', None)],
    'osl': [(r'REGIONAL_RAIL:([LR]\d+)', 'train', None)], 'hel': [('SUBURBAN:[A-Z]', 'train', None), (r'SUBWAY:M\dB', None, None), (r'TRAM:(\d*[HNT])', None, None)],
    'bio': [('SUBWAY:.*', 'subway', 'Metro'), ('FUNICULAR:FE', 'cable', 'Larreineta'), ('FUNICULAR:.*', 'cable', 'Artxanda'), ('TRAM:TR', 'tram', 'Tranvía')], 'flr': [(r'TRAM:(T\d).*', 'tram', r'\1')], 'nap': [('SUBURBAN:.*', None, None)], 'trn': [('SUBWAY:M1', 'subway', None), (r'TRAM:16 (C.)', 'tram', r'16\1'), ('FUNICULAR:79', 'cable', 'Superga')],
    'goa': [('SUBWAY:.*', 'subway', 'Metro'), ('AERIAL_LIFT:.*', None, None), ('FUNICULAR:FGR', 'cable', 'Granarolo'), ('FUNICULAR:FRI', 'cable', 'Righi'), ('FUNICULAR:MGA', 'cable', 'Sant’Anna')], 'cta': [('SUBWAY:.*', 'subway', 'Metro')],
    'izm': [('TRAM:Konak.*', 'tram', 'Konak'), ('TRAM:Karş.*', 'tram', 'T1'), ('TRAM:Çiğli.*', 'tram', 'T3')], 'ank': [(r'SUBWAY:(\w\d)-[DG]', 'subway', r'\1'), (r'TRAM:(\w\d)-[DG]', 'subway', r'\1')], 'kmj': [(r'TRAM:(\w) route', 'tram', r'\1')],
    'hkg': [(f'SUBWAY:{k}', 'subway', v) for k, v in HK.items()] + [(r'TRAM:(\d+)P', None, None)],
    'sel': [(r'SUBWAY:서울(\d)호선', 'subway', r'\1')] + [('SUBWAY:' + a, 'subway', b) for a, b in (('경강선', '京江线'), ('경의중앙선', '京义中央线'), ('경춘선', '京春线'), ('공항철도', '机场铁路'), ('김포도시철도', '金浦都市铁道'), ('서해선', '西海线'), ('수인분당선', '水仁盆唐线'), ('신분당선', '新盆唐线'), ('우이신설경전철', '牛耳新设线'), ('의정부경전철', '议政府轻轨'), ('용인경전철', '龙仁轻轨'), ('신림선', '新林线'), (r'인천1호선', '仁川1'), (r'인천2호선', '仁川2'), ('GTX-?A.*', 'GTX-A'))] + [('SUBWAY:.*', 'subway', '?'), ('TRAM:.*', None, None)],
    'pus': [(r'SUBWAY:부산(\d)호선', 'subway', r'\1'), ('SUBWAY:동해선', 'subway', '东海线'), ('SUBWAY:부산김해경전철', 'subway', '釜山金海轻轨'), ('TRAM:.*', None, None)], 'tae': [(r'SUBWAY:대구(\d)호선', 'subway', r'\1'), ('TRAM:.*', None, None)],
    'tyo': [('SUBWAY:([ACEFGHIMNSTYZ])', 'subway', None), ('SUBWAY:Mb', 'subway', 'M'), ('SUBWAY:NT', 'subway', '日暮里・舎人ライナー'), ('SUBWAY:.*', None, None), ('TRAM:SA', 'tram', '都電荒川線'), ('TRAM:SG', 'tram', '東急世田谷線'), ('TRAM:.*', None, None)] + [(f'(REGIONAL_RAIL|OTHER):{k}', 'train', v) for k, v in TK.items()],
    'bos': [(r'SUBWAY:(\w+) Line', 'subway', r'\1'), ('TRAM:([BCDE])', 'tram', r'Green \1'), ('TRAM:(Mattapan) Line', 'tram', r'\1')], 'phl': [('SUBWAY:.*', 'subway', None)],
    'was': [('SUBWAY:' + a, 'subway', b) for a, b in (('B', 'Blue'), ('G', 'Green'), ('O', 'Orange'), ('R', 'Red'), ('S', 'Silver'), ('Y', 'Yellow'))], 'mia': [('TRAM:MMO', 'tram', 'Metromover'), ('TRAM:MMI', 'tram', 'Metromover'), ('TRAM:.*', None, None)],
    'atl': [('SUBWAY:BLUE', 'subway', 'Blue'), ('SUBWAY:GOLD', 'subway', 'Gold'), ('SUBWAY:GREEN', 'subway', 'Green'), ('SUBWAY:RED', 'subway', 'Red'), ('TRAM:.*', 'tram', 'Streetcar')], 'chi': [(r'SUBWAY:(\w+) Line', 'subway', r'\1')],
    'sea': [(r'TRAM:(\d) Line', 'tram', r'\1'), ('TRAM:First.*', 'tram', 'First Hill'), ('TRAM:South.*', 'tram', 'South Lake Union')], 'pdx': [(r'TRAM:MAX (\w+) Line', 'tram', r'\1'), (r'TRAM:([AB])', 'tram', 'Streetcar \\1'), ('TRAM:NS', 'tram', 'Streetcar NS'), ('AERIAL_LIFT:.*', 'cable', 'Aerial Tram')],
    'sfo': [('SUBWAY:Grey.*', 'subway', 'OAK Airport'), (r'SUBWAY:(\w+)-[NS]', 'subway', r'BART \1'), ('REGIONAL_RAIL:(Local Weekday|Local Weekend)', 'train', 'Caltrain'), ('FUNICULAR:PH', 'cable', 'Powell–Hyde'), ('FUNICULAR:PM', 'cable', 'Powell–Mason'), ('FUNICULAR:CA', 'cable', 'California')],
    'lax': [(r'(SUBWAY|TRAM):Metro (\w) Line', None, r'\2')], 'hnl': [('SUBWAY:.*', 'subway', 'Skyline')], 'yul': [('TRAM:.*', 'subway', 'REM')], 'yvr': [(r'SUBWAY:(\w+) Line', 'subway', r'\1')], 'yyc': [('TRAM:201', 'tram', 'Red'), ('TRAM:202', 'tram', 'Blue')],
    'scl': [('TRAM:.*', None, None)], 'syd': [(r'REGIONAL_RAIL:T\d', 'train', None), ('TRAM:LX', None, None)], 'mel': [('SUBWAY:Flemington Racecourse', 'train', 'Flemington'), ('SUBWAY:.*', 'train', None)], 'cbr': [('TRAM:(1)', 'tram', None), ('TRAM:.*', None, None)], 'adl': [('TRAM:BTANIC', 'tram', 'Botanic'), ('TRAM:GLNELG', 'tram', 'Glenelg'), ('TRAM:.*', None, None)],
    'tll': [(r'TRAM:T(\d)', 'tram', r'\1')], 'svq': [], 'cai': [('SUBWAY:M?(\\d)', 'subway', r'\1')], 'ool': [('TRAM:L1', 'tram', 'G')],
}
# lines whose trains run on over another company's tracks under the same name: their own ends
COL = {  # the feed names no colours: those of the companies' own maps
    'lon': {'Bakerloo': 'b36305', 'Central': 'e32017', 'Circle': 'ffd300', 'District': '00782a', 'Hammersmith & City': 'f3a9bb', 'Jubilee': 'a0a5a9', 'Metropolitan': '9b0056', 'Piccadilly': '003688', 'Victoria': '0098d4', 'Waterloo & City': '95cdba', 'DLR': '00a4a7'},
    'sel': {'1': '0052a4', '2': '00a84d', '3': 'ef7c1c', '4': '00a5de', '5': '996cac', '6': 'cd7c2f', '7': '747f00', '8': 'e6186c', '9': 'bdb092'},
}
NOT = {  # stations these lines never reach: their trains change into another line on the way
    'lon': {'Circle': 'Aldgate East|Whitechapel|Stepney Green|Mile End|Bow Road|Bromley-by-Bow|West Ham|Plaistow|Upton Park|East Ham|Barking|West Kensington|Barons Court|Hammersmith (Dist&Picc Line)|Ravenscourt Park|Stamford Brook|Turnham Green|Chiswick Park|Acton Town|Ealing Common|Ealing Broadway|Earl\'s Court',
            'Hammersmith & City': 'Upney|Becontree|Dagenham Heathway|Dagenham East|Elm Park|Hornchurch|Upminster Bridge|Upminster'},
}
ENDS = {'tyo': {'A': ('西馬込', '押上'), 'C': ('代々木上原', '北綾瀬'), 'F': ('和光市', '渋谷'), 'H': ('中目黒', '北千住'), 'I': ('目黒', '西高島平'), 'N': ('目黒', '赤羽岩淵'), 'S': ('新宿', '本八幡'), 'T': ('中野', '西船橋'), 'Y': ('和光市', '新木場'), 'Z': ('渋谷', '押上'),
                'りんかい線': ('新木場', '大崎'), 'G': ('渋谷', '浅草'), '東急大井町線': ('大井町', '溝の口'),
                '中央快速線': ('東京', '高尾'), '埼京線': ('大崎', '大宮', '川越'), '小田急小田原線': ('新宿', '本厚木'), '常磐緩行線': ('綾瀬', '取手'), '常磐快速線': ('上野', '取手'), '東急東横線': ('渋谷', '横浜'), '東急目黒線': ('目黒', '日吉'), '東急田園都市線': ('渋谷', '中央林間'),
                '東武スカイツリーライン': ('浅草', '押上', '東武動物公園'), '東武東上線': ('池袋', '川越市'), '京葉線': ('東京', '蘇我'), '横須賀・総武快速線': ('大船', '千葉'), '京浜東北線': ('大宮', '大船'), '総武線': ('三鷹', '千葉'), '武蔵野線': ('府中本町', '西船橋'), '南武線': ('川崎', '立川'),
                '湘南新宿ライン': ('大宮', '大船'), '東海道線': ('東京', '大船'), '京王線': ('新宿', '京王八王子', '高尾山口'), '京急本線': ('泉岳寺', '浦賀'), '京急空港線': ('京急蒲田', '羽田空港第1・第2ターミナル'), '京成本線': ('京成上野', '成田空港'), '京成押上線': ('押上', '青砥'),
                '西武池袋線': ('池袋', '所沢'), '西武新宿線': ('西武新宿', '本川越'), 'つくばエクスプレス': ('秋葉原', 'つくば')}}
FOREIGN = ('tyo', 'sel', 'pus', 'tae', 'hkg', 'ath', 'skg', 'tlv')  # their stations' names are looked up in the map tiles
LOCAL = {'tyo', 'kmj', 'sof'}  # asked for in the local language as well, for the names on the signs
NIGHT = re.compile(r'N\d+')
KIND = {'SUBWAY': 'subway', 'TRAM': 'tram', 'FUNICULAR': 'cable', 'AERIAL_LIFT': 'cable', 'CABLE_CAR': 'cable'}
# what a station's name drags along: the city, the kind of stop, a platform
HOME = {'ber': '', 'fra': r'Frankfurt \(Main\)', 'cgn': 'Köln', 'dus': 'D-|Düsseldorf', 'nue': 'Nürnberg', 'drs': 'Dresden', 'lej': 'Leipzig,?', 'vie': 'Wien', 'inn': 'Innsbruck', 'grz': 'Graz', 'zrh': 'Zürich,', 'gva': 'Genève,', 'bsl': 'Basel,', 'brn': 'Bern,', 'anr': 'Antwerpen', 'ams': 'Amsterdam,', 'got': 'Göteborg', 'lux': 'Luxembourg,', 'waw': 'Warszawa'}
KEEP = re.compile(r'(Hbf|Hauptbahnhof|Bahnhof|Bf|HB|SBB|Bad Bf|Süd|Nord|West|Ost|Mitte|Messe|Flughafen|Airport|Central|Centraal|Centralstation|Station|Berchem|Zuid|Noord|Gare|Cornavin|Zentrum|Neustadt|Zoo|Stadion|Lotnisko|Zachodnia|Centralna|Wschodnia|Gdańska)\b')
UPPER = {'nap', 'cta', 'ank', 'mia', 'atl', 'hnl', 'yul', 'izm', 'cai'}


def clean(c, n):
    n = re.sub(r'\s+', ' ', re.sub('[„“”]', '', n)).strip()
    n = re.sub(r'\s*\((?:Berlin|London|Tram|Metro|Metro/?Tren|Manchester Metrolink|Edinburgh Trams|Southport|Streetcar|M\d|Free Fare Zone|Krzyżówka|\w+ Line|Blue|Red|Green|Brown|Pink|Orange|Purple|Yellow)[^)]*\)', '', n)
    if c in ('chi', 'sel', 'pus', 'tae', 'ath'): n = re.sub(r'\s*\([^)]*\)$', '', n)
    if c == 'ber': n = re.sub(r'^(?:S\+U|S|U) (?=\S)', '', n)
    if HOME.get(c):
        m = re.match(f'(?:{HOME[c]}) ?', n)
        if m and len(n) > m.end() and not KEEP.match(n[m.end():]) or c == 'dus' and n.startswith('D-') and not KEEP.match(n[2:]): n = n[m.end():]
        elif m and c == 'dus' and n.startswith('D-'): n = 'Düsseldorf ' + n[2:]
        n = re.sub(r'^(Antwerpen|Köln|Leipzig|Göteborg|Zürich), ', r'\1 ', n)
    if c == 'tyo': n = re.sub(r'(?<=[\u3040-\u30ff\u3400-\u9fff々）)〉])\s+[A-Za-z\u00c0-\u017f].*$', '', n)  # 新宿 Shinjuku
    if c == 'tyo': n = re.sub(r'〈.*?〉', '', n)
    if c == 'mel': n = re.sub(r'^(?:D?\d+[A-Za-z]?-)|\s*#\w+$', '', n)
    if c == 'adl': n = re.sub(r'^Stop \w+ ', '', n)
    if c == 'yyc': n = re.sub(r'^[NSEW]B ', '', n)
    if c == 'gdn': n = re.sub(r' \d\d$', '', n)
    if c == 'hnl': n = re.sub(r'^\S+ (?=\S+ \S+)', '', n) if len(n.split()) > 2 else n
    if c == 'trn': n = re.sub(r'^(?:Fermata (?:ST)?\d+ - |Metro )', '', n)
    if c == 'yul': n = re.sub(r'^station (?!Centrale)', '', n, flags=re.I)
    if c == 'cph': n = re.sub(r' St\.?$', '', n)
    if c == 'sto': n = re.sub(r' (?:T-bana|station)$', '', n)
    if c == 'hel': n = re.sub(r'\s*\(M\)$', '', n)
    n = re.sub(r'\s+(?:SPT Subway|Underground|Railway|Rail|MAX|CTrain|Metromover|DLR|MARTA|Metro|İSTASYONU \d|İSTASYONU)?\s*(?:Station(?: (?:In|Out)bound)?|Tram Stop|İSTASYONU ?\d?)$', '', n, flags=re.I) if not re.search(r'(?:Central|Union|Grand|Main|Penn|Flinders Street|Southern Cross) Station$', n) or c in ('syd', 'lon') else n
    n = re.sub(r'\s+İSTASYONU ?\d?$| Platform \d$', '', n)
    if n.isupper() and len(n) > 3 and (c in UPPER or c == 'atl' or c == 'trn'):
        low = (lambda s: s.replace('İ', 'i').replace('I', 'ı').lower()) if c in ('ank', 'izm') else str.lower
        n = re.sub(r"[^\W\d_]+(?:['’][^\W\d_]+)?", lambda m: m[0][0] + low(m[0][1:]), n)
        if c == 'yul': n = re.sub(r'(?<=[ -])(De|Du|Des|La|Le|L|D|Of|Sur)(?=[\' ’-])', lambda m: m[0].lower(), n)
    return n.strip(' ,-') or None


def ask(d, c, lg, box, zoom):
    f = os.path.join(d, f"{c}{'-' + lg if lg else ''}@{','.join(f'{x:.3f}' for x in box)}@{zoom}.json")
    if os.path.exists(f): return
    u = f"{API}?min={box[0]:.4f},{box[1]:.4f}&max={box[2]:.4f},{box[3]:.4f}&zoom={zoom}" + (f'&language={lg}' if lg else '')
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'itinemap', 'Accept-Encoding': 'gzip'}), timeout=90).read()
            b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
            if b'"routes"' in b[:200]:
                with open(f, 'wb') as h: h.write(b)
            return
        except OSError as e:
            err = e
            if getattr(e, 'code', 0) == 422:  # too much for one answer
                y, x = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                for q in ((box[0], box[1], y, x), (box[0], x, y, box[3]), (y, box[1], box[2], x), (y, x, box[2], box[3])): ask(d, c, lg, q, zoom)
                return
            time.sleep(3)
    print('  !', c, box, err)


def home(c, L, stop):
    """only a line that comes into the middle of the city is the city's: its trains lead to the neighbours' lines too"""
    _, _, la, lo, _, h, w = CITY[c]
    return any(abs(stop[x][0] - la) <= h and abs(stop[x][1] - lo) <= w for k in L['e'] for x in k)


def boxes(d, c):
    """what has been asked for: [(box, zoom)]"""
    for f in glob.glob(os.path.join(d, c + '*@*@*.json')):
        _, b, z = os.path.basename(f)[:-5].split('@'); yield tuple(map(float, b.split(','))), int(z)


def fetch_city(d, c):
    """an answer holds only the pieces of a line inside its box: go on from where a line leaves it, until the lines are whole"""
    zh, en, la, lo, keep, h, w = CITY[c]; lgs = ['en'] + ([''] if c in LOCAL else [])
    if c in BIG:
        first = [((la - h + h * i, lo - w + w * j, la - h + h * (i + 1), lo - w + w * (j + 1)), 9) for i in (0, 1) for j in (0, 1)] + [(tuple(map(float, b.split(','))), 14) for b in BIG[c].split()]
    else: first = [((la - h, lo - w, la + h, lo + w), 14)]
    for b, z in first:
        for lg in lgs: ask(d, c, lg, b, z)
    for turn in range(8):
        lines, stop = read(d, c); had = list(boxes(d, c)); new = {}
        for (kind, name), L in lines.items():
            if not home(c, L, stop): continue
            z = 14 if kind in ('tram', 'cable') else 9; H, V = (.05, .08) if z == 14 else (.15, .22)
            for (_, n), (m, e) in L['run'].items():
                if len(e) >= n - 1 or m: continue
                A, B = {a for a, b in e}, {b for a, b in e}
                for s in A ^ B:
                    y, x = stop[s][:2]
                    if metres((la, lo), (y, x)) > keep * 1000: continue
                    if any(b[0] <= y <= b[2] and b[1] <= x <= b[3] and q >= z for b, q in had + [k for k in new]): continue
                    new[(y - H, x - V, y + H, x + V), z] = 1
        if not new: break
        for b, z in new:
            for lg in lgs: ask(d, c, lg, b, z)
    return c, len(list(boxes(d, c))), turn, len(new)


def fetch(d, cs):
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(d, exist_ok=True)
    with ProcessPoolExecutor(3) as e:
        for x in e.map(fetch_city, [d] * len(cs), cs): print(*x, flush=True)


def pois(X, Y):
    """stations and stops in one map tile, with their names in every language: [(lat, lng, {tag: value})]"""
    from people_movers import get, varints, fields, Z
    if not hasattr(pois, 'u'): pois.u = json.loads(get('https://tiles.openfreemap.org/planet'))['tiles'][0]
    out = []
    for f, v in fields(get(pois.u.replace('{z}', str(Z)).replace('{x}', str(X)).replace('{y}', str(Y)))):
        if f != 3: continue
        L = list(fields(v))
        if next(x for k, x in L if k == 1) != b'poi': continue
        K = [x.decode() for k, x in L if k == 3]; V = [next((y.decode() if h == 1 else y for h, y in fields(x)), None) for k, x in L if k == 4]; size = next((x for k, x in L if k == 5), 4096)
        for k, x in L:
            if k != 2: continue
            q = dict(fields(x)); t = list(varints(q.get(2, b''))); p = {K[a]: V[b] for a, b in zip(t[::2], t[1::2])}
            if p.get('class') != 'railway': continue
            g = list(varints(q[4])); u = lambda n: n >> 1 ^ -(n & 1)
            out.append((math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (Y + u(g[2]) / size) / 2 ** Z)))), (X + u(g[1]) / size) / 2 ** Z * 360 - 180, p))
    return out


def names(d, cs):
    from concurrent.futures import ThreadPoolExecutor
    pois(0, 0); os.makedirs(os.path.join(d, 'names'), exist_ok=True)
    for c in cs:
        if c not in FOREIGN: continue
        with open(glob.glob(os.path.join(OUT, c + '-*.js'))[0], encoding='utf-8') as h: D = json.loads(re.search(r'metroData\((.*)\);', h.read(), re.S)[1])
        n = 2 ** 14; at = lambda s: (int((s[1] + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(s[0]))) / math.pi) / 2 * n))
        T = sorted({(x + i, y + j) for s in D['S'] for x, y in [at(s)] for i in (-1, 0, 1) for j in (-1, 0, 1) if at((s[0] - j * .004, s[1] + i * .005)) == (x + i, y + j)})
        with ThreadPoolExecutor(6) as e: P = [p for t in e.map(lambda t: pois(*t), T) for p in t]
        res = {}; none = []
        for s in D['S']:
            best = None
            for y, x, p in P:
                m = metres(s, (y, x))
                if m > 700: continue
                same = bool({norm(z) for z in s[2:]} & {norm(re.sub(r'(역|駅|站)$', '', str(v))) for k, v in p.items() if k.startswith('name') and v})
                if not same and (m > 180 or p.get('subclass') == 'tram_stop'): continue
                zh = p.get('name:zh-Hant') if c == 'hkg' else p.get('name:zh-Hans')
                q = (not same, not (zh or p.get('name:zh')), p.get('subclass') == 'tram_stop', m)
                if best is None or q < best[0]: best = (q, zh or p.get('name:zh'), p.get('name:en') or p.get('name_int'))
            if best: res[s[2]] = [re.sub(r'(?:港鐵)?[站駅]$', '', best[1].split(';')[0]) if best[1] else None, best[2] and re.sub(r'\s+(?:metro |subway )?station$', '', best[2], flags=re.I)]
            else: none.append(s[2])
        with open(os.path.join(d, 'names', c + '.json'), 'w', encoding='utf-8') as h: json.dump(res, h, ensure_ascii=False, indent=0)
        print(c, len(D['S']), 'stations,', sum(bool(v[0]) for v in res.values()), 'with a Chinese name,', sum(bool(v[1]) for v in res.values()), 'with an English one; not found:', none[:12], flush=True)


GREEK = dict(zip('αβγδεζηθικλμνξοπρστυφχψως', 'a v g d e z i th i k l m n x o p r s t y f ch ps o s'.split()))
ALSO = {'Ж.к. Бъкстон': ['Buxton'], 'Ул. Милин камък': ['Milin Kamak'], '부산진역': ['釜山鎮', 'Busanjin']}


def latin(n):
    import unicodedata
    t = ''.join(x for x in unicodedata.normalize('NFD', n.lower()) if not unicodedata.combining(x)); t = re.sub('([αεη])υ(?=[πτκσξφχθψς]|$)', r'\1f', t).replace('ου', 'ou').replace('αυ', 'av').replace('ευ', 'ev').replace('μπ', 'b').replace('γγ', 'ng').replace('γκ', 'gk')
    return re.sub(r'(?<![^\W\d_])[^\W\d_]', lambda m: m[0].upper(), ''.join(GREEK.get(x, x) for x in t))


def dec(s, k):
    out, i, x, y = [], 0, 0, 0
    while i < len(s):
        v = []
        for _ in 'ab':
            r = t = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 31) << t; t += 5
                if b < 32: break
            v.append(~(r >> 1) if r & 1 else r >> 1)
        x += v[0]; y += v[1]; out.append((x / 10 ** k, y / 10 ** k))
    return out


def which(c, mode, short, long):
    name = (short or long or '').strip()
    if NIGHT.fullmatch(name) and c not in ('fra',): return None
    if c == 'tyo':
        for k, v in TK2.items():
            if long and long.endswith(k): return 'train', v
    for rx, kind, to in LINES.get(c, []):
        m = re.fullmatch(rx if ':' in rx else r'(?:SUBURBAN|REGIONAL_RAIL):(?:' + rx + ')', f'{mode}:{name}')
        if m:
            if kind is None and to is None: return None
            return kind or KIND[mode], m.expand(to) if to else name.replace(' ', '') if ':' not in rx else name
    return (KIND[mode], name) if mode in KIND and name else None


def read(d, c):
    """every answer about the city in one: {(kind, line): [colour, {(stop, stop): [times, track]}, patterns]}, {stop: (lat, lng, {language: name}, parent)}"""
    lines, stop = {}, {}
    for f in sorted(glob.glob(os.path.join(d, c + '*.json'))):
        lg = 'en' if f'{c}-en' in f else 'zh' if f'{c}-zh' in f else ''
        with open(f, encoding='utf-8') as h: j = json.load(h)
        if 'routes' not in j: continue
        P = j['stops']; K = None
        for r in j['routes']:
            if r['mode'] not in KIND and r['mode'] not in ('SUBURBAN', 'REGIONAL_RAIL', 'OTHER'): continue
            W = [which(c, r['mode'], t.get('shortName', ''), t.get('longName', '')) for t in r['transitRoutes']]; w = next(filter(None, W), None)
            if not w: continue
            mixed = len(set(W)) > 1  # a train that goes on as another line: its stops belong to both, nobody says where one ends
            for s in r['segments']:
                for i in (s['from'], s['to']):
                    p = P[i]; stop.setdefault(p['stopId'], [p['lat'], p['lon'], {}, p.get('parentId') or p['stopId']])[2][lg] = p['name']
            if lg != 'en': continue
            L = lines.setdefault(w, {'col': collections.Counter(), 'e': {}, 'run': {}})
            R = L['run'].setdefault((r['routeIdx'], r['numStops']), [mixed, set()])  # an answer holds only the pieces inside its box
            for t, x in zip(r['transitRoutes'], W):
                if t.get('color') and x == w: L['col'][t['color'].lower()] += 1
            for s in r['segments']:
                a, b = P[s['from']], P[s['to']]; k = (a['stopId'], b['stopId'])
                if k in R[1]: continue
                R[1].add(k); g = j['polylines'][s['polyline']]['polyline'] if s.get('polyline') is not None else None
                L['e'].setdefault(k, []).append((r['pathSource'] == 'NONE', g and g['points'], g and g.get('precision')))
    return lines, stop


def near_of(kept):
    A = collections.defaultdict(set)
    for a, b in kept: A[a].add(b); A[b].add(a)
    return A


def reach(A, s):
    part, todo = {s}, [s]
    while todo:
        for t in A[todo.pop()]:
            if t not in part: part.add(t); todo.append(t)
    return part


def build(d, c, date):
    zh, en, la, lo, keep, *_ = CITY[c]; lines, stop = read(d, c); mid = (la, lo)
    extra = {}
    f = os.path.join(d, 'names', c + '.json')
    if os.path.exists(f):
        with open(f, encoding='utf-8') as h: extra = json.load(h)
    # platforms → stations: the same parent, or the same name close by
    G, of = [], {}; byname = collections.defaultdict(list); parent = {}
    for i, (y, x, N, par) in sorted(stop.items()):
        n = clean(c, N.get('', '') or N.get('en', '')) if N else None
        if not n or metres(mid, (y, x)) > keep * 1000 or 'turnback' in n: continue
        g = parent.get(par)
        if g is None:
            g = next((k for k in byname[norm(n)] if metres(G[k]['p'][0], (y, x)) < 450), None)
        if g is None: g = len(G); G.append({'p': [], 'n': collections.Counter(), 'o': set()}); 
        if g not in byname[norm(n)]: byname[norm(n)].append(g)
        parent[par] = g; of[i] = g; G[g]['p'].append((y, x)); G[g]['n'][n] += 1
        for k in ('en', 'zh'):
            m = N.get(k) and clean(c, N[k])
            if m: G[g]['o'].add(m)
    out, notes = [], []
    for (kind, name), L in sorted(lines.items(), key=lambda x: (x[0][0], x[0][1])):
        if not home(c, L, stop): continue
        n = len(L['run']); E = {}
        runs = [e for m, e in L['run'].values() if not m] or [e for m, e in L['run'].values()]
        here = {x for k in L['e'] for x in k if abs(stop[x][0] - la) <= CITY[c][5] and abs(stop[x][1] - lo) <= CITY[c][6]}
        runs = [e for e in runs if any(x in here for k in e for x in k)]  # a neighbour's line 2 is another line
        no = set(NOT.get(c, {}).get(name, '').split('|')) - {''}; no = {i for i, g in enumerate(G) if no & set(g['n'])}
        cnt = collections.Counter()  # how many runs of the timetable use a piece: many on the usual way, one or two to the depot
        for e in runs:
            for k in {(min(of[a], of[b]), max(of[a], of[b])) for a, b in e if a in of and b in of and of[a] != of[b] and not {of[a], of[b]} & no}: cnt[k] += 1
        if not cnt: continue
        most = max(cnt.values()); few = .35 if c in ('syd', 'mel') else {'tram': .4, 'train': .12}.get(kind, .08)
        for (a, b), G1 in L['e'].items():
            if a not in of or b not in of or of[a] == of[b]: continue
            k = (min(of[a], of[b]), max(of[a], of[b]))
            if k not in cnt: continue
            for bad, g, pr in G1[:3]:
                w = dec(g, pr) if g else [tuple(stop[a][:2]), tuple(stop[b][:2])]
                w = [(round(x, 5), round(y, 5)) for x, y in w]
                if len(w) < 2: continue
                far = metres(w[0], w[-1])
                ok = max(metres(w[0], stop[a][:2]), metres(w[-1], stop[b][:2])) < 350 and length(w) <= min(far * 2.6 + 1000, metres(stop[a][:2], stop[b][:2]) * 2.8 + 1300)
                if of[a] > of[b]: w = w[::-1]
                q = (not ok, bad or len(w) == 2, length(w))
                if k not in E or q < E[k][0]: E[k] = (q, w)
        for k in [k for k, v in E.items() if v[0][0]]:
            notes.append(f"{kind} {name}: odd track, drawn straight: {G[k[0]]['n'].most_common(1)[0][0]} – {G[k[1]]['n'].most_common(1)[0][0]}")
            E[k] = (E[k][0], [tuple(round(x, 5) for x in G[k[0]]['p'][0]), tuple(round(x, 5) for x in G[k[1]]['p'][0])])
        kept, adj = {}, collections.defaultdict(list)  # a train that skips stops adds nothing to the line it runs along
        for k, (q, w) in sorted(E.items(), key=lambda x: x[1][0][2]):
            most_len = max(q[2] * 1.2, q[2] + 150); Q, seen = [(0, k[0])], {}
            while Q:
                x, s = heapq.heappop(Q)
                if s in seen: continue
                seen[s] = x
                if s == k[1]: break
                for t, v in adj[s]:
                    if x + v <= most_len and t not in seen: heapq.heappush(Q, (x + v, t))
            if k[1] in seen: continue
            kept[k] = w; adj[k[0]].append((k[1], q[2])); adj[k[1]].append((k[0], q[2]))
        near = lambda: near_of(kept)
        if name in ENDS.get(c, {}):  # what lies beyond the line's own ends is another line its trains go on to
            A = near(); T = [next((s for s in A if t in G[s]['n'] or t in G[s]['o']), None) for t in ENDS[c][name]]; keepk = set()
            if None in T: notes.append(f'{kind} {name}: no station {ENDS[c][name][T.index(None)]}')
            T = [t for t in T if t is not None]
            for t in T[1:]:
                Q, back = [(0, T[0], None)], {}
                while Q:
                    x, u, fr = heapq.heappop(Q)
                    if u in back: continue
                    back[u] = fr
                    for v in A[u]: heapq.heappush(Q, (x + length(kept[min(u, v), max(u, v)]), v, u))
                while back.get(t) is not None: keepk.add((min(t, back[t]), max(t, back[t]))); t = back[t]
            kept = {k: w for k, w in kept.items() if k in keepk}
        else:
            # rides that run now and then: around a building site (a second way between places that hang together anyway), to the depot (a branch)
            for k in sorted((k for k in kept if cnt[k] < few * most), key=lambda k: cnt[k]):
                w = kept.pop(k); A = near()
                if k[0] not in A or k[1] not in A or k[1] not in reach(A, k[0]): kept[k] = w
            while True:
                A = near(); B = []
                for s in A:
                    if len(A[s]) != 1: continue
                    way, x, last = [], s, None
                    while len(A[x]) == 1 and last is None or len(A[x]) == 2:
                        y = next(y for y in A[x] if y != last); way.append((min(x, y), max(x, y))); last, x = x, y
                    if len(A[x]) > 2: B.append((max(cnt[k] for k in way) / max(1, *(cnt[min(x, y), max(x, y)] for y in A[x])), way))
                B.sort(key=lambda x: x[0])
                if not B or B[0][0] >= few or len([s for s in A if len(A[s]) == 1]) < 3 and len(B[0][1]) > 3: break
                for k in B[0][1]: del kept[k]
        # the largest piece that hangs together
        A = near(); left, parts = set(A), []
        while left: parts.append(reach(A, next(iter(left)))); left -= parts[-1]
        parts.sort(key=len, reverse=True)  # a line cut in two by a closed tunnel (Vienna's S-Bahn, 2026) keeps both ends
        best = set().union(*(p for p in parts if len(p) > 3 and len(p) >= len(parts[0]) / 4 or p is parts[0]))
        if sum(p <= best for p in parts) > 1: notes.append(f'{kind} {name}: in {sum(p <= best for p in parts)} parts')
        cut = len(A) - len(best)
        if cut: notes.append(f'{kind} {name}: {cut} stations apart from the rest, left out: ' + ', '.join(G[s]['n'].most_common(1)[0][0] for s in list(set(A) - best)[:6]))
        kept = {k: w for k, w in kept.items() if k[0] in best}
        if len(best) < 2: continue
        straight = sum(len(w) == 2 and length(w) > 1500 for w in kept.values())
        if straight > len(kept) * .2: notes.append(f'{kind} {name}: {straight} of {len(kept)} pieces are straight')
        col = L['col'].most_common(1)[0][0] if L['col'] else ''
        if not re.fullmatch('[0-9a-f]{6}', col) or col in ('ffffff', '000000'): col = ''
        col = col or COL.get(c, {}).get(name, '')
        A = near(); ends = [s for s in A if len(A[s]) == 1]
        out.append((kind, name, col, kept, n, len(best), len(ends)))
    order = {'subway': 0, 'train': 1, 'tram': 2, 'cable': 3}; num = lambda s: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]
    out.sort(key=lambda x: (order[x[0]], [str(type(y)) + (f'{y:05}' if isinstance(y, int) else y) for y in num(x[1])]))
    used = sorted({s for o in out for k in o[3] for s in k}); at = {s: i for i, s in enumerate(used)}; st = []
    for s in used:
        g = G[s]; p = [sum(x) / len(g['p']) for x in zip(*g['p'])]; n = max(g['n'], key=lambda x: (g['n'][x], -len(x)))
        x = extra.get(n) or []; names = [x[0]] if c == 'hkg' and x and x[0] else [n]  # Hong Kong's timetable has the English names only
        for m in [n, *x, *sorted(g['o'])]:
            if m and m not in names: names.append(m)
        if not any(re.fullmatch('[\u0000-\u024f\u1e00-\u1eff\u2010-\u2019]+', m) for m in names):
            if c in ('ath', 'skg'): names.append(latin(n))
            elif n in ALSO: names += ALSO[n]
            else: notes.append('no name in Latin letters: ' + n)
        st.append([round(p[0], 5), round(p[1], 5), *names[:6]])
    def meet(a, b, w):  # a big station's middle can lie far from one of its platforms (Gare Montparnasse)
        p, q = (tuple(st[at[x]][:2]) for x in (a, b))
        return ([p] if metres(p, w[0]) > 550 else []) + list(w) + ([q] if metres(q, w[-1]) > 550 else [])
    D = {'id': c, 'date': date, 'S': st, 'L': [{'n': n, 'm': m, 'c': col, 'e': [[at[a], at[b], encode(meet(a, b, thin(w)))] for (a, b), w in sorted(kept.items())]} for m, n, col, kept, *_ in out]}
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, c + '-*.js')): os.remove(f)
    f = os.path.join(OUT, f'{c}-{date}.js')
    with io.open(f, 'w', encoding='utf-8', newline='\n') as h:
        h.write('/* Timetables of the transport companies, by way of Transitous: https://transitous.org/sources/ . Made by tools/metro_feeds.py. */\nmetroData(' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ');\n')
    lines = {}
    for m, n, *_ in out: lines.setdefault(m, []).append(n)
    box = [math.floor((min(s[0] for s in st) - .01) * 100) / 100, math.floor((min(s[1] for s in st) - .01) * 100) / 100, math.ceil((max(s[0] for s in st) + .01) * 100) / 100, math.ceil((max(s[1] for s in st) + .01) * 100) / 100]
    q = lambda v: "'" + v + "'"
    entry = f"  {{id:'{c}',date:'{date}',name:['{zh}','{en}'],box:[{','.join(f'{x:g}' for x in box)}],own:[{','.join(q(m) for m in lines)}],part:3,lines:{{" + ','.join(m + ':' + q(json.dumps(ns, ensure_ascii=False)) for m, ns in lines.items()) + '}},'
    rep = f'== {c}: {len(st)} stations, {os.path.getsize(f)} bytes\n' + ''.join(f'{m:6} {n:14} {k:4} stations {e} ends {sum(map(length, kept.values())) / 1000:6.1f} km {col or "–":6} {p} runs\n' for m, n, col, kept, p, k, e in out) + ''.join(f'  ! {x}\n' for x in notes)
    return c, rep, {'id': c, 'date': date, 'name': [zh, en], 'box': box, 'lines': lines}


def main():
    what, d, *cs = sys.argv[1:]; cs = cs or list(CITY)
    if what == 'fetch': return fetch(d, cs)
    if what == 'names': return names(d, cs)
    from concurrent.futures import ProcessPoolExecutor
    date = datetime.date.today().isoformat(); res = {}
    with ProcessPoolExecutor(4) as e:
        for c, rep, m in e.map(build, [d] * len(cs), cs, [date] * len(cs)): print(rep, end=''); res[c] = m
    with open(os.path.join(d, 'metro.json'), 'w', encoding='utf-8') as h: json.dump(res, h, ensure_ascii=False, indent=0)


if __name__ == '__main__': main()
