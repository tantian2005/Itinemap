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
# asked for on Dec 30 2026
CITY.update({
    'bre': ('不来梅', 'Bremen', 53.08, 8.81, 30, 0.1, 0.14), 'haj': ('汉诺威', 'Hannover', 52.375, 9.735, 35, 0.1, 0.14), 'bwe': ('不伦瑞克', 'Braunschweig', 52.264, 10.524, 12, 0.06, 0.08), 'agb': ('奥格斯堡', 'Augsburg', 48.367, 10.894, 14, 0.06, 0.08),
    'qfb': ('弗赖堡', 'Freiburg', 47.997, 7.846, 25, 0.05, 0.08), 'kae': ('卡尔斯鲁厄', 'Karlsruhe', 49.008, 8.4, 40, 0.08, 0.12), 'mhg': ('曼海姆', 'Mannheim', 49.482, 8.475, 30, 0.08, 0.1), 'hdb': ('海德堡', 'Heidelberg', 49.405, 8.69, 25, 0.05, 0.07),
    'qwu': ('维尔茨堡', 'Würzburg', 49.795, 9.932, 12, 0.05, 0.06), 'ulm': ('乌尔姆', 'Ulm', 48.398, 9.99, 12, 0.05, 0.07), 'ksf': ('卡塞尔', 'Kassel', 51.315, 9.49, 25, 0.07, 0.1), 'erf': ('埃尔福特', 'Erfurt', 50.977, 11.03, 12, 0.06, 0.08),
    'jna': ('耶拿', 'Jena', 50.927, 11.588, 10, 0.06, 0.06), 'hal': ('哈勒', 'Halle', 51.482, 11.97, 30, 0.07, 0.1), 'mgd': ('马格德堡', 'Magdeburg', 52.13, 11.63, 25, 0.09, 0.08), 'rlg': ('罗斯托克', 'Rostock', 54.1, 12.12, 25, 0.08, 0.08),
    'szw': ('什未林', 'Schwerin', 53.62, 11.41, 12, 0.07, 0.06), 'dtm': ('多特蒙德', 'Dortmund', 51.514, 7.463, 25, 0.08, 0.12), 'ess': ('埃森', 'Essen', 51.455, 7.012, 22, 0.07, 0.09), 'boc': ('波鸿', 'Bochum', 51.48, 7.22, 22, 0.07, 0.09),
    'dui': ('杜伊斯堡', 'Duisburg', 51.433, 6.76, 22, 0.09, 0.08), 'bfe': ('比勒费尔德', 'Bielefeld', 52.023, 8.53, 14, 0.08, 0.1), 'qmz': ('美因茨', 'Mainz', 50, 8.265, 14, 0.05, 0.06), 'qda': ('达姆施塔特', 'Darmstadt', 49.873, 8.651, 20, 0.09, 0.06),
    'scn': ('萨尔布吕肯', 'Saarbrücken', 49.235, 6.995, 30, 0.08, 0.1), 'bnj': ('波恩', 'Bonn', 50.735, 7.1, 25, 0.08, 0.09), 'chz': ('开姆尼茨', 'Chemnitz', 50.833, 12.925, 12, 0.06, 0.07), 'cbu': ('科特布斯', 'Cottbus', 51.76, 14.33, 12, 0.05, 0.06),
    'str': ('斯图加特', 'Stuttgart', 48.778, 9.18, 35, 0.09, 0.12), 'wup': ('伍珀塔尔', 'Wuppertal', 51.257, 7.15, 22, 0.05, 0.12), 'pdm': ('波茨坦', 'Potsdam', 52.395, 13.06, 10, 0.06, 0.07), 'krf': ('克雷费尔德', 'Krefeld', 51.33, 6.57, 14, 0.06, 0.08),
    'gra': ('格拉', 'Gera', 50.88, 12.08, 10, 0.06, 0.06), 'gol': ('格尔利茨', 'Görlitz', 51.14, 14.98, 8, 0.05, 0.05), 'des': ('德绍', 'Dessau', 51.835, 12.24, 8, 0.04, 0.05), 'nte': ('南特', 'Nantes', 47.215, -1.555, 14, 0.07, 0.1),
    'rns': ('雷恩', 'Rennes', 48.11, -1.678, 14, 0.05, 0.07), 'lil': ('里尔', 'Lille', 50.65, 3.09, 18, 0.1, 0.12), 'gnb': ('格勒诺布尔', 'Grenoble', 45.187, 5.725, 14, 0.09, 0.08), 'tuf': ('图尔', 'Tours', 47.393, 0.69, 10, 0.06, 0.05),
    'ane': ('昂热', 'Angers', 47.47, -0.555, 10, 0.05, 0.07), 'orr': ('奥尔良', 'Orléans', 47.89, 1.905, 14, 0.1, 0.07), 'lme': ('勒芒', 'Le Mans', 48.005, 0.198, 10, 0.05, 0.06), 'rhe': ('兰斯', 'Reims', 49.256, 4.032, 10, 0.06, 0.05),
    'dij': ('第戎', 'Dijon', 47.322, 5.04, 10, 0.05, 0.06), 'qbq': ('贝桑松', 'Besançon', 47.238, 6.02, 12, 0.05, 0.08), 'mlh': ('米卢斯', 'Mulhouse', 47.747, 7.338, 20, 0.05, 0.07), 'uro': ('鲁昂', 'Rouen', 49.42, 1.08, 12, 0.08, 0.06),
    'cfr': ('卡昂', 'Caen', 49.182, -0.36, 10, 0.05, 0.06), 'leh': ('勒阿弗尔', 'Le Havre', 49.503, 0.13, 10, 0.04, 0.07), 'bes': ('布雷斯特', 'Brest', 48.39, -4.487, 10, 0.05, 0.08), 'avn': ('阿维尼翁', 'Avignon', 43.945, 4.806, 8, 0.03, 0.04),
    'ebu': ('圣艾蒂安', 'Saint-Étienne', 45.437, 4.387, 12, 0.07, 0.05), 'cfe': ('克莱蒙费朗', 'Clermont-Ferrand', 45.785, 3.09, 12, 0.06, 0.06), 'val': ('瓦朗谢讷', 'Valenciennes', 50.358, 3.523, 25, 0.06, 0.12), 'bzr': ('布雷西亚', 'Brescia', 45.541, 10.22, 14, 0.06, 0.07),
    'cag': ('卡利亚里', 'Cagliari', 39.24, 9.12, 14, 0.06, 0.05), 'trs': ('的里雅斯特', 'Trieste', 45.665, 13.785, 10, 0.04, 0.04), 'mjv': ('穆尔西亚', 'Murcia', 38.005, -1.14, 12, 0.05, 0.07), 'alc': ('阿利坎特', 'Alicante', 38.37, -0.46, 60, 0.08, 0.1),
    'vit': ('维多利亚', 'Vitoria-Gasteiz', 42.85, -2.673, 10, 0.04, 0.06), 'utc': ('乌得勒支', 'Utrecht', 52.07, 5.1, 16, 0.06, 0.07), 'hag': ('海牙', 'The Hague', 52.07, 4.32, 28, 0.08, 0.12), 'gne': ('根特', 'Ghent', 51.05, 3.73, 12, 0.07, 0.06),
    'crl': ('沙勒罗瓦', 'Charleroi', 50.41, 4.435, 14, 0.06, 0.08), 'lgg': ('列日', 'Liège', 50.633, 5.58, 12, 0.06, 0.08), 'lau': ('洛桑', 'Lausanne', 46.53, 6.62, 25, 0.05, 0.09), 'lkm': ('卢塞恩', 'Lucerne', 47.05, 8.31, 28, 0.04, 0.06),
    'lnz': ('林茨', 'Linz', 48.29, 14.29, 35, 0.08, 0.08), 'szg': ('萨尔茨堡', 'Salzburg', 47.8, 13.045, 40, 0.06, 0.07), 'bhx': ('伯明翰', 'Birmingham', 52.5, -1.95, 25, 0.07, 0.13), 'shf': ('谢菲尔德', 'Sheffield', 53.38, -1.45, 18, 0.06, 0.12),
    'ncl': ('纽卡斯尔', 'Newcastle', 54.98, -1.55, 25, 0.1, 0.2), 'blk': ('布莱克浦', 'Blackpool', 53.85, -3.04, 18, 0.09, 0.04), 'poz': ('波兹南', 'Poznań', 52.408, 16.93, 45, 0.08, 0.1), 'lcj': ('罗兹', 'Łódź', 51.765, 19.457, 14, 0.1, 0.1),
    'szz': ('什切青', 'Szczecin', 53.428, 14.555, 14, 0.08, 0.08), 'ktw': ('卡托维兹', 'Katowice', 50.3, 18.95, 40, 0.12, 0.2), 'bzg': ('比得哥什', 'Bydgoszcz', 53.122, 18.03, 12, 0.05, 0.1), 'trq': ('托伦', 'Toruń', 53.02, 18.62, 10, 0.04, 0.09),
    'osz': ('奥尔什丁', 'Olsztyn', 53.77, 20.48, 10, 0.05, 0.05), 'czw': ('琴斯托霍瓦', 'Częstochowa', 50.8, 19.12, 10, 0.08, 0.05), 'gow': ('大波兰地区戈茹夫', 'Gorzów', 52.733, 15.24, 10, 0.04, 0.06), 'elb': ('埃尔布隆格', 'Elbląg', 54.165, 19.41, 8, 0.04, 0.04),
    'brq': ('布尔诺', 'Brno', 49.195, 16.608, 14, 0.08, 0.09), 'osr': ('俄斯特拉发', 'Ostrava', 49.825, 18.25, 16, 0.08, 0.13), 'plz': ('比尔森', 'Plzeň', 49.74, 13.378, 10, 0.05, 0.06), 'olo': ('奥洛穆茨', 'Olomouc', 49.594, 17.255, 8, 0.03, 0.05),
    'lib': ('利贝雷茨', 'Liberec', 50.75, 15.08, 16, 0.06, 0.1), 'bts': ('布拉迪斯拉发', 'Bratislava', 48.146, 17.11, 12, 0.07, 0.09), 'clj': ('克卢日', 'Cluj-Napoca', 46.775, 23.59, 12, 0.04, 0.1), 'tsr': ('蒂米什瓦拉', 'Timișoara', 45.753, 21.225, 10, 0.05, 0.06),
    'ias': ('雅西', 'Iași', 47.16, 27.585, 10, 0.05, 0.07), 'cra': ('克拉约瓦', 'Craiova', 44.317, 23.797, 12, 0.06, 0.08), 'gal': ('加拉茨', 'Galați', 45.437, 28.02, 10, 0.05, 0.07), 'arw': ('阿拉德', 'Arad', 46.18, 21.32, 25, 0.06, 0.08),
    'ors': ('奥拉迪亚', 'Oradea', 47.05, 21.93, 10, 0.05, 0.06), 'szd': ('塞格德', 'Szeged', 46.253, 20.147, 30, 0.05, 0.06), 'deb': ('德布勒森', 'Debrecen', 47.54, 21.625, 8, 0.05, 0.05), 'mcq': ('米什科尔茨', 'Miskolc', 48.1, 20.74, 12, 0.04, 0.1),
    'sjj': ('萨拉热窝', 'Sarajevo', 43.857, 18.37, 14, 0.05, 0.12), 'aar': ('奥胡斯', 'Aarhus', 56.19, 10.19, 70, 0.1, 0.1), 'ode': ('欧登塞', 'Odense', 55.39, 10.4, 12, 0.05, 0.08), 'lun': ('隆德', 'Lund', 55.713, 13.21, 8, 0.03, 0.05),
    'nrk': ('北雪平', 'Norrköping', 58.592, 16.185, 10, 0.05, 0.06), 'tmp': ('坦佩雷', 'Tampere', 61.498, 23.78, 14, 0.05, 0.16), 'trd': ('特隆赫姆', 'Trondheim', 63.42, 10.36, 10, 0.04, 0.08), 'den': ('丹佛', 'Denver', 39.72, -104.98, 55, 0.2, 0.2),
    'dfw': ('达拉斯', 'Dallas', 32.83, -96.83, 60, 0.22, 0.28), 'hou': ('休斯敦', 'Houston', 29.76, -95.37, 20, 0.12, 0.12), 'msp': ('明尼阿波利斯', 'Minneapolis', 44.94, -93.2, 25, 0.1, 0.13), 'stl': ('圣路易斯', 'St. Louis', 38.65, -90.2, 45, 0.15, 0.25),
    'phx': ('菲尼克斯', 'Phoenix', 33.46, -112, 35, 0.15, 0.2), 'clt': ('夏洛特', 'Charlotte', 35.225, -80.83, 25, 0.12, 0.1), 'pit': ('匹兹堡', 'Pittsburgh', 40.4, -80.01, 25, 0.08, 0.08), 'cle': ('克利夫兰', 'Cleveland', 41.47, -81.67, 25, 0.08, 0.2),
    'bwi': ('巴尔的摩', 'Baltimore', 39.32, -76.65, 35, 0.15, 0.15), 'smf': ('萨克拉门托', 'Sacramento', 38.57, -121.42, 40, 0.1, 0.2), 'sjc': ('圣何塞', 'San Jose', 37.35, -121.92, 25, 0.12, 0.15), 'dtt': ('底特律', 'Detroit', 42.332, -83.047, 5, 0.02, 0.03),
    'tus': ('图森', 'Tucson', 32.228, -110.965, 6, 0.03, 0.04), 'orf': ('诺福克', 'Norfolk', 36.85, -76.26, 14, 0.03, 0.08), 'cvg': ('辛辛那提', 'Cincinnati', 39.107, -84.514, 5, 0.02, 0.02), 'mci': ('堪萨斯城', 'Kansas City', 39.09, -94.585, 12, 0.07, 0.04),
    'sju': ('圣胡安', 'San Juan', 18.4, -66.08, 15, 0.05, 0.09), 'aus': ('奥斯汀', 'Austin', 30.32, -97.73, 55, 0.1, 0.08), 'yow': ('渥太华', 'Ottawa', 45.38, -75.69, 25, 0.1, 0.13), 'yeg': ('埃德蒙顿', 'Edmonton', 53.53, -113.49, 20, 0.1, 0.08),
    'ykf': ('滑铁卢', 'Waterloo', 43.46, -80.51, 14, 0.07, 0.05), 'bne': ('布里斯班', 'Brisbane', -27.45, 153.03, 110, 0.15, 0.15), 'per': ('珀斯', 'Perth', -31.95, 115.87, 65, 0.15, 0.15), 'akl': ('奥克兰', 'Auckland', -36.9, 174.78, 55, 0.1, 0.15),
    'ntl': ('纽卡斯尔（澳大利亚）', 'Newcastle NSW', -32.927, 151.77, 6, 0.02, 0.03), 'wlg': ('惠灵顿', 'Wellington', -41.25, 174.8, 100, 0.07, 0.1), 'kwj': ('光州', 'Gwangju', 35.155, 126.86, 20, 0.06, 0.12), 'cjj': ('大田', 'Daejeon', 36.34, 127.38, 16, 0.06, 0.1),
    'kch': ('高知', 'Kōchi', 33.555, 133.53, 14, 0.04, 0.12), 'utm': ('宇都宫', 'Utsunomiya', 36.56, 139.95, 18, 0.04, 0.1), 'hyd': ('海得拉巴', 'Hyderabad', 17.42, 78.46, 25, 0.09, 0.12), 'ayt': ('安塔利亚', 'Antalya', 36.91, 30.72, 25, 0.08, 0.1),
    'kon': ('科尼亚', 'Konya', 37.93, 32.5, 18, 0.09, 0.05), 'gzt': ('加济安泰普', 'Gaziantep', 37.065, 37.36, 12, 0.04, 0.06), 'izj': ('伊兹米特', 'İzmit', 40.77, 29.94, 10, 0.03, 0.05), 'add': ('亚的斯亚贝巴', 'Addis Ababa', 8.99, 38.77, 18, 0.07, 0.1),
    'rec': ('累西腓', 'Recife', -8.09, -34.94, 25, 0.07, 0.08), 'bcr': ('巴塞罗那近郊', 'Barcelona suburbs', 41.39, 2.15, 60, 0.06, 0.1), 'mdr': ('马德里近郊', 'Madrid suburbs', 40.42, -3.7, 60, 0.1, 0.1),
})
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
G = S + [('TRAM:(E|SC|N?L\\d|94|96S?|98|99|0)', None, None), (r'TRAM:(\d+)[ES]', 'tram', r'\1')]  # E, 1E: to the depot
PL = [(r'TRAM:(\d{1,2})[A-Z]?', 'tram', r'\1'), ('TRAM:.*', None, None)]
LINES.update({k: G for k in 'haj bwe agb qfb qwu ulm erf jna mgd rlg szw bfe qda cbu str gra gol des bnj chz'.split()})
LINES.update({k: PL for k in 'lcj szz bzg trq osz czw gow elb osr plz olo lib tsr ias gal ors'.split()})
LINES.update({
    'bre': [(r'SUBURBAN:RS\d+', 'train', None)] + G, 'kae': S + [(r'TRAM:(\d+)', 'tram', None), ('TRAM:.*', None, None)], 'hal': G, 'qmz': [('SUBURBAN:RE', None, None)] + S, 'pdm': [('TRAM:(9\\d)', 'tram', None)] + S,
    'mhg': S + [('TRAM:RNV (16|77|E)', None, None), (r'TRAM:RNV (\d+)A?', 'tram', r'\1'), ('TRAM:.*', None, None)], 'hdb': S + [(r'TRAM:RNV (\d+)A?', 'tram', r'\1'), ('TRAM:.*', None, None), ('AERIAL_LIFT:.*', None, None)],
    'ksf': [(r'SUBURBAN:(RT\d)', 'train', None), (r'TRAM:([1-8])', 'tram', None), ('TRAM:.*', None, None)], 'dtm': S + [(r'(?:SUBWAY|TRAM):(U\d+)', 'subway', r'\1'), ('SUBWAY:.*', None, None)],
    'ess': S + [(r'SUBWAY:(U\d+)', 'subway', None), ('SUBWAY:.*', None, None)], 'boc': S + [(r'SUBWAY:(302|305|306|308|309|310|316|318)', 'tram', r'\1'), (r'TRAM:(U35)', 'subway', None), ('SUBWAY:.*', None, None)],
    'dui': S + [(r'SUBWAY:(U79)', 'subway', None), ('SUBWAY:.*', None, None)], 'krf': S + [(r'TRAM:(04\d)', 'tram', None)], 'wup': S + [('OTHER:60', 'subway', 'Schwebebahn')], 'scn': [('SUBURBAN:S15DB', None, None), ('TRAM:S1', 'tram', 'S1')] + S,
    'rns': [('SUBWAY:([ab])', 'subway', None)], 'lil': [('TRAM:TRAM', 'tram', 'Tram')], 'rhe': [('TRAM:TRAM', 'tram', 'Tram')], 'uro': [('TRAM:M.tro', 'subway', 'Métro')], 'gnb': [('TRAM:([A-E])', 'tram', None), ('TRAM:.*', None, None), ('FUNICULAR:BUL', 'cable', 'Bastille')],
    'bes': [('AERIAL_LIFT:C', 'cable', 'Téléphérique')], 'ebu': [('TRAM:(T\\d)', 'tram', None), ('TRAM:.*', None, None)], 'mlh': [('TRAM:([123])', 'tram', None), ('TRAM:TT', 'tram', 'Tram-Train'), ('TRAM:.*', None, None)], 'nte': [('TRAM:([1-9])', 'tram', None), ('TRAM:.*', None, None)],
    'bzr': [('SUBWAY:.*', 'subway', 'Metro')], 'cag': [('TRAM:METROCA.*', 'tram', 'Metrocagliari'), ('TRAM:.*', None, None)], 'trs': [('TRAM:2', 'tram', 'Opicina')], 'mjv': [('TRAM:(L1B?)', 'tram', None), ('TRAM:.*', None, None)],
    'alc': [(r'(?:TRAM|SUBWAY):([1-59])', 'tram', None), ('TRAM:.*', None, None)], 'vit': [('TRAM:(TG\\d|41)', 'tram', None), ('TRAM:.*', None, None)], 'lau': S + [(r'REGIONAL_RAIL:(R\d)', 'train', None)], 'lkm': S, 'lnz': S + [(r'TRAM:(\d+)', 'tram', None)], 'szg': [('SUBURBAN:S([123])', 'train', r'S\1')],
    'bhx': [('TRAM:.*', 'tram', 'Metro')], 'shf': [('TRAM:BLUE', 'tram', 'Blue'), ('TRAM:YELL', 'tram', 'Yellow'), ('TRAM:PURP', 'tram', 'Purple'), ('TRAM:TT', 'tram', 'Tram Train')], 'ncl': [('SUBWAY:GRN', 'subway', 'Green'), ('SUBWAY:YEL', 'subway', 'Yellow')], 'blk': [('TRAM:.*', 'tram', 'Tram')],
    'poz': [(r'REGIONAL_RAIL:(PKM\d)', 'train', None), ('TRAM:201', None, None)] + PL, 'ktw': [(r'REGIONAL_RAIL:(S\d+)', 'train', None), (r'TRAM:T0', None, None)], 'brq': PL, 'bts': PL, 'sjj': PL, 'cra': [(r'TRAM:T(\d+)', 'tram', r'\1')], 'clj': [(r'TRAM:(10\d)L?', 'tram', r'\1')], 'arw': [(r'TRAM:(\d+)b?', 'tram', r'\1')],
    'szd': [(r'SUBURBAN:1A?', 'train', 'Tram-Train'), (r'TRAM:(\d)F?', 'tram', r'\1')], 'mcq': [(r'TRAM:(\d)V', 'tram', r'\1'), ('TRAM:.*', None, None)], 'aar': [('TRAM:(L\\d)', 'tram', None)], 'ode': [('TRAM:L', 'tram', 'Letbane')], 'lun': [('TRAM:1', 'tram', '1')], 'tmp': [('SUBURBAN:([MR])', 'train', None)],
    'den': [('REGIONAL_RAIL:([ABGN])', 'train', None)], 'dfw': [*((f'TRAM:{k.upper()}', 'tram', k) for k in ('Blue', 'Green', 'Orange', 'Red', 'Silver')), ('REGIONAL_RAIL:TRE', 'train', 'TRE'), ('FUNICULAR:620', 'tram', 'Streetcar'), ('FUNICULAR:425', None, None)], 'hou': [('TRAM:700', 'tram', 'Red'), ('TRAM:800', 'tram', 'Purple'), ('TRAM:900', 'tram', 'Green')],
    'stl': [('REGIONAL_RAIL:MLB', 'tram', 'Blue'), ('REGIONAL_RAIL:MLR', 'tram', 'Red')], 'phx': [('TRAM:SKYT', 'subway', 'Sky Train')], 'clt': [('TRAM:501', 'tram', 'Blue'), ('TRAM:510', 'tram', 'Gold')], 'pit': [('SUBWAY:BLUE', 'tram', 'Blue'), ('SUBWAY:RED', 'tram', 'Red'), ('SUBWAY:SLVR', 'tram', 'Silver'), ('FUNICULAR:DQI', 'cable', 'Duquesne'), ('FUNICULAR:MI', 'cable', 'Monongahela')],
    'cle': [('SUBWAY:RL', 'subway', 'Red'), ('TRAM:BL', 'tram', 'Blue'), ('TRAM:GL', 'tram', 'Green'), ('TRAM:WL', 'tram', 'Waterfront')], 'bwi': [('SUBWAY:.*', 'subway', 'Metro'), ('TRAM:.*', 'tram', 'Light Rail')], 'sjc': [('TRAM:(Blue|Green|Orange) Line', 'tram', r'\1'), ('TRAM:.*', None, None), ('SUBWAY:.*', None, None)],
    'dtt': [('TRAM:DPM', 'subway', 'People Mover')], 'tus': [('TRAM:700', 'tram', 'Sun Link'), ('TRAM:.*', None, None)], 'orf': [('TRAM:.*', 'tram', 'The Tide')], 'cvg': [('TRAM:.*', 'tram', 'Connector')], 'mci': [('TRAM:.*', 'tram', 'Streetcar')], 'sju': [('SUBWAY:.*', 'subway', 'Tren Urbano')], 'aus': [('TRAM:550', 'tram', 'Red')], 'ykf': [('TRAM:.*', 'tram', 'ION')],
    'bne': [(f'REGIONAL_RAIL:(?:BR(?:{k})|(?:{k})BR)', 'train', v) for k, v in {'BD': 'Airport', 'VL': 'Gold Coast', 'BN': 'Beenleigh', 'CA': 'Caboolture', 'NA|GY': 'Sunshine Coast', 'CL': 'Cleveland', 'DB': 'Doomben', 'FG': 'Ferny Grove', 'IP|RW': 'Ipswich', 'RP': 'Redcliffe', 'SH': 'Shorncliffe', 'SP': 'Springfield'}.items()],
    'per': [(r'REGIONAL_RAIL:(\S+) Line', 'train', r'\1')], 'akl': [('REGIONAL_RAIL:(E-W|O-W|S-C)', 'train', None)], 'ntl': [('TRAM:.*', 'tram', 'Light Rail')], 'wlg': [('REGIONAL_RAIL:(HVL|JVL|KPL|MEL|WRL)', 'train', None), ('FUNICULAR:.*', 'cable', 'Cable Car')],
    'kwj': [('SUBWAY:광주1호선', 'subway', '1'), ('TRAM:.*', None, None)], 'cjj': [('SUBWAY:대전1호선', 'subway', '1'), ('TRAM:.*', None, None)], 'kch': [('TRAM:.*', 'tram', 'とさでん')], 'utm': [('TRAM:.*', 'tram', 'ライトライン')],
    'hyd': [('SUBWAY:C1_RED', 'subway', 'Red'), ('SUBWAY:C2_GREEN', 'subway', 'Green'), ('SUBWAY:C3_BLUE', 'subway', 'Blue')], 'ayt': [(r'TRAM:(T\d)[AB]?', 'tram', r'\1')], 'kon': [('TRAM:150-.', 'tram', 'T1'), ('TRAM:151-.', 'tram', 'T2')], 'rec': [('SUBWAY:(Centro \\d|Sul)', 'subway', None)],
    'bcr': [(r'REGIONAL_RAIL:(R[1-8]|R2N|R2S|R50|R60|S\d)', 'train', None), (r'TRAM:(T\d)', 'tram', None), ('TRAM:.*|SUBWAY:.*|FUNICULAR:.*', None, None)], 'mdr': [(r'REGIONAL_RAIL:(C\d+[ab]?)', 'train', None), ('TRAM:.*', None, None)],
})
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
STRICT = {'lme'}  # its tracks run up and down the line between two stops
DIVERT = set('bre haj bwe agb qfb ksf erf jna hal mgd rlg gra bes boc poz lcj szz hag czw elb mlh ayt gne ktw brq arw szd trq alc'.split())  # their timetables hold every way round a building site
FOREIGN = ('kwj', 'cjj', 'kch', 'utm', 'tyo', 'sel', 'pus', 'tae', 'hkg', 'ath', 'skg', 'tlv')  # their stations' names are looked up in the map tiles
LOCAL = {'tyo', 'kmj', 'sof', 'kch', 'utm', 'hyd'}  # asked for in the local language as well, for the names on the signs
NIGHT = re.compile(r'N\d+')
KIND = {'SUBWAY': 'subway', 'TRAM': 'tram', 'FUNICULAR': 'cable', 'AERIAL_LIFT': 'cable', 'CABLE_CAR': 'cable'}
# what a station's name drags along: the city, the kind of stop, a platform
HOME = {**{k: v for k, v in (
    ('bre', 'Bremen'), ('haj', 'Hannover'), ('bwe', 'Braunschweig,|BS,'), ('agb', 'Augsburg,'), ('qfb', 'Freiburg,?'), ('kae', 'Karlsruhe|KA'), ('mhg', 'Mannheim,'), ('hdb', 'Heidelberg,'), ('qwu', 'Würzburg'), ('ulm', 'Ulm'), ('ksf', 'Kassel'), ('erf', 'Erfurt,'), ('jna', 'Jena,'), ('hal', 'Halle \\(Saale\\),|Halle'), ('mgd', 'Magdeburg,'), ('rlg', 'Rostock,'), ('szw', 'Schwerin'), ('dtm', 'Dortmund,?'), ('ess', 'Essen'), ('boc', 'Bochum'), ('dui', 'Duisburg'), ('bfe', 'Bielefeld,|Bi-'), ('qmz', 'Mainz,'), ('qda', 'Darmstadt'), ('bnj', 'Bonn'), ('chz', 'Chemnitz,'), ('cbu', 'Cottbus,'), ('wup', 'Wuppertal'), ('pdm', 'Potsdam,'), ('krf', 'Krefeld,?'), ('gra', 'Gera,'), ('gol', 'Görlitz'), ('des', 'Dessau,'), ('gnb', 'Grenoble,'), ('dij', 'DIJON'), ('cfe', 'Clermont-Ferrand'), ('bzr', 'Brescia,'), ('hag', 'Den Haag,'), ('utc', 'Utrecht,'), ('lgg', 'LIEGE|Liège'), ('lau', 'Lausanne,'), ('lkm', 'Luzern,'), ('lnz', 'Linz/Donau|Linz'), ('szg', 'Salzburg'), ('deb', 'Debrecen,'), ('mcq', 'Miskolc,'), ('szd', 'Szeged,'), ('brq', 'Brno,'), ('plz', 'Plzeň,'), ('olo', 'Olomouc,'), ('lib', 'Liberec,'), ('osr', 'Ostrava,'), ('bts', 'Bratislava,'))}, 'ber': '', 'fra': r'Frankfurt \(Main\)', 'cgn': 'Köln', 'dus': 'D-|Düsseldorf', 'nue': 'Nürnberg', 'drs': 'Dresden', 'lej': 'Leipzig,?', 'vie': 'Wien', 'inn': 'Innsbruck', 'grz': 'Graz', 'zrh': 'Zürich,', 'gva': 'Genève,', 'bsl': 'Basel,', 'brn': 'Bern,', 'anr': 'Antwerpen', 'ams': 'Amsterdam,', 'got': 'Göteborg', 'lux': 'Luxembourg,', 'waw': 'Warszawa'}
KEEP = re.compile(r'(Hbf|Hauptbahnhof|Bahnhof|Bf|HB|SBB|Bad Bf|Süd|Nord|West|Ost|Mitte|Messe|Flughafen|Airport|Central|Centraal|Centralstation|Station|Berchem|Zuid|Noord|Gare|Cornavin|Zentrum|Neustadt|Zoo|Stadion|Lotnisko|Zachodnia|Centralna|Wschodnia|Gdańska)\b')
UPPER = {'rhe', 'mlh', 'ebu', 'val', 'cag', 'dfw', 'pit', 'bwi', 'cle', 'dtt', 'yow', 'gzt', 'nap', 'cta', 'ank', 'mia', 'atl', 'hnl', 'yul', 'izm', 'cai', 'crl', 'stl', 'orf', 'mci', 'cvg', 'ayt', 'izj', 'dij', 'tus'}


_num, _ab = [(r' \d+$', '')], [(r' [A-E](?: \(Hr\))?$', '')]
NAME = {  # more of what a station's name drags along, city by city
    'crl': [(r' \(M\)$', ''), (r'^[A-Z-]{4,}(?: [A-Z-]{3,})* (?=[A-Z][a-z])', '')], 'lnz': [(r' b\.Linz', '')], 'czw': _num, 'trq': _num, 'arw': _num, 'elb': [(r' \d$', '')], 'sjj': _ab, 'tmp': _ab, 'szz': [(r'^\(tech\.\) ', '')],
    'ktw': [(r'^granica .*\((.*?)T?\)$', r'\1')], 'tus': [(r'^SL/(.*?) \(\w+\)$', r'\1')], 'cvg': [(r' Station - .*$', ''), (r' Station$', '')], 'mci': [(r' \(.*\)$', '')], 'sju': [(r'^Estación ', '')],
    'sjc': [(r'.*NOT A PUBLIC STOP.*', '')], 'cle': [(r' \(ref\.\)$', '')], 'rec': [(r' - \d{6}$', ''), (r'^T[iI] ', 'TI ')], 'bcr': [(r'\|.*', '')], 'utc': [(r'^Utrecht, ', ''), (r' \(H\)$', '')],
    'mhg': [(r', (?=(?:Haupt)?[Bb]ahnhof|Hbf)', ' ')], 'hdb': [(r', (?=(?:Haupt)?[Bb]ahnhof|Hbf)', ' ')], 'hag': [(r'^\'s-Gravenhage,? ', ''), (r' \((?:uit|in)staphalte\)$', ''), (r'^([^,]+), ', r'\1 ')], 'yeg': [(r' (?:Stop|Station)(?: Underground)?$', '')], 'osr': [(r'^[^,]+, ?(?=[A-ZÁČĎÉÍŇÓŘŠŤÚŽ])', ''), (r',(?=\S)', ', ')], 'lib': [(r',(?=\S)', ', ')],
    'tsr': [(r' \(.*\)$', '')], 'szd': [(r' \(.*\)$', '')], 'deb': [(r' \(.*\)$', '')], 'clj': [(r'(?: Nord| Sud| Est| Vest)? Tram(?= |$)', '')], 'ayt': [(r' ?[12]$', '')], 'gzt': [('\u0307', '')], 'kwj': [(r'\(.*?\)|역$', ''), ('역$', '')],
    'aar': [(r' \(Letbane\)$', '')], 'ode': [(r' \(Odense Letbane\)$', '')], 'shf': [(r' \((?:S Yorks )?Supertram\)$', '')], 'bhx': [(r' \(Midlands Metro Stop\)$', '')], 'ncl': [(r' \(Tyne & Wear Metro Station\)$', '')],
    'hou': [(r' [NSEW]B$', ''), (r' Stn$', '')], 'ykf': [(r'(?: Station)? - \w+bound$', '')], 'stl': [(r'(?i) METROLINK(?: STATION)?$', '')], 'per': [(r' Stn$', '')], 'akl': [(r' Train(?: Station)?$', '')], 'ntl': [(r' Light Rail$', '')], 'clt': [(r' Station CityLYNX$| CityLYNX$', ''), (r'/ ', '/')],
}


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
    for a, b in NAME.get(c, ()): n = re.sub(a, b, n)
    if not n: return None
    if c == 'tyo': n = re.sub(r'(?<=[\u3040-\u30ff\u3400-\u9fff々）)〉])\s+[A-Za-z\u00c0-\u017f].*$', '', n)  # 新宿 Shinjuku
    if c == 'tyo': n = re.sub(r'〈.*?〉', '', n)
    if c == 'scn': n = re.sub(r', (Saarbrücken)\b.*', '', n)
    if c == 'trs': n = re.sub(' - tramvia$', '', n)
    if c == 'bzr': n = re.sub(',? ?Metro$', '', n)
    n = re.sub(r'\s*\((?:West Midlands Metro|South Yorkshire Supertram|Tyne and Wear Metro Station|Blackpool Tramway|RNV|[NSEW]B|Tram/Bus)\)', '', n)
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
        low = (lambda s: s.replace('İ', 'i').replace('I', 'ı').lower()) if c in ('ank', 'izm', 'ayt', 'izj') else str.lower
        n = re.sub(r"[^\W\d_]+(?:['’][^\W\d_]+)?", lambda m: low(m[0]) if m.start() and n[m.start() - 1].isdigit() else m[0][0] + low(m[0][1:]), n)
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
                ok = max(metres(w[0], stop[a][:2]), metres(w[-1], stop[b][:2])) < 350 and (c not in STRICT or length(w) < far * 1.4 + 200) and length(w) <= min(far * 2.6 + 1000, metres(stop[a][:2], stop[b][:2]) * 2.8 + 1300)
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
            while True:  # a tram with four ends and more is a list of diversions: only the ways that are used about as often as the line's middle
                A = near(); B = []; most_of = max(few, .8) if kind == 'tram' and c in DIVERT and len([s for s in A if len(A[s]) == 1]) > 3 else few
                for s in A:
                    if len(A[s]) != 1: continue
                    way, x, last = [], s, None
                    while len(A[x]) == 1 and last is None or len(A[x]) == 2:
                        y = next(y for y in A[x] if y != last); way.append((min(x, y), max(x, y))); last, x = x, y
                    if len(A[x]) > 2: B.append((max(cnt[k] for k in way) / max(1, *(cnt[min(x, y), max(x, y)] for y in A[x])), way))
                B.sort(key=lambda x: x[0])
                if not B or B[0][0] >= most_of or len([s for s in A if len(A[s]) == 1]) < 3 and len(B[0][1]) > 3: break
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
