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
    'mad': ((40.20, -4.00, 40.65, -3.40), ('subway', 'light_rail', 'tram', 'train')),
    'sha': ((30.65, 120.80, 31.60, 122.00), ('subway', 'light_rail', 'monorail', 'tram', 'train')),
    'bjs': ((39.40, 115.90, 40.45, 116.95), ('subway', 'light_rail', 'monorail', 'tram', 'train')),
    'ctu': ((30.05, 103.40, 31.05, 104.70), ('subway', 'light_rail', 'monorail', 'tram', 'train')),
    'rom': ((41.65, 12.20, 42.10, 12.85), ('subway', 'light_rail', 'monorail', 'tram', 'funicular')),
    'mil': ((45.30, 8.95, 45.65, 9.50), ('subway', 'light_rail', 'monorail', 'tram', 'funicular')),
    'bcn': ((41.25, 1.90, 41.60, 2.35), ('subway', 'light_rail', 'funicular', 'train')),
    'lis': ((38.55, -9.50, 38.95, -8.90), ('subway', 'light_rail', 'monorail', 'tram', 'funicular')),
    'osa': ((34.40, 135.35, 34.92, 135.78), ('subway', 'light_rail', 'monorail', 'tram', 'funicular')),
}
# mainland China, where Transitous has nothing at all (left out: Nanchang, line 1 has gaps in its track; Jinhua, stations missing)
CN = ('subway', 'light_rail', 'monorail', 'tram', 'train')
CITY.update({
    'can': ((22.65, 112.82, 23.65, 114.05), CN),  # 广州、佛山
    'szx': ((22.45, 113.70, 22.90, 114.65), CN),  # 深圳
    'ckg': ((29.20, 105.95, 30.10, 106.95), CN),  # 重庆
    'hgh': ((29.75, 119.60, 30.60, 120.85), CN),  # 杭州、绍兴、海宁
    'nkg': ((31.30, 118.20, 32.50, 119.25), CN),  # 南京
    'wuh': ((30.10, 113.70, 31.00, 114.95), CN),  # 武汉
    'sia': ((33.95, 108.45, 34.70, 109.35), CN),  # 西安
    'szv': ((30.75, 120.30, 31.75, 121.15), CN),  # 苏州
    'tsn': ((38.75, 116.80, 39.60, 117.95), CN),  # 天津
    'csx': ((27.75, 112.60, 28.50, 113.35), CN),  # 长沙
    'cgo': ((33.90, 113.25, 34.95, 114.10), CN),  # 郑州
    'tao': ((35.64, 119.68, 36.65, 120.78), CN),  # 青岛
    'she': ((41.50, 123.05, 42.10, 123.80), CN),  # 沈阳
    'dlc': ((38.70, 121.05, 39.50, 122.10), CN),  # 大连
    'ngb': ((29.38, 121.20, 30.15, 122.00), CN),  # 宁波
    'wux': ((31.30, 120.00, 31.95, 120.65), CN),  # 无锡
    'czx': ((31.55, 119.70, 31.95, 120.20), CN),  # 常州
    'xuz': ((34.05, 116.95, 34.45, 117.55), CN),  # 徐州
    'hfe': ((31.60, 116.85, 32.10, 117.60), CN),  # 合肥
    'foc': ((25.70, 119.05, 26.25, 119.75), CN),  # 福州
    'xmn': ((24.35, 117.85, 24.80, 118.50), CN),  # 厦门
    'kmg': ((24.60, 102.45, 25.20, 103.10), CN),  # 昆明
    'kwe': ((26.35, 106.35, 26.85, 106.95), CN),  # 贵阳
    'nng': ((22.60, 108.10, 22.95, 108.65), CN),  # 南宁
    'tyn': ((37.65, 112.35, 38.00, 112.75), CN),  # 太原
    'tna': ((36.45, 116.65, 36.90, 117.52), CN),  # 济南
    'hrb': ((45.55, 126.35, 45.95, 126.95), CN),  # 哈尔滨
    'cgq': ((43.65, 125.05, 44.10, 125.80), CN),  # 长春
    'het': ((40.45, 111.45, 40.95, 111.95), CN),  # 呼和浩特
    'lhw': ((35.95, 103.50, 36.65, 104.25), CN),  # 兰州
    'urc': ((43.65, 87.35, 44.05, 87.80), CN),  # 乌鲁木齐
    'lya': ((34.50, 112.25, 34.80, 112.65), CN),  # 洛阳
    'wnz': ((27.70, 120.40, 28.15, 121.10), CN),  # 温州
    'whu': ((31.15, 118.20, 31.50, 118.60), CN),  # 芜湖
    'nto': ((31.80, 120.70, 32.20, 121.35), CN),  # 南通
    'dgm': ((22.75, 113.55, 23.20, 114.15), CN),  # 东莞
    'tzo': ((28.30, 121.10, 28.80, 121.65), CN),  # 台州
})
CITY.update({
    'sjw': ((37.85, 114.20, 38.30, 114.80), CN),  # 石家庄
    'syx': ((18.10, 109.10, 18.45, 109.80), CN),  # 三亚
})
# cities elsewhere whose metro or trams Transitous was seen to lack, or to have only as straight pieces (Dec 2026)
URBAN = ('subway', 'light_rail', 'monorail', 'tram', 'funicular')
RAIL = URBAN + ('train',)
CITY.update({
    'tpe': ((24.80, 121.10, 25.25, 121.70), URBAN),  # Taipei, New Taipei, Taoyuan
    'txg': ((24.05, 120.50, 24.35, 120.85), URBAN),  # Taichung
    'khh': ((22.45, 120.15, 22.90, 120.50), URBAN),  # Kaohsiung
    'mfm': ((22.10, 113.51, 22.22, 113.61), URBAN),  # Macau
    'sin': ((1.20, 103.60, 1.48, 104.05), URBAN),  # Singapore
    'bkk': ((13.45, 100.25, 14.15, 100.95), RAIL),  # Bangkok
    'kul': ((2.70, 101.35, 3.40, 101.95), RAIL),  # Kuala Lumpur
    'han': ((20.90, 105.65, 21.15, 105.95), URBAN),  # Hanoi
    'sgn': ((10.65, 106.55, 10.95, 106.90), URBAN),  # Ho Chi Minh City
    'jkt': ((-6.45, 106.60, -6.05, 107.05), RAIL),  # Jakarta
    'mnl': ((14.40, 120.90, 14.75, 121.20), URBAN),  # Manila
    'del': ((28.30, 76.85, 29.09, 77.73), URBAN),  # Delhi
    'bom': ((18.85, 72.75, 19.35, 73.15), URBAN),  # Mumbai
    'dxb': ((24.80, 54.90, 25.40, 55.50), URBAN),  # Dubai
    'doh': ((25.10, 51.33, 25.50, 51.65), URBAN),  # Doha
    'ruh': ((24.45, 46.45, 25.00, 46.95), URBAN),  # Riyadh
    'tbs': ((41.63, 44.68, 41.82, 44.95), URBAN),  # Tbilisi
    'evn': ((40.10, 44.42, 40.25, 44.60), URBAN),  # Yerevan
    'bak': ((40.30, 49.70, 40.50, 50.05), URBAN),  # Baku
    'tas': ((41.18, 69.10, 41.42, 69.45), URBAN),  # Tashkent
    'ala': ((43.15, 76.75, 43.35, 77.05), URBAN),  # Almaty
    'kyo': ((34.88, 135.62, 35.28, 135.88), URBAN),  # Kyoto
    'ukb': ((34.60, 134.95, 34.85, 135.32), URBAN),  # Kobe
    'ngo': ((35.00, 136.75, 35.30, 137.13), URBAN),  # Nagoya
    'yok': ((35.28, 139.40, 35.62, 139.72), URBAN),  # Yokohama
    'fuk': ((33.48, 130.25, 33.72, 130.52), URBAN),  # Fukuoka
    'spk': ((42.95, 141.22, 43.18, 141.52), URBAN),  # Sapporo
    'sdj': ((38.15, 140.75, 38.36, 141.02), URBAN),  # Sendai
    'oka': ((26.15, 127.60, 26.30, 127.78), URBAN),  # Naha
    'hij': ((34.25, 132.28, 34.50, 132.55), URBAN),  # Hiroshima
    'ngs': ((32.68, 129.82, 32.82, 129.92), URBAN),  # Nagasaki
    'hkd': ((41.73, 140.68, 41.84, 140.82), URBAN),  # Hakodate
    'rtm': ((51.80, 4.00, 52.12, 4.65), ('subway',)),  # Rotterdam
    'opo': ((41.05, -8.80, 41.42, -8.45), URBAN),  # Porto
    'zaz': ((41.58, -1.00, 41.72, -0.80), URBAN),  # Zaragoza
    'pmi': ((39.52, 2.55, 39.75, 2.85), URBAN),  # Palma
    'tci': ((28.40, -16.42, 28.52, -16.20), URBAN),  # Santa Cruz de Tenerife
    'vce': ((45.38, 12.15, 45.55, 12.42), URBAN),  # Venice
    'pmo': ((38.03, 13.25, 38.20, 13.50), URBAN),  # Palermo
    'yto': ((43.55, -79.70, 43.90, -79.15), URBAN),  # Toronto
    'mex': ((19.15, -99.71, 19.85, -98.90), RAIL),  # Mexico City
    'gdl': ((20.45, -103.55, 20.78, -103.20), RAIL),  # Guadalajara
    'mty': ((25.60, -100.50, 25.82, -100.10), URBAN),  # Monterrey
    'bue': ((-34.75, -58.62, -34.40, -58.30), URBAN),  # Buenos Aires
    'rio': ((-23.05, -43.45, -22.79, -43.10), URBAN),  # Rio de Janeiro
    'lim': ((-12.30, -77.15, -11.90, -76.85), URBAN),  # Lima
    'mde': ((6.10, -75.70, 6.40, -75.48), URBAN),  # Medellín
    'uio': ((-0.40, -78.60, -0.05, -78.40), URBAN),  # Quito
    'pty': ((8.90, -79.65, 9.15, -79.30), URBAN),  # Panama City
    'sdq': ((18.40, -70.05, 18.60, -69.80), URBAN),  # Santo Domingo
    'las': ((36.05, -115.22, 36.20, -115.10), URBAN),  # Las Vegas
    'msy': ((29.90, -90.15, 30.02, -90.02), URBAN),  # New Orleans
    'cas': ((33.48, -7.75, 33.66, -7.45), URBAN),  # Casablanca
    'rba': ((33.93, -6.92, 34.08, -6.72), URBAN),  # Rabat
    'alg': ((36.65, 2.95, 36.82, 3.30), RAIL),  # Algiers
    'tun': ((36.70, 10.04, 36.90, 10.36), URBAN),  # Tunis
})
# where the way in from the airport is the reason for the file, or its trains are missing from a city above (Dec 2026)
CITY.update({
    'nyc': ((40.55, -74.06, 40.82, -73.70), RAIL),  # New York: AirTrain JFK and what it meets
    'vlc': ((39.05, -0.60, 39.70, -0.28), URBAN),  # Valencia
    'psa': ((43.68, 10.36, 43.73, 10.43), RAIL),  # Pisa
    'blq': ((44.47, 11.26, 44.55, 11.38), RAIL),  # Bologna
    'jnb': ((-26.30, 27.95, -25.68, 28.40), RAIL),  # Johannesburg, Pretoria
    'sao': ((-23.75, -46.95, -23.35, -46.30), RAIL),  # São Paulo
    'mow': ((55.38, 37.10, 56.02, 37.98), ('subway', 'light_rail', 'monorail', 'train')),  # Moscow
    'slc': ((40.48, -112.10, 40.82, -111.80), RAIL),  # Salt Lake City
    'agp': ((36.50, -4.70, 36.85, -4.30), RAIL),  # Málaga
})
# asked for on Dec 30 2026: cities without a list of lines so far
CITY.update({
    'khn': ((28.40, 115.65, 28.95, 116.15), CN),  # 南昌
    'jha': ((28.75, 119.45, 29.45, 120.50), CN),  # 金华、义乌、东阳
    'jxn': ((30.62, 120.60, 30.88, 120.92), CN),  # 嘉兴
    'has': ((33.45, 118.90, 33.75, 119.25), CN),  # 淮安
    'hsi': ((30.08, 114.85, 30.32, 115.20), CN),  # 黄石
    'ljg': ((26.75, 100.10, 27.20, 100.35), CN),  # 丽江
    'wus': ((27.50, 117.85, 27.90, 118.20), CN),  # 武夷山
    'mez': ((23.20, 103.20, 23.55, 103.55), CN),  # 蒙自
    'tsh': ((34.45, 105.60, 34.70, 106.10), CN),  # 天水
    'toy': ((36.60, 137.10, 36.82, 137.35), URBAN),  # Toyama
    'myj': ((33.76, 132.66, 33.92, 132.86), URBAN),  # Matsuyama
    'okj': ((34.62, 133.87, 34.70, 133.98), URBAN),  # Okayama
    'koj': ((31.52, 130.48, 31.64, 130.60), URBAN),  # Kagoshima
    'tyh': ((34.72, 137.35, 34.80, 137.45), URBAN),  # Toyohashi
    'fkj': ((35.88, 136.08, 36.25, 136.32), URBAN),  # Fukui
    'kns': ((34.30, 135.00, 35.15, 136.00), ('train',)),  # trains of Osaka, Kyoto, Kobe, Nara
    'ngr': ((34.75, 136.55, 35.45, 137.40), ('train',)),  # trains around Nagoya
    'fkr': ((33.20, 130.10, 33.95, 130.95), ('train',)),  # trains around Fukuoka
    'blr': ((12.80, 77.40, 13.15, 77.80), URBAN), 'maa': ((12.90, 80.05, 13.25, 80.35), URBAN), 'ccu': ((22.40, 88.20, 22.75, 88.50), URBAN), 'cok': ((9.90, 76.20, 10.15, 76.42), URBAN),
    'amd': ((22.95, 72.45, 23.30, 72.75), URBAN), 'pnq': ((18.45, 73.66, 18.70, 73.98), URBAN), 'nag': ((21.00, 78.95, 21.25, 79.20), URBAN), 'jai': ((26.75, 75.70, 27.00, 75.90), URBAN),
    'lko': ((26.72, 80.85, 26.95, 81.05), URBAN), 'knu': ((26.35, 80.20, 26.52, 80.45), URBAN), 'dac': ((23.65, 90.30, 23.95, 90.50), URBAN), 'lhe': ((31.35, 74.20, 31.65, 74.45), URBAN),
    'thr': ((35.38, 50.95, 35.85, 51.65), URBAN), 'mhd': ((36.20, 59.40, 36.45, 59.75), URBAN), 'jrs': ((31.70, 35.10, 31.87, 35.28), URBAN),
    'bur': ((40.10, 28.80, 40.30, 29.23), URBAN), 'esk': ((39.70, 30.38, 39.85, 30.65), URBAN), 'kay': ((38.65, 35.30, 38.82, 35.65), URBAN), 'adn': ((36.90, 35.20, 37.10, 35.45), URBAN), 'sam': ((41.18, 36.05, 41.42, 36.50), URBAN),
    'led': ((59.70, 30.00, 60.12, 30.65), URBAN), 'kzn': ((55.68, 48.90, 55.92, 49.35), URBAN), 'goj': ((56.18, 43.75, 56.42, 44.10), URBAN), 'svx': ((56.70, 60.40, 56.97, 60.78), URBAN),
    'kuf': ((53.10, 50.05, 53.35, 50.35), URBAN), 'ovb': ((54.88, 82.75, 55.12, 83.12), URBAN), 'msq': ((53.80, 27.38, 54.00, 27.75), URBAN),
    'bsb': ((-15.95, -48.15, -15.72, -47.85), URBAN), 'cnf': ((-20.05, -44.10, -19.80, -43.85), URBAN), 'poa': ((-30.10, -51.25, -29.65, -51.05), RAIL), 'ssa': ((-13.05, -38.55, -12.80, -38.30), URBAN),
    'for': ((-3.98, -38.70, -3.70, -38.42), URBAN), 'ccs': ((10.32, -67.10, 10.55, -66.75), URBAN), 'cue': ((-2.95, -79.08, -2.85, -78.93), URBAN), 'vap': ((-33.10, -71.68, -32.95, -71.20), ('train', 'light_rail', 'subway')),
    'orn': ((35.60, -.75, 35.75, -.50), URBAN), 'czl': ((36.22, 6.52, 36.42, 6.78), URBAN), 'los': ((6.40, 3.15, 6.72, 3.45), RAIL), 'dkr': ((14.65, -17.50, 14.80, -17.04), ('train', 'light_rail')),
    'nqt': ((52.85, -1.35, 53.08, -1.08), URBAN), 'lpl': ((53.15, -3.25, 53.70, -2.70), ('train', 'light_rail', 'subway')), 'grx': ((37.05, -3.72, 37.28, -3.50), URBAN), 'pad': ((45.35, 11.80, 45.47, 11.95), URBAN),
    'bgy': ((45.65, 9.60, 45.88, 9.95), URBAN), 'lir': ((38.40, -9.52, 39.05, -8.50), ('train',)),
    'buf': ((42.85, -78.92, 42.98, -78.80), URBAN), 'tpa': ((27.92, -82.49, 27.98, -82.42), URBAN), 'chc': ((-43.56, 172.60, -43.50, 172.68), URBAN),
})
ALLRAIL = {'kns', 'ngr', 'fkr', 'lpl', 'lir', 'vap', 'poa', 'los', 'dkr'}  # every train that is not a long-distance one, as few records say what they are
# airports whose trains the kinds of route below do not cover: everything on rails that stops near these points, cut off at the city's box
AIR = {
    'sha': ((31.1536, 121.8056), (31.1944, 121.3236)), 'can': ((23.3924, 113.2988),), 'cgq': ((43.9960, 125.6850),), 'lhw': ((36.5150, 103.6210),),
    'tna': ((36.8570, 117.2060),), 'she': ((41.6390, 123.4880),), 'xmn': ((24.5550, 118.3450),), 'het': ((40.5500, 111.6700),), 'agp': ((36.6763, -4.4920),), 'mad': ((40.4918, -3.5935),), 'bcn': ((41.3040, 2.0730),),
    'jkt': ((-6.1270, 106.6530),), 'mex': ((19.7370, -99.0270),), 'alg': ((36.6980, 3.2070),), 'nyc': ((40.6438, -73.7825), (40.6995, -73.8085)),
    'psa': ((43.6985, 10.3985),), 'blq': ((44.5300, 11.2930),), 'jnb': ((-26.1320, 28.2320),), 'sao': ((-23.4320, -46.4850),),
    'mow': ((55.9810, 37.4150), (55.4140, 37.9000), (55.6050, 37.2870)),
}
# of their trains only these belong in the file: long-distance ones stop there too
KEEP = {k: re.compile(v) for k, v in {
    'sha': '市域机场线|磁浮|Maglev', 'can': '城际：|城际快车', 'lhw': 'C8[56]00|C607|C614', 'jkt': 'Soekarno|LRT', 'mex': 'Suburbano|Insurgente', 'nyc': 'LIRR (Far Rockaway|Long Beach)',
    'jnb': 'Bombela', 'sao': 'Expresso Aeroporto|Linha', 'mow': 'Аэроэкспресс|МЦД|Центральное Кольцо', 'agp': r'\bC-?[12]\b', 'mad': r'\bC-?(1|10)\b', 'bcn': r'\bR2( ?N(ord)?)?\b'}.items()}
# a stop a record leaves out, put in front of the others: name, latitude, longitude
STOPS = {8712202: ('Penn Station', 40.7506, -73.9935)}
# records whose pieces of track, or track and stations, lie further apart than elsewhere: metres from piece to piece, metres from stop to track
LOOSE = {'lhw': (160, 500), 'nyc': (40, 400)}
# city buses, a file of their own beside the metro's: the operators to keep
BUS = {'kyb': re.compile('京都市交通局|京都バス')}
CITY['kyb'] = (CITY['kyo'][0], ('bus',))
# lines of a neighbouring city that reach into the box
SKIP = {k: re.compile(v) for k, v in {
    'sha': '苏州|昆山|嘉兴|Suzhou|Jiaxing', 'szv': '无锡|上海|嘉兴', 'wux': '苏州|常州', 'czx': '无锡', 'can': '东莞|深圳|惠州|华为',
    'szx': '香港|Hong Kong|港鐵|輕鐵|東鐵|電車|东莞|惠州|华为', 'dgm': '深圳|广州|惠州|佛山|华为', 'whu': '南京|马鞍山', 'nkg': '芜湖', 'ngb': '绍兴', 'hgh': '嘉兴有轨', 'thr': 'کرج'}.items()}
# lines of a second city in the same file: its name goes in front, both have a line 1
ALSO = {'can': re.compile('佛山'), 'hgh': re.compile('绍兴|海宁')}
# line names as the maps write them; None: left out (inside an airport, a second record of the same line, too few of its
# stops recorded, or not on the operator's list of lines in service)
NAME = {
    'ist': {'B1': 'Marmaray', 'U3': 'T6', 'Cevizli-Üsküdar': None, 'Üsküdar-Cevizli': None},
    'mad': {'ML4': None},
    'sha': {'市域机场线': '机场联络线', '市域机场': '机场联络线', '浦东机场捷运东线': None, '浦东机场捷运西线': None, 'T1': None, 'T2': None},
    'bjs': {'24;L2': '亦庄', '25N': '房山', '25S': '燕房', '27': '昌平', '4S': None, '1E': None, 'L1': '首都机场', 'S1;26': 'S1',
            '地铁 12号线': '12', '地铁 大兴机场线': '大兴机场', '八达岭地面缆车': None, '前门大街有轨电车': None},
    'ctu': {'成都市域铁路S3资阳线': None, 'APM': None},
    'rom': {'Roma Viterbo (Urbana)': 'Viterbo'},
    'lis': {'1': 'MST1', '2': 'MST2', '3': 'MST3', 'Elétrico de Sintra': 'Sintra'},
    'osa': {'OM': 'Monorail', 'HN': 'Hankai', 'Z': None},
    'can': {'广州东环-琶莲-佛莞城际': '东环城际', '穗深城际快车': '穗深城际', 'GF': '广佛', '佛山F2': '佛山2', '佛山F3': '佛山3', '佛山TNH1': '南海1', '佛山TGM1': '高明1', 'THP1': '黄埔1', 'THP2': '黄埔2', 'THZ1': '海珠1', 'QY': None},
    'szx': {'2;8': '8'}, 'ckg': {'4–环–5': None, 'BT': '璧铜', 'JT': '江跳'},
    'hgh': {'海宁杭海城际': '杭海'}, 'nkg': {'S1-S7 Exp': None, 'HEXI': None, 'QILIN': None},
    'sia': {'昆明池旅游观光智轨': None}, 'csx': {'Maglev': '磁浮'}, 'cgo': {'Zhengxu': '郑许'},
    'tao': {'8快速': None, '蓝谷快': '蓝谷快线', '西海岸快': '西海岸快线'}, 'she': {'Line 4': '4', 'line 4': '4'},
    'tpe': {'捷運紅線 (新北投支線)': '新北投', '貓空纜車': None}, 'txg': {'1': '綠線'}, 'khh': {'高雄環狀輕軌': 'C'},
    'sin': {'JRL': None, 'Skytrain': None, 'Sentosa Express': 'Sentosa'},  # Jurong line: opens later; Skytrain: inside the airport
    'bkk': {'สีลม': 'Silom', 'สุขุมวิท': 'Sukhumvit', 'G': 'Gold', 'MRT-BL': 'MRT Blue', 'IMPACT Link': 'IMPACT', 'SRT Dark Red Line': 'SRT Dark Red', 'SRT Light Red Line': 'SRT Light Red'},
    'lhw': {'C8500': '中川城际', 'C8600': '中川城际', 'C607': '中川城际', 'C614': '中川城际'}, 'nyc': {'Far Rockaway': 'LIRR', 'Long Beach': 'LIRR', 'JFK': 'AirTrain', '<6>': '6', '<7>': '7', '<F>': 'F', 'HBLR': None, 'HOB–33': None, 'HOB–WTC': None, 'JSQ–33': None, 'JSQ–33 via HOB': None, 'NWK–WTC': None}, 'jnb': {'Airport Line': 'Gautrain', 'North-South Commuter Line': 'Gautrain', 'East-West Commuter Line': 'Gautrain'},
    'mow': {'A': 'Аэроэкспресс', '14': 'МЦК'}, 'blq': {'MEX': 'Marconi Express'}, 'slc': {'701': 'Blue', '703': 'Red', '704': 'Green', '720': 'S-Line'},
    'jkt': {'A': 'Soekarno-Hatta', 'Aeromovel': None, 'Kalayang': None}, 'bom': {'4': None, 'Mumbai Metro Line 11': None},
    'del': {'AEx': 'Airport', 'Aqua Line': 'Aqua', 'Delhi–Meerut RapidX': 'RRTS', 'RMGL': 'Rapid Metro'},
    'dxb': {'Red1': 'Red', 'Red2': 'Red', 'Palm Jumeirah Monorail': 'Palm', 'Terminal 1 APM': None, 'Terminal 3 APM': None, 'Dubai Trolley': None},
    'doh': {'OR': 'Lusail Orange', 'PK': 'Lusail Pink', 'TQ': 'Lusail Turq.', 'Purple Line': None, 'Blue Line': 'EC Blue', 'Yellow Line': 'EC Yellow', 'ترام:مشيرب': 'Msheireb'},
    'ruh': {'': None}, 'kyo': {'比叡山鉄道': '坂本ケーブル'}, 'ukb': {'六甲ケーブル線': '六甲ケーブル', '摩耶ケーブル線': '摩耶ケーブル'}, 'spk': {'もーりすカー': None},
    # Yokohama: only what stays in the city; Tokyo's lines at the edge of the box are with Transitous
    'yok': {k: None for k in ('A', 'DT', 'DT;Z', 'DT;Z;TS;TN', 'MG', 'OH', 'OT', 'TY')},
    'sdj': {'仙台市南北線 (Sendai Namboku Line)': 'Namboku', '仙台市東西線 (Sendai Tozai Line)': 'Tozai', '仙台市南北線': 'Namboku', '仙台市東西線': 'Tozai'}, 'oka': {'沖縄都市モノレール線': 'Yui Rail'},
    'opo': {'Funicular dos Guindais': 'Guindais'}, 'tci': {'T2': 'L2', 'Tranvia Línea 2': 'L2', 'Tranvía Línea 1': 'L1'},
    'yto': {'501;301': '501', '504A': '504', '504B': '504', '510A': '510', '510B': '510', '510C': '510'},
    'mex': {'L1': 'Tren Ligero', 'S': 'Suburbano'}, 'gdl': {'TL-1': 'L1', 'TL-2': 'L2', 'TL-3': 'L3', 'TL-4': 'L4'}, 'bue': {'FCES': None, 'TC': 'Tren Costa', 'P': 'Premetro'},
    'rio': {'ESFECO': 'Corcovado', 'Dois Irmãos': 'Santa Teresa', 'Paula Mattos': 'Santa Teresa'}, 'pty': {'Ramal línea 2': 'L2'},
    'las': {'': None, 'Blue': None, 'Green': None, 'Red': None, 'Aria Express': None}, 'alg': {'T1 A': 'T1', 'T1 R': 'T1'},
    'tun': {'تونس': 'TGM', 'خط تونس-حلق الوادي-المرسى': 'TGM'},
    'kyb': {'京都バス67': None, '京都バス77': None, '京都バス81': None, '京都バス特17': None},  # gaps in their way
    'foc': {'二': '2', 'F1': '滨海快线'}, 'tna': {'济阳': None}, 'cgq': {'氢春号': None},
}
# stops next to each other whose track is missing in the record: joined straight
STRAIGHT = {('khn', '1'), ('fkr', 'JR鹿児島線')}
# asked for on Dec 30 2026
NAME.update({
    'hsi': {'黄石现代有轨电车': '有轨电车'}, 'ljg': {'丽江雪山观光火车': '雪山观光火车'}, 'mez': {'M1': '1'},
    'toy': {'富山地方鉄道 富山駅北': '富山港線', '富山地方鉄道富山港線': '富山港線'}, 'okj': {'H': '東山線', 'S': '清輝橋線'}, 'tyh': {'豊橋鉄道東田本線': '東田本線'}, 'fkj': {'F': '福武線'},
    'maa': {'5': None, '3': None}, 'ccu': {**{k: None for k in ('1', '4', '5', '6', '10', '11', '12', '15/12', '17', '18', '20', '20/17', '24', '25', '29', '36')}, 'Blue Line': 'Blue'},
    'nag': {'Aqua Line': 'Aqua', 'Orange Line': 'Orange'}, 'jai': {'Pink Line': 'Pink'}, 'lhe': {'O': 'Orange'}, 'kay': {'T1a': 'T1', 'T2a': 'T2', 'T3a': 'T3'},
    'kzn': {'5а': '5'}, 'poa': {'Conexão Metrô-Aeroporto': None}, 'for': {'5': None},
    'ccs': {'CAT': 'Cabletren', 'T1': 'Los Teques'}, 'cue': {'Linea 1': 'Tranvía'}, 'vap': {'Tren Limache – Puerto': 'Limache–Puerto'}, 'orn': {"Tramway d'Oran Aller": 'Tramway', "Tramway d'Oran Retour": 'Tramway'},
    'czl': {'Tramway de Constantine ↑': 'Tramway', 'Tramway de Constantine ↓': 'Tramway'}, 'los': {'LI': None}, 'chc': {'City Heritage Tram Loop': 'City Tram'}, 'pad': {'SIR1': 'T1'},
})
CITY['ovb'] = (CITY['ovb'][0], ('subway',))
for k in ('kns', 'ngr', 'fkr'): CITY[k] = (CITY[k][0], RAIL)
# trains of a whole region, whose records carry one letter for several lines, or none: the first pattern that fits "name | operator" gives
# the line's name, nothing fitting leaves it out (long-distance trains, second records). Stops outside the box are dropped
WIDE = {k: [(re.compile(a), b) for a, b in v] for k, v in {
    'kns': [
        ('近鉄特急|直通|新快速 \\((敦賀|近江今津)|北陸本線|トンネル|サザン|南海本線.*(急行|区急)|空港急行|山陽本線|こうのとり|はまかぜ|区間快速 \\(加茂', None),
        ('ラピート', '特急ラピート'), ('特急はるか', '特急はるか'), ('関空快速|JR関西空港線', '関空快速'), ('JR宝塚線・JR京都線|JR京都線・JR宝塚線', None),
        ('JR東海道本線(快速|普通)|JR琵琶湖線|JR神戸線', 'JR京都・神戸線'), ('JR湖西線', 'JR湖西線'), ('JR奈良線', 'JR奈良線'), ('嵯峨野観光', '嵯峨野トロッコ'), ('嵯峨野線', 'JR嵯峨野線'),
        ('おおさか東線', 'おおさか東線'), ('JR宝塚線|福知山線|丹波路快速', 'JR宝塚線'), ('JR東西線|JR片町線', '学研都市線'), ('大阪環状線', '大阪環状線'), ('JR桜島線', 'JRゆめ咲線'),
        ('大和路線', '大和路線'), ('東羽衣', 'JR羽衣線'), ('JR阪和線', '阪和線'), ('JR桜井線', '万葉まほろば線'),
        ('阪急京都本線・千里線|阪急千里線', '阪急千里線'), ('阪急京都本線', '阪急京都線'), ('阪急神戸本線', '阪急神戸線'), ('阪急電鉄宝塚本線', '阪急宝塚線'), ('阪急電鉄今津線', '阪急今津線'),
        ('阪急甲陽線', '阪急甲陽線'), ('阪急電鉄伊丹線', '阪急伊丹線'), ('阪急電鉄嵐山線', '阪急嵐山線'), ('阪急電鉄箕面線', '阪急箕面線'),
        ('阪神電気鉄道本線', '阪神本線'), ('武庫川線', '阪神武庫川線'), ('阪神電気鉄道阪神なんば線', '阪神なんば線'), ('阪神電気鉄道神戸高速線 普通', '神戸高速線'),
        ('(近鉄奈良|神戸三宮) => (近鉄奈良|神戸三宮)', '近鉄奈良線'), ('近畿日本鉄道(奈良|難波)線', '近鉄奈良線'), ('京都地下鉄烏丸線・近鉄|近鉄京都線・京都地下鉄', None), ('近畿日本鉄道けいはんな線', '近鉄けいはんな線'),
        ('近畿日本鉄道(京都|大阪|南大阪|生駒|天理|田原本|道明寺|長野|御所|信貴)線', r'近鉄\1線'), ('西信貴', '西信貴ケーブル'),
        ('京阪宇治線', '京阪宇治線'), ('京阪電気鉄道交野線', '京阪交野線'), ('京阪電気鉄道(京阪)?本線|京阪本線|鴨東線', '京阪本線'), ('中之島線', '京阪中之島線'), ('京津線', '京阪京津線'), ('石山坂本線', '京阪石山坂本線'),
        ('南海本線 普通', '南海本線'), ('南海空港線', '南海空港線'), ('南海電気鉄道高野線', '南海高野線'), ('泉北線', '南海泉北線'), ('汐見橋線', '南海汐見橋線'), ('多奈川線', '南海多奈川線'), ('高師浜線', '南海高師浜線'),
        ('有馬線', '神鉄有馬線'), ('有馬・三田線|神戸電鉄三田線', '神鉄三田線'), ('公園都市線', '神鉄公園都市線'), ('粟生線', '神鉄粟生線'), ('山陽電気鉄道本線', '山陽電鉄本線'),
        ('能勢電鉄妙見線', '能勢妙見線'), ('能勢電鉄日生線', '能勢日生線'), ('水間鉄道', '水間線'), ('叡山電鉄叡山本線', '叡電本線'), ('叡山電鉄鞍馬線', '叡電鞍馬線'),
        ('烏丸線', '地下鉄烏丸線'), ('京都市営地下鉄東西線', '地下鉄東西線'), ('嵐山本線', '嵐電嵐山線'), ('北野線', '嵐電北野線'), ('叡山ケーブル', '叡山ケーブル'), ('比叡山鉄道', '坂本ケーブル'),
        ('彩都|国際文化公園', '大阪モノレール彩都線'), ('大阪モノレール本線', '大阪モノレール'), ('北大阪急行', None), ('南港ポートタウン', 'ニュートラム'), ('Osaka Met(?:ro|or)(.+?線)', r'\1'),
        ('海岸線', '神戸海岸線'), ('西神・山手', '神戸西神・山手線'), ('ポートライナー', 'ポートライナー'), ('六甲ライナー', '六甲ライナー'), ('六甲ケーブル', '六甲ケーブル'), ('摩耶ケーブル', '摩耶ケーブル'),
        ('上町線', '阪堺上町線'), ('阪堺線', '阪堺線')],
    'ngr': [
        ('近鉄特急|臨海鉄道東|しなの|ひだ|しらさぎ|明知|こだま|のぞみ', None), ('ミュースカイ', '名鉄ミュースカイ'), ('豊橋鉄道', None),
        ('名古屋鉄道名古屋本線', '名鉄名古屋本線'), ('名古屋鉄道(常滑|空港)線', '名鉄常滑・空港線'), ('名古屋鉄道三河線', '名鉄三河線'), ('名古屋鉄道(..?.?線)', r'名鉄\1'),
        ('JR東海道本線.*東海旅客', 'JR東海道線'), ('JR高山', 'JR高山線'), ('JR中央西線', 'JR中央線'), ('JR(武豊|太多|飯田)線', r'JR\1線'), ('あおなみ|臨海高速', 'あおなみ線'), ('Linimo', 'リニモ'),
        ('近(?:畿日本鉄道|鉄)(名古屋|湯の山|鈴鹿)線', r'近鉄\1線'), ('三岐線', '三岐線'), ('北勢線', '北勢線'), ('あすなろう鉄道(八王子|内部)線', r'あすなろう\1線'), ('愛知環状', '愛知環状線'), ('城北線', '城北線'),
        ('名古屋市営(?:[0-9]号線)?(.+?線)', r'地下鉄\1')],
    'fkr': [
        ('のぞみ|みずほ|つばめ|こだま|ソニック|かもめ|みどり|ゆふ|ハウステンボス|山陽本線|下関 => 徳山|徳山 => 下関|佐世保|八代', None), ('博多 => 門司港|門司港 => 博多|JR鹿児島本線|下関 => 小倉|小倉 => 下関', 'JR鹿児島線'),
        ('篠栗線|福北ゆたか', '福北ゆたか線'), ('JR(香椎|若松|原田|日田彦山|後藤寺|筑肥|唐津)線', r'JR\1線'), ('JR日豊', 'JR日豊線'), ('長崎本線', 'JR長崎線'), ('JR久大', 'JR久大線'),
        ('西日本鉄道甘木', '西鉄甘木線'), ('甘木鉄道', '甘木鉄道'), ('太宰府線', '西鉄太宰府線'), ('天神大牟田', '西鉄天神大牟田線'), ('貝塚線', '西鉄貝塚線'), ('平成筑豊鉄道(伊田|糸田|田川)線', r'平成筑豊\1線'),
        ('筑豊電気', '筑豊電鉄線'), ('Monorail Kokura', '小倉モノレール'), ('福岡市地下鉄(.+?線)', r'地下鉄\1')],
    'lpl': [('Northern Line \\(', 'Northern'), ('Wirral Line', 'Wirral'), ('Borderlands', 'Borderlands')],
    'lir': [('^U (SIA|ORI|ACA|LRO|MEL)-', 'Sintra'), ('^U (ATE|AZA|LSA|CRI)-', 'Azambuja'), ('^U (CIS|CSO|OEI)-', 'Cascais'), ('^U (BAO|PSD|SAL)-', 'Sado'), ('Fertagus', 'Fertagus')],
}.items()}
# Shenzhen: the trains of lines 2 and 8 run through and are recorded as "2;8", the only record of the west end of line 2
# and of the joint between the two. Pieces between two stations of line 2 are dropped, the part with this station is line 8, the rest line 2
SHARED = {'szx': (('subway', '8'), ('subway', '2'), '大梅沙')}
# the lines' relations lack a few pieces of track here (Dalian tram 201): all rails in the box are asked for as well, to fill the gaps
MORE = {'dlc', 'sjw'}
QUERY = '''[out:json][timeout:180];
(rel[type=route][route~"^(subway|light_rail|tram|monorail|funicular)$"]({b});
rel[type=route][route=train][service~"commuter|suburban|urban"]({b});
rel[type=route][route=train][name~"Marmaray|Kazlıçeşme|Maglev|磁浮"]({b});
rel[type=route][route=train][ref~"^(T6|U3)$"]({b});
rel[type=route][route=train][name~"Airport Rail Link|ARL|KLIA|KTM Komuter|SRT .*Red|สายสีแดง|KRL|Commuter Line|LRT Jabodebek|Tren Suburbano|El Insurgente"]({b});)->.r;
.r out body geom;
node(r.r);out body;'''
LOCALS = 'rel[type=route][route=train][service!~"high_speed|long_distance|night|car|tourism"]({b});'
TRAINS = 'rel[type=route][route~"^(train|light_rail|monorail|tram|subway)$"](around:2500,{p});'
BUSES = '[out:json][timeout:180];rel[type=route][route=bus]({b});out body geom;node(r);out body;'
RAILS = '\nway[railway~"^(subway|light_rail|tram)$"]({b});out geom;'


def fetch(d, cities):
    os.makedirs(d, exist_ok=True)
    for c in cities:
        f = os.path.join(d, c + '.json.gz')
        if os.path.exists(f): continue  # delete the file to ask again
        q = BUSES if c in BUS else QUERY + (RAILS if c in MORE else '')
        if c in ALLRAIL: q = q.replace(')->.r;', LOCALS + ')->.r;')
        if c in AIR: q = q.replace(')->.r;', ''.join(TRAINS.replace('{p}', f'{a},{b}') for a, b in AIR[c]) + ')->.r;').replace('.r out body geom;', '.r out body geom({b});')
        q = q.replace('{b}', ','.join(map(str, CITY[c][0])))
        r = urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': q}).encode(),
                                   headers={'User-Agent': 'metro-extract/1.0'})
        for wait in (60, 180, 300, None):  # the server is busy at times
            try:
                raw = urllib.request.urlopen(r, timeout=240).read(); j = json.loads(raw)
                if not j.get('remark'): break
                why = j['remark']
            except (OSError, ValueError) as e: why = str(e)
            print(c, 'failed:', why, flush=True)
            if wait is None: raw = None
            else: time.sleep(wait)
        if raw is None: continue
        with gzip.open(f, 'wb') as h: h.write(raw)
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


# what the records add to a station's name
LINE = re.compile(r'\s*\((Line \d|L\d|\w+ Line)\)$')
TIDY = {'cue': re.compile(r'^Tranvía - Nº \w+ - '), 'mhd': re.compile(r'^ایستگاه مترو\s*| metro station$', re.I), 'thr': re.compile(r'^ایستگاه مترو\s*| metro station$|\s*\(\w\)$', re.I), 'svx': re.compile(r'\s*\((?=\w+ ).*\)$'),
        'ccs': LINE, 'ccu': LINE, 'blr': LINE, 'nag': LINE, 'pnq': LINE, 'lhe': re.compile(' Station$'), 'bgy': re.compile('^BG (?=\\w)')}
# scripts few travellers read, while signs and maps there give the Latin names too
ENGLISH = {'maa', 'dac', 'lhe', 'thr', 'mhd', 'jrs'}


def region_line(c, t):
    who = ' | '.join(x for x in (t.get('name', ''), t.get('operator', '')) if x)
    if c == 'lir': who = t.get('ref', '') + ' ' + who
    for p, name in WIDE[c]:
        if x := p.search(who): return name and x.expand(name).strip()
    return None


def norm(s):
    s = unicodedata.normalize('NFD', s.replace('ı', 'i')).lower()
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\W+|站$', '', s)


class Track:
    """the ways of one route as a graph; between two stops the shortest way along them"""
    def __init__(self, ways, join=40, reach=150):
        self.reach = reach
        self.g = collections.defaultdict(dict)
        for w in ways:
            for a, b in zip(w, w[1:]):
                if a != b: d = metres(a, b); self.g[a][b] = d; self.g[b][a] = d
        ends = {p for w in ways for p in (w[0], w[-1]) if len(self.g[p]) == 1}  # ways that miss each other by a few metres
        for a in ends:
            for b in ends:
                if a < b and metres(a, b) < join: self.g[a][b] = self.g[b][a] = metres(a, b)

    def snap(self, p):
        if p in self.g: return p
        q = min(self.g, key=lambda x: metres(x, p), default=None)
        return q if q and metres(q, p) < self.reach else None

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


# what people there call it, where the record's kind says something else
KIND = {'jrs': {k: 'tram' for k in ('L1', 'L3', 'L4')}, 'mhd': {'1': 'tram'}, 'fkj': {'福武線': 'tram'}, 'ccs': {'Cabletren': 'cable'}, 'for': {'Oeste': 'train', 'Parangaba-Mucuripe': 'train'}, 'poa': {'1': 'train'}, 'ljg': {'雪山观光火车': 'train'}, 'slc': {k: 'tram' for k in ('Blue', 'Red', 'Green')}, 'doh': {'Lusail Orange': 'tram', 'Lusail Pink': 'tram', 'Lusail Turq.': 'tram'}, 'yok': {'EN': 'tram'}, 'rio': {'Corcovado': 'cable'}, 'del': {'RRTS': 'train'}, 'bue': {'Tren Costa': 'train'}}


def kind(t, ref, c=''):
    r = t['route']
    if ref in KIND.get(c, {}): return KIND[c][ref]
    if '有轨' in t.get('name', '') or ref.startswith('MST'): return 'tram'
    if re.search('Maglev|磁浮', t.get('name', '')): return 'train'
    if r == 'light_rail' and re.match(r'F\d', ref): return 'cable'
    if r == 'light_rail': return 'tram' if re.match(r'T\d', ref) else 'subway'
    if ref == 'T6': return 'tram'
    return {'subway': 'subway', 'monorail': 'subway', 'funicular': 'cable', 'tram': 'tram', 'train': 'train', 'bus': 'bus'}[r]


def colour(c):
    c = {'white': '#ffffff', 'red': '#ff0000', 'blue': '#0000ff', 'green': '#008000', 'yellow': '#ffff00', 'orange': '#ffa500', 'black': '#000000',
         'orangered': '#ff4500', 'aqua': '#00ffff', 'purple': '#800080', 'violet': '#ee82ee', 'gray': '#808080', 'darkblue': '#00008b', 'deepskyblue': '#00bfff', 'brown': '#a52a2a', 'pink': '#ffc0cb'}.get(c.lower(), c.lower())
    c = re.sub(r'^#(\w)(\w)(\w)$', r'#\1\1\2\2\3\3', c)
    return c[1:] if re.fullmatch('#[0-9a-f]{6}', c) else ''


def line_name(t):
    ref = t.get('ref', '').strip()
    return ref or re.split(r'[:：(（]| - ', t.get('name', ''))[0].strip()


def build(d, c):
    with gzip.open(os.path.join(d, c + '.json.gz'), 'rt', encoding='utf-8') as f: j = json.load(f)
    date = j['osm3s']['timestamp_osm_base'][:10]
    node = {e['id']: e for e in j['elements'] if e['type'] == 'node'}
    rails = [[(g['lat'], g['lon']) for g in e['geometry'] if g] for e in j['elements'] if e['type'] == 'way']
    S, lines, notes, who = [], {}, [], collections.defaultdict(set)

    def station(m):
        t = m.get('tags') or node.get(m['ref'], {}).get('tags', {}); p = (m['lat'], m['lon'])
        bare = lambda n: TIDY[c].sub('', re.sub(r'駅.*(のりば|番線)$|^[^駅]*のりば$|(?<=[\u3040-\u9fff])駅$', '', re.sub(r'\s*[(（][^)）]*线[)）]$', '', n.strip()))).strip() if c in TIDY else re.sub(r'駅.*(のりば|番線)$|^[^駅]*のりば$|(?<=[\u3040-\u9fff])駅$', '', re.sub(r'\s*[(（][^)）]*线[)）]$', '', n.strip()))  # 木樨地（1号线）
        name = bare(t.get('name', '')); name = c in ENGLISH and bare(t.get('name:en', '')) or name; names = {n for n in (bare(t.get(k, '')) for k in ('name', 'name:zh-Hans', 'name:zh', 'name:en', 'name:tr', 'name:es', 'name:zh-Hant', 'name:fr')) if n}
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
        if c in BUS and (not BUS[c].search(t.get('operator', '')) or re.match('快速|EX|立命館', ref) or not t.get('ref') or r['id'] in (3720263, 3946069)): continue  # rapid ones run on a few days or hours only; the two: a piece of 京都バス 17, and an old number of bus 7
        if c in AIR and t['route'] == 'train' and not (c in KEEP and KEEP[c].search(' '.join(t.get(k, '') for k in ('ref', 'name', 'operator')))): continue
        if t.get('state') in ('proposed', 'construction', 'planned') or re.search('在建|规划|未开通|inşaat', t.get('name', '')):
            notes.append('not open: ' + label); continue
        if c in SKIP and not (c in KEEP and t['route'] == 'train') and SKIP[c].search(' '.join(t.get(k, '') for k in ('name', 'network', 'operator'))):
            notes.append('other city: ' + label); continue
        stops = [m for m in r['members'] if m['type'] == 'node' and m['role'].startswith('stop') and 'lat' in m]
        if r['id'] in STOPS: n, y, x = STOPS[r['id']]; stops.insert(0, {'type': 'node', 'ref': 0, 'lat': y, 'lon': x, 'tags': {'name': n}})
        if c in BUS and not stops: stops = [m for m in r['members'] if m['type'] == 'node' and m['role'].startswith('platform')]
        ways = [[(g['lat'], g['lon']) for g in m['geometry'] if g] for m in r['members']
                if m['type'] == 'way' and any(m.get('geometry') or ()) and not m['role'].startswith(('platform', 'station', 'entrance'))]
        raw = ref; ref = NAME.get(c, {}).get(ref, ref)
        if ref and CITY[c][1] is CN and ref == raw:
            ref = re.sub(r'^.{0,3}(?:地铁|轨道交通|轻轨)\s*(?=\w)', '', ref); ref = re.sub(r'(?<=\w)(?:号线|线)$', '', ref)
            if '云巴' in t.get('name', ''): ref = '云巴'
            x = c in ALSO and ALSO[c].search(' '.join(t.get(k, '') for k in ('network', 'operator', 'name')))
            if x and not ref.startswith(x[0]): ref = x[0] + ref
            ref = NAME.get(c, {}).get(ref, ref)
        if c in BUS and '京都バス' in t.get('operator', '') and '京都バス' not in ref: ref = '京都バス' + ref  # both companies have a 17
        if c in BUS: ref = NAME.get(c, {}).get(ref, ref)
        if c in WIDE:
            ref = region_line(c, t); a, b, y, x = CITY[c][0]
            stops = [m for m in stops if a <= m['lat'] <= y and b <= m['lon'] <= x]
        if ref is None: notes.append('left out: ' + label); continue
        if not stops and ways: stops = ends(t, ways)
        if len(stops) < 2 or not ways:
            notes.append(f'no stops or no track ({len(stops)} stops, {len(ways)} ways): {label}'); continue
        L = lines.setdefault((kind(t, ref, c), ref), {'e': {}, 'col': t.get('colour', ''), 'rel': []}); L['rel'].append(r['id']); who[kind(t, ref, c), ref].add(f"{t.get('name', '')} | {t.get('network', '')} | {t.get('operator', '')} | {len(stops)} stops")
        T = Track(ways, *LOOSE.get(c, ())); wide = None; prev = None
        for m in stops:
            if not (m.get('tags') or node.get(m['ref'], {}).get('tags', {})).get('name'):
                notes.append(f'stop without a name, passed over: {label} node {m["ref"]}'); continue
            if 'のりば' in (m.get('tags') or node.get(m['ref'], {}).get('tags', {})).get('name', '') and '駅' not in (m.get('tags') or node[m['ref']]['tags'])['name']: continue  # a platform's sign, no station's name
            i, at = station(m), T.snap((m['lat'], m['lon']))
            if prev and prev[0] != i:
                k = (min(i, prev[0]), max(i, prev[0]))
                far = metres(S[i]['p'][0], S[prev[0]]['p'][0])
                if k not in L['e'] and not (t['route'] == 'tram' and far > 6000):  # stops listed out of order
                    w = at and prev[1] and T.way(prev[1], at, far * 3 + 1500)
                    if not w and rails and (wide := wide or Track(ways + rails)):
                        a, b = wide.snap((S[prev[0]]['p'][0])), wide.snap((m['lat'], m['lon']))
                        w = a and b and wide.way(a, b, far * 1.6 + 300)
                        if w: notes.append(f"gap filled from the rails: {label}: {S[prev[0]]['name']} – {S[i]['name']}")
                    if w: L['e'][k] = w if prev[0] < i else w[::-1]
                    elif (c, ref) in STRAIGHT and far < 3000: L['e'][k] = [S[k[0]]['p'][0], S[k[1]]['p'][0]]
                    else: notes.append(f"gap: {label}: {S[prev[0]]['name']} – {S[i]['name']}, {far:.0f} m")
            prev = (i, at)
    if c in SHARED:
        a, b, name = SHARED[c]; one, two = lines[a]['e'], lines[b]['e']
        known = {x for k in two for x in k}
        for k in [k for k in one if known.issuperset(k)]: del one[k]
        part = {i for i, x in enumerate(S) if x['name'] == name}
        while more := {x for k in one if part & set(k) for x in k} - part: part |= more
        for k in [k for k in one if not part & set(k)]: two[k] = one.pop(k)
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
        for w in sorted(who[m, ref]): print('        ', w)
        group = {s: s for k in kept for s in k}
        def top(s):
            while group[s] != s: s = group[s]
            return s
        for a, b in kept: group[top(a)] = top(b)
        n = len({top(s) for s in group})
        if n > 1: print(f'  ! not connected: {n} parts')
        for (a, b), w in kept.items():
            far = metres(w[0], w[-1])
            if length(w) > far * 1.8 + 500: print(f"  ! long way round: {S[a]['name']} – {S[b]['name']}, {length(w):.0f} m for {far:.0f} m")
    for x, k in collections.Counter(notes).items(): print('  -', x, f'×{k}' if k > 1 else '')


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('fetch', 'build'): sys.exit(__doc__)
    cities = sys.argv[3:] or list(CITY)
    if sys.argv[1] == 'fetch': fetch(sys.argv[2], cities)
    else: [build(sys.argv[2], c) for c in cities]


if __name__ == '__main__': main()
