# -*- coding: utf-8 -*-
"""Itinemap official guide library: the source of every guide, written once in both languages.

    python tools/guides.py          check the guides and write them into index.html (guide-* blocks and SAMPLES)
    python tools/guides.py --check  only check
    python tools/guides.py --verify check, and fail if index.html differs from what this file writes

Rules every guide follows: it arrives and leaves through the same transport hub; every day starts and ends at
where you sleep; coordinates are checked with tools/verify_guides.py; only prices that are certain are written.
Each guide records when its line names, closing days, tickets and transfers were last checked (checked='YYYY-MM');
the check lists guides older than six months, and those should be checked again.
"""
import json
# place: id: (zh, en, local, lat, lng, kind, (desc zh, desc en), [(k zh, v zh, k en, v en)], link)
# stop: (place, time, end, mode, (leg zh, leg en), (note zh, note en))
N = ('', '')
G = []

# ======================= Paris, 3 days, in and out through CDG =======================
G.append(dict(id='paris', area=('法国', 'France'), title=('巴黎 3 日', 'Paris in 3 days'), checked='2026-12',
places={
 'cdg': ('戴高乐机场', 'Paris Charles de Gaulle Airport', 'Aéroport Paris-Charles-de-Gaulle', 49.0097, 2.5479, 'transport', ('Roissybus 直达歌剧院，约 75 分钟', 'The Roissybus runs straight to the Opéra in about 75 min'), [], ''),
 'hotel': ('歌剧院附近的酒店', 'Hotel near the Opéra', '', 48.8722, 2.3366, 'hotel', ('住 2 晚', '2 nights'), [], ''),
 'louvre': ('卢浮宫', 'The Louvre', 'Musée du Louvre', 48.8611, 2.3358, 'sight', ('从金字塔入口或 Carrousel 入口进', 'Enter by the Pyramid or the Carrousel entrance'), [('闭馆', '周二', 'Closed', 'Tuesdays'), ('门票', '官网订时段票', 'Tickets', 'timed tickets online')], 'https://www.louvre.fr'),
 'tuileries': ('杜乐丽花园', 'Tuileries Garden', 'Jardin des Tuileries', 48.8634, 2.3275, 'sight', ('卢浮宫和协和广场之间的花园', 'The garden between the Louvre and Concorde'), [], ''),
 'orsay': ('奥赛博物馆', "Musée d'Orsay", "Musée d'Orsay", 48.8600, 2.3266, 'sight', ('火车站改建的印象派博物馆', 'Impressionists in a former railway station'), [('闭馆', '周一', 'Closed', 'Mondays'), ('门票', '官网订时段票', 'Tickets', 'timed tickets online')], 'https://www.musee-orsay.fr'),
 'eiffel': ('埃菲尔铁塔', 'Eiffel Tower', 'Tour Eiffel', 48.8584, 2.2945, 'sight', ('登塔票在官网提前订', 'Book tickets to go up online in advance'), [], 'https://www.toureiffel.paris'),
 'trocadero': ('特罗卡德罗广场', 'Trocadéro', 'Place du Trocadéro', 48.8616, 2.2893, 'sight', ('看铁塔最好的位置', 'The classic view of the tower'), [], ''),
 'chapelle': ('圣礼拜堂', 'Sainte-Chapelle', 'Sainte-Chapelle', 48.8554, 2.3450, 'sight', ('上层整面的彩色玻璃窗', 'Walls of stained glass on the upper level'), [('门票', '官网订时段票', 'Tickets', 'timed tickets online')], 'https://www.sainte-chapelle.fr'),
 'notredame': ('巴黎圣母院', 'Notre-Dame', 'Cathédrale Notre-Dame de Paris', 48.8530, 2.3499, 'sight', ('2024 年 12 月修复后重新开放', 'Reopened in December 2024 after restoration'), [('门票', '免费，可在官网预约入场', 'Entry', 'Free; entry can be booked online')], 'https://www.notredamedeparis.fr'),
 'stlouis': ('圣路易岛', 'Île Saint-Louis', 'Île Saint-Louis', 48.8517, 2.3567, 'sight', ('安静的小岛，Berthillon 冰淇淋', 'A quiet island; Berthillon ice cream'), [], ''),
 'rosiers': ('玛黑区蔷薇街', 'Rue des Rosiers, Le Marais', 'Rue des Rosiers', 48.8572, 2.3590, 'food', ('犹太老街区，法拉费卷', 'The old Jewish quarter and its falafel'), [], ''),
 'vosges': ('孚日广场', 'Place des Vosges', 'Place des Vosges', 48.8556, 2.3655, 'sight', ('巴黎最古老的广场，雨果故居在一角', "Paris's oldest square, with Victor Hugo's house in one corner"), [], ''),
 'arc': ('凯旋门', 'Arc de Triomphe', 'Arc de Triomphe', 48.8738, 2.2950, 'sight', ('楼顶看十二条大道放射出去', 'From the top, twelve avenues radiate out'), [('门票', '官网订登顶票', 'Tickets', 'rooftop tickets online')], 'https://www.paris-arc-de-triomphe.fr'),
 'concorde': ('协和广场', 'Place de la Concorde', 'Place de la Concorde', 48.8656, 2.3212, 'sight', ('香榭丽舍大街的尽头', 'The end of the Champs-Élysées'), [], ''),
 'sacrecoeur': ('圣心大教堂', 'Sacré-Cœur', 'Basilique du Sacré-Cœur', 48.8867, 2.3431, 'sight', ('台阶上能俯瞰全城', 'The steps look over the whole city'), [('门票', '免费', 'Entry', 'Free')], 'https://www.sacre-coeur-montmartre.com'),
 'tertre': ('小丘广场', 'Place du Tertre', 'Place du Tertre', 48.8865, 2.3408, 'sight', ('蒙马特的画家广场', "Montmartre's painters' square"), [], ''),
 'lafayette': ('老佛爷百货', 'Galeries Lafayette', 'Galeries Lafayette Haussmann', 48.8738, 2.3320, 'food', ('玻璃穹顶，顶楼露台免费', 'The glass dome and a free rooftop terrace'), [], ''),
 'garnier': ('巴黎歌剧院', 'Palais Garnier', 'Palais Garnier', 48.8720, 2.3316, 'sight', ('大楼梯和夏加尔的穹顶画', "The grand staircase and Chagall's ceiling"), [('门票', '官网买参观票', 'Tickets', 'visit tickets online')], 'https://www.operadeparis.fr'),
 'versailles': ('凡尔赛宫', 'Palace of Versailles', 'Château de Versailles', 48.8049, 2.1204, 'backup', ('周一闭馆；RER C 到 Versailles Château Rive Gauche，约 40 分钟', 'Closed Mondays; RER C to Versailles Château Rive Gauche, about 40 min'), [], 'https://www.chateauversailles.fr'),
 'orangerie': ('橘园美术馆', "Musée de l'Orangerie", "Musée de l'Orangerie", 48.8638, 2.3227, 'backup', ('莫奈的《睡莲》，周二闭馆', "Monet's Water Lilies; closed Tuesdays"), [], 'https://www.musee-orangerie.fr'),
},
days=[
 (('抵达，卢浮宫和铁塔', 'Arrival, the Louvre and the tower'), ('卢浮宫周二闭馆，奥赛周一闭馆，两个都要提前订时段票。', 'The Louvre closes on Tuesdays and the Orsay on Mondays; book timed tickets for both.'), [
  ('cdg', '07:30', '08:15', 'bus', ('08:15–09:30 Roissybus 戴高乐机场–歌剧院；09:30–09:40 步行', '08:15–09:30 Roissybus, CDG to Opéra; 09:30–09:40 walk'), N),
  ('hotel', '09:40', '09:50', 'walk', ('09:50–10:05 步行经歌剧院大道', "09:50–10:05 walk down Avenue de l'Opéra"), ('先寄存行李', 'Leave the luggage first')),
  ('louvre', '10:05', '13:00', 'walk', ('13:00–13:10 步行', '13:00–13:10 walk'), ('先看《蒙娜丽莎》，再去人少的展厅', 'See the Mona Lisa first, then the quieter wings')),
  ('tuileries', '13:10', '14:00', 'walk', ('14:00–14:15 步行过 Léopold-Sédar-Senghor 人行桥', '14:00–14:15 walk over the Léopold-Sédar-Senghor footbridge'), ('花园里的咖啡馆吃午饭', 'Lunch at a café in the garden')),
  ('orsay', '14:15', '16:40', 'train', ('16:45–16:55 RER C 奥赛博物馆–埃菲尔铁塔站；16:55–17:10 步行', "16:45–16:55 RER C, Musée d'Orsay to Champ de Mars–Tour Eiffel; 16:55–17:10 walk"), ('五楼的印象派展厅和大钟', 'The Impressionists and the great clock on the fifth floor')),
  ('eiffel', '17:10', '19:30', 'walk', ('19:30–19:45 步行过耶拿桥', "19:30–19:45 walk over the Pont d'Iéna"), N),
  ('trocadero', '19:45', '21:00', 'subway', ("21:05–21:25 地铁 9 号线 Trocadéro–Chaussée d'Antin", "21:05–21:25 Metro line 9, Trocadéro to Chaussée d'Antin"), ('天黑后每个整点铁塔闪灯 5 分钟', 'After dark the tower sparkles for 5 minutes on the hour')),
  ('hotel', '21:30', '', '', N, N),
 ]),
 (('西岱岛、玛黑区和凯旋门', 'Île de la Cité, the Marais and the Arc'), ('圣礼拜堂要提前订时段票。', 'Book a timed ticket for the Sainte-Chapelle.'), [
  ('hotel', '', '08:40', 'subway', ('08:40–08:55 地铁 7 号线 Opéra–Pont Neuf；08:55–09:05 步行', '08:40–08:55 Metro line 7, Opéra to Pont Neuf; 08:55–09:05 walk'), N),
  ('chapelle', '09:05', '10:15', 'walk', ('10:15–10:25 步行', '10:15–10:25 walk'), ('晴天上午玻璃窗最亮', 'The glass glows brightest on a sunny morning')),
  ('notredame', '10:25', '11:30', 'walk', ('11:30–11:40 步行过圣路易桥', '11:30–11:40 walk over the Pont Saint-Louis'), N),
  ('stlouis', '11:40', '12:30', 'walk', ('12:30–12:50 步行', '12:30–12:50 walk'), N),
  ('rosiers', '12:50', '14:30', 'walk', ('14:30–14:40 步行', '14:30–14:40 walk'), ('午饭吃法拉费卷，再逛逛小店', 'Falafel for lunch, then the boutiques')),
  ('vosges', '14:40', '15:30', 'subway', ('15:30–15:40 步行到 Saint-Paul；15:40–16:00 地铁 1 号线 Saint-Paul–Charles de Gaulle-Étoile', '15:30–15:40 walk to Saint-Paul; 15:40–16:00 Metro line 1, Saint-Paul to Charles de Gaulle–Étoile'), N),
  ('arc', '16:05', '17:30', 'walk', ('17:30–18:15 沿香榭丽舍大街步行', '17:30–18:15 walk down the Champs-Élysées'), ('走地下通道过去，不要横穿环岛', 'Use the underpass; never cross the roundabout')),
  ('concorde', '18:15', '18:40', 'subway', ('18:40–18:50 地铁 8 号线 Concorde–Opéra', '18:40–18:50 Metro line 8, Concorde to Opéra'), N),
  ('hotel', '18:55', '', '', N, ('晚饭在歌剧院附近', 'Dinner around the Opéra')),
 ]),
 (('蒙马特和返程', 'Montmartre and home'), ('退房后把行李寄存在酒店，坐傍晚的航班。', 'Leave the luggage at the hotel after checking out; take an evening flight.'), [
  ('hotel', '', '08:30', 'subway', ('08:30–08:40 步行到 Trinité；08:40–08:50 地铁 12 号线 Trinité–Abbesses；08:50–09:05 步行上坡', '08:30–08:40 walk to Trinité; 08:40–08:50 Metro line 12, Trinité to Abbesses; 08:50–09:05 walk uphill'), N),
  ('sacrecoeur', '09:05', '10:15', 'walk', ('10:15–10:20 步行', '10:15–10:20 walk'), N),
  ('tertre', '10:20', '11:20', 'car', ('11:20–11:40 打车', '11:20–11:40 taxi'), N),
  ('lafayette', '11:40', '13:20', 'walk', ('13:20–13:25 步行', '13:20–13:25 walk'), ('午饭在 Lafayette Gourmet 美食馆', 'Lunch at Lafayette Gourmet')),
  ('garnier', '13:25', '14:40', 'walk', ('14:40–14:50 步行', '14:40–14:50 walk'), N),
  ('hotel', '14:50', '15:10', 'bus', ('15:15–16:30 Roissybus 歌剧院–戴高乐机场', '15:15–16:30 Roissybus, Opéra to CDG'), ('取行李', 'Collect the luggage')),
  ('cdg', '16:30', '', '', N, ('国际航班至少提前 2 小时到', 'Arrive at least 2 hours before an international flight')),
 ]),
], backups=['versailles', 'orangerie']))

# ======================= Chengdu, 5 days, in and out through Tianfu airport =======================
G.append(dict(id='chengdu', area=('中国', 'China'), title=('成都 5 日', 'Chengdu in 5 days'), checked='2026-12',
places={
 'tfu': ('成都天府国际机场', 'Chengdu Tianfu International Airport', '', 30.3036, 104.4457, 'transport', ('坐地铁 18 号线进城约 1 小时', 'About an hour to the city on Metro line 18'), [], ''),
 'hotel': ('春熙路附近的酒店', 'Hotel near Chunxi Road', '', 30.6560, 104.0785, 'hotel', ('住 4 晚', '4 nights'), [], ''),
 'taikoo': ('大慈寺和太古里', 'Daci Temple and Taikoo Li', '', 30.6568, 104.0830, 'sight', ('千年古寺旁的步行街区', 'A pedestrian quarter around a thousand-year-old temple'), [('大慈寺门票', '免费', 'Daci Temple', 'Free')], ''),
 'panda': ('成都大熊猫繁育研究基地', 'Chengdu Research Base of Giant Panda Breeding', '', 30.7432, 104.1329, 'sight', ('早上熊猫最活跃，尽量开门就到', 'Pandas are most active in the morning; arrive at opening'), [('开放', '07:30–18:00', 'Hours', '07:30–18:00'), ('门票', '55 元', 'Entry', '¥55')], 'https://www.panda.org.cn'),
 'wenshu': ('文殊院', 'Wenshu Monastery', '', 30.6779, 104.0702, 'sight', ('禅寺和素斋馆', 'A Zen temple with a vegetarian restaurant'), [('门票', '免费', 'Entry', 'Free')], ''),
 'renmin': ('人民公园', "People's Park", '', 30.6597, 104.0548, 'sight', ('鹤鸣茶社喝盖碗茶', 'Lidded-bowl tea at the Heming teahouse'), [], ''),
 'kuanzhai': ('宽窄巷子', 'Kuanzhai Alley', '', 30.6662, 104.0508, 'sight', ('清代老街，晚上灯亮以后更好看', 'Qing-era lanes, best after dark'), [], ''),
 'cd_east': ('成都东站', 'Chengdu East Railway Station', '', 30.6311, 104.1395, 'transport', ('去乐山的高铁从这里出发', 'High-speed trains to Leshan leave from here'), [], ''),
 'leshan_st': ('乐山站', 'Leshan Railway Station', '', 29.6046, 103.7097, 'transport', ('', ''), [], ''),
 'leshan': ('乐山大佛', 'Leshan Giant Buddha', '', 29.5447, 103.7698, 'sight', ('71 米高的唐代石刻坐佛，世界遗产', 'A 71 m Tang-dynasty Buddha carved into the cliff; World Heritage'), [('门票', '80 元', 'Entry', '¥80'), ('游览', '3–4 小时', 'Visit', '3–4 hours')], ''),
 'djy': ('都江堰景区', 'Dujiangyan Irrigation System', '', 31.0034, 103.6093, 'sight', ('两千多年前修的水利工程，还在用', 'A 2,000-year-old irrigation system still in use'), [('门票', '80 元', 'Entry', '¥80')], ''),
 'qingcheng': ('青城山前山', 'Mount Qingcheng (Front Mountain)', '', 30.9074, 103.5625, 'sight', ('道教名山，可以坐索道上下山', 'A Taoist mountain, with a cable car up and down'), [], ''),
 'wuhou': ('武侯祠', 'Wuhou Shrine', '', 30.6478, 104.0457, 'sight', ('纪念诸葛亮和刘备的祠庙', 'Shrine to Zhuge Liang and Liu Bei'), [('开放', '08:00–18:00', 'Hours', '08:00–18:00'), ('门票', '50 元', 'Entry', '¥50')], ''),
 'jinli': ('锦里', 'Jinli Street', '', 30.6487, 104.0474, 'food', ('武侯祠旁的小吃街', 'A snack street next to Wuhou Shrine'), [], ''),
 'dufu': ('杜甫草堂', 'Du Fu Thatched Cottage', '', 30.6629, 104.0262, 'sight', ('杜甫住过的地方，园林很安静', "Du Fu's home, with quiet gardens"), [('门票', '50 元', 'Entry', '¥50')], ''),
 'sanxingdui': ('三星堆博物馆', 'Sanxingdui Museum', '', 31.0019, 104.2167, 'backup', ('青铜面具和神树，从成都开车约 1 小时', 'Bronze masks and spirit trees, about an hour from Chengdu by car'), [], ''),
 'huanglongxi': ('黄龙溪古镇', 'Huanglongxi Ancient Town', '', 30.3176, 103.9690, 'backup', ('府河边的古镇，半日游', 'An old river town for half a day'), [], ''),
},
days=[
 (('抵达成都', 'Arrive in Chengdu'), ('晚饭在春熙路吃火锅。', 'Hotpot for dinner on Chunxi Road.'), [
  ('tfu', '13:30', '14:10', 'subway', ('14:10–15:10 地铁 18 号线 天府机场–火车南站；15:15–15:35 地铁 1 号线 到天府广场；15:40–15:45 地铁 2 号线 到春熙路；15:45–15:55 步行', '14:10–15:10 Metro line 18 to South Railway Station; 15:15–15:35 line 1 to Tianfu Square; 15:40–15:45 line 2 to Chunxi Road; 15:45–15:55 walk'), N),
  ('hotel', '15:55', '16:30', 'walk', ('16:30–16:40 步行', '16:30–16:40 walk'), N),
  ('taikoo', '16:40', '19:30', 'walk', ('19:30–19:40 步行', '19:30–19:40 walk'), ('逛到天黑', 'Stay until the lights come on')),
  ('hotel', '19:40', '', '', N, N),
 ]),
 (('熊猫和老成都', 'Pandas and old Chengdu'), ('早饭在酒店吃。', 'Breakfast at the hotel.'), [
  ('hotel', '', '07:15', 'car', ('07:15–07:45 打车', '07:15–07:45 taxi'), N),
  ('panda', '07:45', '11:00', 'subway', ('11:10–11:45 地铁 3 号线 熊猫大道–红星桥；11:45–12:00 步行', '11:10–11:45 Metro line 3, Panda Avenue to Hongxing Bridge; 11:45–12:00 walk'), N),
  ('wenshu', '12:00', '13:30', 'subway', ('13:30–13:45 地铁 1 号线 文殊院–天府广场；13:45–14:00 步行', '13:30–13:45 Metro line 1, Wenshu Monastery to Tianfu Square; 13:45–14:00 walk'), ('素斋当午饭', 'Vegetarian lunch')),
  ('renmin', '14:00', '16:30', 'walk', ('16:30–16:50 步行', '16:30–16:50 walk'), N),
  ('kuanzhai', '16:50', '19:30', 'car', ('19:30–19:50 打车', '19:30–19:50 taxi'), ('晚饭在巷子里吃', 'Dinner in the lanes')),
  ('hotel', '19:50', '', '', N, N),
 ]),
 (('乐山大佛', 'Leshan Giant Buddha'), ('高铁票提前买。大佛景区走九曲栈道从佛头下到佛脚，节假日排队很长。', 'Buy train tickets ahead. The Nine-Turn Plank Road runs from the head to the feet; queues are long on holidays.'), [
  ('hotel', '', '07:00', 'subway', ('07:00–07:20 地铁 2 号线 春熙路–成都东客站', '07:00–07:20 Metro line 2, Chunxi Road to Chengdu East'), N),
  ('cd_east', '07:25', '07:50', 'train', ('07:50–08:50 高铁 成都东–乐山', '07:50–08:50 high-speed train, Chengdu East to Leshan'), N),
  ('leshan_st', '08:50', '09:00', 'car', ('09:00–09:30 打车到大佛景区', '09:00–09:30 taxi to the Buddha'), N),
  ('leshan', '09:30', '13:30', 'car', ('13:30–14:00 打车回乐山站', '13:30–14:00 taxi back to Leshan Station'), ('午饭吃跷脚牛肉', 'Qiaojiao beef soup for lunch')),
  ('leshan_st', '14:00', '14:30', 'train', ('14:30–15:30 高铁 乐山–成都东；15:40–16:00 地铁 2 号线 到春熙路', '14:30–15:30 high-speed train to Chengdu East; 15:40–16:00 Metro line 2 to Chunxi Road'), N),
  ('hotel', '16:05', '', '', N, N),
 ]),
 (('都江堰和青城山', 'Dujiangyan and Mount Qingcheng'), ('城际列车从火车北站出发。', 'Intercity trains leave from the North Railway Station.'), [
  ('hotel', '', '07:30', 'train', ('07:30–07:50 地铁 1 号线 天府广场–火车北站；08:10–08:50 成灌城际 成都–都江堰；08:50–09:10 打车', '07:30–07:50 Metro line 1 to North Railway Station; 08:10–08:50 intercity train to Dujiangyan; 08:50–09:10 taxi'), N),
  ('djy', '09:10', '12:30', 'car', ('12:30–13:00 打车', '12:30–13:00 taxi'), ('鱼嘴、飞沙堰、宝瓶口和安澜索桥', 'The Fish Mouth, Flying Sand Weir, Bottle-Neck Channel and the Anlan bridge')),
  ('qingcheng', '13:00', '16:30', 'train', ('16:30–16:45 打车到青城山站；17:00–17:50 成灌城际 青城山–成都；17:55–18:15 地铁 1 号线、2 号线 到春熙路', '16:30–16:45 taxi to Qingchengshan Station; 17:00–17:50 intercity train to Chengdu; 17:55–18:15 Metro lines 1 and 2 to Chunxi Road'), N),
  ('hotel', '18:20', '', '', N, N),
 ]),
 (('武侯祠、杜甫草堂和返程', 'Wuhou Shrine, Du Fu Cottage and home'), ('退房后把行李寄存在酒店。', 'Leave the luggage at the hotel after checking out.'), [
  ('hotel', '', '08:30', 'car', ('08:30–08:50 打车', '08:30–08:50 taxi'), N),
  ('wuhou', '08:50', '10:30', 'walk', ('10:30–10:35 步行', '10:30–10:35 walk'), N),
  ('jinli', '10:35', '12:00', 'car', ('12:00–12:20 打车', '12:00–12:20 taxi'), ('早午饭吃小吃', 'Street food for brunch')),
  ('dufu', '12:20', '13:40', 'car', ('13:40–14:05 打车回酒店', '13:40–14:05 taxi back to the hotel'), N),
  ('hotel', '14:05', '14:25', 'subway', ('14:25–14:45 地铁 2 号线、1 号线 到火车南站；14:50–15:50 地铁 18 号线 到天府机场', '14:25–14:45 Metro lines 2 and 1 to South Railway Station; 14:50–15:50 Metro line 18 to Tianfu Airport'), ('取行李', 'Collect the luggage')),
  ('tfu', '15:50', '', '', N, N),
 ]),
], backups=['sanxingdui', 'huanglongxi']))

# ======================= Switzerland, 7 days, in and out through Zurich Airport =======================
G.append(dict(id='swiss', area=('瑞士', 'Switzerland'), title=('瑞士 7 日', 'Switzerland in 7 days'), checked='2026-12',
places={
 'zrh': ('苏黎世机场', 'Zurich Airport', 'Flughafen Zürich', 47.4502, 8.5622, 'transport', ('火车站就在航站楼下面', 'The railway station is right under the terminals'), [], ''),
 'zurich_hb': ('苏黎世火车总站', 'Zürich HB', 'Zürich Hauptbahnhof', 47.3779, 8.5403, 'transport', ('', ''), [], ''),
 'grossmuenster': ('苏黎世老城', 'Zurich Old Town', 'Grossmünster', 47.3700, 8.5441, 'sight', ('大教堂双塔和利马特河', 'The twin towers of the Grossmünster over the Limmat'), [], ''),
 'hotel_luz': ('琉森老城的酒店', 'Hotel in Lucerne old town', '', 47.0520, 8.3060, 'hotel', ('住 2 晚', '2 nights'), [], ''),
 'kapell': ('卡佩尔廊桥', 'Chapel Bridge', 'Kapellbrücke', 47.0517, 8.3077, 'sight', ('14 世纪的木廊桥和水塔', 'A 14th-century covered bridge and water tower'), [], ''),
 'lion': ('狮子纪念碑', 'Lion Monument', 'Löwendenkmal', 47.0585, 8.3105, 'sight', ('崖壁上的垂死雄狮', 'The dying lion carved in the rock'), [], ''),
 'luz_pier': ('琉森游船码头', 'Lucerne boat pier', 'Luzern Bahnhofquai', 47.0510, 8.3100, 'transport', ('火车站对面上船', 'Opposite the railway station'), [], ''),
 'vitznau': ('菲茨瑙', 'Vitznau', 'Vitznau', 47.0100, 8.4840, 'transport', ('换齿轨火车上瑞吉山', 'Change to the cog railway up the Rigi'), [], ''),
 'rigi': ('瑞吉山顶', 'Rigi Kulm', 'Rigi Kulm', 47.0565, 8.4852, 'sight', ('“山中女王”，看琉森湖和阿尔卑斯', '"Queen of the Mountains": the lakes and the Alps'), [], 'https://www.rigi.ch'),
 'hotel_int': ('因特拉肯的酒店', 'Hotel in Interlaken', '', 46.6880, 7.8600, 'hotel', ('住 3 晚', '3 nights'), [], ''),
 'int_ost': ('因特拉肯东站', 'Interlaken Ost', 'Interlaken Ost', 46.6908, 7.8693, 'transport', ('', ''), [], ''),
 'harder': ('哈德昆', 'Harder Kulm', 'Harder Kulm', 46.6983, 7.8549, 'sight', ('缆车 10 分钟，看少女峰和两个湖', 'A 10-minute funicular to views of the Jungfrau and both lakes'), [], ''),
 'grindelwald': ('格林德瓦总站', 'Grindelwald Terminal', 'Grindelwald Terminal', 46.6240, 8.0209, 'transport', ('艾格快线缆车从这里出发', 'The Eiger Express gondola starts here'), [], ''),
 'jungfraujoch': ('少女峰', 'Jungfraujoch', 'Jungfraujoch', 46.5474, 7.9806, 'sight', ('欧洲海拔最高的火车站，3454 米', "Europe's highest railway station, 3,454 m"), [('车票', '官网订座', 'Tickets', 'reserve seats online')], 'https://www.jungfrau.ch'),
 'kleine': ('小沙伊德格', 'Kleine Scheidegg', 'Kleine Scheidegg', 46.5853, 7.9614, 'transport', ('正对艾格峰北壁', 'Right under the Eiger north face'), [], ''),
 'lauterbrunnen': ('劳特布伦嫩', 'Lauterbrunnen', 'Lauterbrunnen', 46.5902, 7.9062, 'sight', ('施陶河瀑布从崖顶落下', 'The Staubbach Falls drop from the cliff'), [], ''),
 'muerren': ('米伦', 'Mürren', 'Mürren', 46.5590, 7.8925, 'sight', ('不通汽车的崖顶小镇', 'A car-free village on the cliff top'), [], ''),
 'hotel_zer': ('采尔马特的酒店', 'Hotel in Zermatt', '', 46.0207, 7.7491, 'hotel', ('住 1 晚', '1 night'), [], ''),
 'zermatt': ('采尔马特站', 'Zermatt station', 'Zermatt', 46.0244, 7.7481, 'transport', ('镇上不通汽车', 'The village is car-free'), [], ''),
 'gornergrat': ('戈尔内格拉特', 'Gornergrat', 'Gornergrat', 45.9838, 7.7846, 'sight', ('正对马特洪峰，3089 米', 'Facing the Matterhorn at 3,089 m'), [], 'https://www.gornergrat.ch'),
 'pilatus': ('皮拉图斯山', 'Mount Pilatus', 'Pilatus', 46.9790, 8.2550, 'backup', ('琉森的另一座山，世界最陡的齿轨铁路', "Lucerne's other mountain, with the world's steepest cog railway"), [], ''),
 'schilthorn': ('雪朗峰', 'Schilthorn', 'Schilthorn', 46.5580, 7.8350, 'backup', ('从米伦坐缆车上去的旋转餐厅', 'A revolving restaurant by cable car from Mürren'), [], ''),
},
days=[
 (('抵达苏黎世，去琉森', 'Zurich, then Lucerne'), ('瑞士通票包含大部分火车、游船和瑞吉山，少女峰和戈尔内格拉特有折扣。', 'The Swiss Travel Pass covers most trains, boats and the Rigi, with discounts on the Jungfraujoch and Gornergrat.'), [
  ('zrh', '08:00', '08:30', 'train', ('08:30–08:45 火车 机场–苏黎世总站', '08:30–08:45 train, airport to Zürich HB'), N),
  ('zurich_hb', '08:45', '08:50', 'walk', ('08:50–09:10 步行沿车站大街', '08:50–09:10 walk down Bahnhofstrasse'), ('行李寄存在车站', 'Leave the luggage at the station')),
  ('grossmuenster', '09:10', '12:00', 'walk', ('12:00–12:15 步行', '12:00–12:15 walk'), ('河边吃午饭', 'Lunch by the river')),
  ('zurich_hb', '12:15', '12:35', 'train', ('12:35–13:20 IR 苏黎世–琉森；13:20–13:30 步行', '12:35–13:20 IR, Zürich to Luzern; 13:20–13:30 walk'), N),
  ('hotel_luz', '13:30', '14:00', 'walk', ('14:00–14:10 步行', '14:00–14:10 walk'), N),
  ('kapell', '14:10', '15:30', 'walk', ('15:30–15:45 步行', '15:30–15:45 walk'), N),
  ('lion', '15:45', '16:30', 'walk', ('16:30–16:45 步行', '16:30–16:45 walk'), N),
  ('hotel_luz', '16:45', '', '', N, N),
 ]),
 (('瑞吉山', 'Mount Rigi'), ('游船和齿轨火车都在瑞士通票里。', 'The boat and the cog railway are on the Swiss Travel Pass.'), [
  ('hotel_luz', '', '09:00', 'walk', ('09:00–09:10 步行', '09:00–09:10 walk'), N),
  ('luz_pier', '09:10', '09:15', 'boat', ('09:15–10:15 游船 琉森–菲茨瑙', '09:15–10:15 boat, Lucerne to Vitznau'), N),
  ('vitznau', '10:15', '10:25', 'train', ('10:25–10:55 齿轨火车 菲茨瑙–瑞吉山顶', '10:25–10:55 cog railway, Vitznau to Rigi Kulm'), N),
  ('rigi', '10:55', '14:00', 'train', ('14:00–14:35 齿轨火车下山', '14:00–14:35 cog railway down'), ('山顶餐厅吃午饭', 'Lunch at the summit')),
  ('vitznau', '14:35', '14:45', 'boat', ('14:45–15:45 游船回琉森', '14:45–15:45 boat back to Lucerne'), N),
  ('luz_pier', '15:45', '15:50', 'walk', ('15:50–16:00 步行', '15:50–16:00 walk'), N),
  ('hotel_luz', '16:00', '', '', N, N),
 ]),
 (('到因特拉肯', 'To Interlaken'), ('沿途经过布吕尼格山口和布里恩茨湖。', 'The line crosses the Brünig Pass and runs along Lake Brienz.'), [
  ('hotel_luz', '', '09:30', 'train', ('09:30–09:40 步行到琉森站；09:40–11:30 琉森–因特拉肯快车 到因特拉肯东', '09:30–09:40 walk to Luzern station; 09:40–11:30 Luzern–Interlaken Express to Interlaken Ost'), N),
  ('int_ost', '11:30', '11:40', 'walk', ('11:40–11:50 步行', '11:40–11:50 walk'), N),
  ('hotel_int', '11:50', '12:30', 'cable', ('12:30–12:40 步行；12:40–12:50 哈德缆车', '12:30–12:40 walk; 12:40–12:50 Harder funicular'), ('先寄存行李', 'Leave the luggage first')),
  ('harder', '12:50', '15:00', 'cable', ('15:00–15:10 缆车下山；15:10–15:20 步行', '15:00–15:10 funicular down; 15:10–15:20 walk'), ('山顶餐厅吃午饭，看少女峰三峰', 'Lunch facing the Eiger, Mönch and Jungfrau')),
  ('hotel_int', '15:20', '', '', N, N),
 ]),
 (('少女峰', 'Jungfraujoch'), ('挑晴天去。山顶 3454 米，动作放慢；少女峰铁路要订座。', 'Pick a clear day. At 3,454 m, take it slowly; the Jungfrau Railway needs a seat reservation.'), [
  ('hotel_int', '', '07:45', 'train', ('07:45–07:55 步行到因特拉肯东；08:05–08:40 BOB 火车 到格林德瓦总站', '07:45–07:55 walk to Interlaken Ost; 08:05–08:40 BOB train to Grindelwald Terminal'), N),
  ('grindelwald', '08:40', '08:50', 'train', ('08:50–09:05 艾格快线缆车 到艾格冰川站；09:10–09:35 少女峰铁路 到少女峰站', '08:50–09:05 Eiger Express to Eigergletscher; 09:10–09:35 Jungfrau Railway to Jungfraujoch'), N),
  ('jungfraujoch', '09:35', '12:30', 'train', ('12:45–13:15 少女峰铁路 到小沙伊德格', '12:45–13:15 Jungfrau Railway to Kleine Scheidegg'), ('斯芬克斯观景台、冰宫和阿莱奇冰川', 'The Sphinx terrace, the Ice Palace and the Aletsch Glacier')),
  ('kleine', '13:15', '14:15', 'train', ('14:15–14:55 WAB 齿轨火车 到劳特布伦嫩；15:05–15:25 BOB 火车 到因特拉肯东', '14:15–14:55 WAB cog railway to Lauterbrunnen; 15:05–15:25 BOB train to Interlaken Ost'), ('看着艾格北壁吃午饭', 'Lunch under the Eiger north face')),
  ('hotel_int', '15:35', '', '', N, N),
 ]),
 (('劳特布伦嫩山谷和米伦', 'Lauterbrunnen and Mürren'), ('', ''), [
  ('hotel_int', '', '09:00', 'train', ('09:00–09:10 步行到因特拉肯东；09:15–09:35 BOB 火车 到劳特布伦嫩', '09:00–09:10 walk to Interlaken Ost; 09:15–09:35 BOB train to Lauterbrunnen'), N),
  ('lauterbrunnen', '09:35', '11:00', 'train', ('11:00–11:10 缆车 到 Grütschalp；11:15–11:30 火车 到米伦', '11:00–11:10 cable car to Grütschalp; 11:15–11:30 train to Mürren'), N),
  ('muerren', '11:30', '15:30', 'train', ('15:30–15:50 火车和缆车回劳特布伦嫩；16:05–16:25 BOB 火车 到因特拉肯东', '15:30–15:50 train and cable car back to Lauterbrunnen; 16:05–16:25 BOB train to Interlaken Ost'), ('午饭看对面的少女峰', 'Lunch looking across at the Jungfrau')),
  ('hotel_int', '16:35', '', '', N, N),
 ]),
 (('去采尔马特', 'To Zermatt'), ('采尔马特不通汽车，镇上用电瓶车。', 'Zermatt is car-free; electric taxis run in the village.'), [
  ('hotel_int', '', '08:30', 'train', ('08:30–08:40 步行到因特拉肯东；08:40–09:05 火车 到施皮茨；09:15–09:40 火车 施皮茨–菲斯普；09:45–10:50 马特洪-哥达铁路 菲斯普–采尔马特', '08:30–08:40 walk to Interlaken Ost; 08:40–09:05 train to Spiez; 09:15–09:40 train, Spiez to Visp; 09:45–10:50 Matterhorn Gotthard Bahn, Visp to Zermatt'), N),
  ('zermatt', '10:50', '11:00', 'walk', ('11:00–11:10 步行', '11:00–11:10 walk'), N),
  ('hotel_zer', '11:10', '11:40', 'train', ('11:40–11:45 步行；11:45–12:20 戈尔内格拉特齿轨铁路', '11:40–11:45 walk; 11:45–12:20 Gornergrat Railway'), ('先寄存行李', 'Leave the luggage first')),
  ('gornergrat', '12:20', '15:30', 'train', ('15:30–16:05 齿轨铁路下山；16:05–16:15 步行', '15:30–16:05 railway down; 16:05–16:15 walk'), ('回程在 Rotenboden 站下车，走到 Riffelsee 看马特洪峰倒影', 'On the way down, get off at Rotenboden and walk to the Riffelsee for the reflection')),
  ('hotel_zer', '16:15', '', '', N, ('傍晚在镇上看马特洪峰', 'Watch the Matterhorn from the village at dusk')),
 ]),
 (('返程', 'Home'), ('采尔马特到苏黎世机场约 3.5 小时，留足时间。', 'Zermatt to Zurich Airport takes about 3½ hours; leave plenty of time.'), [
  ('hotel_zer', '', '08:30', 'walk', ('08:30–08:40 步行', '08:30–08:40 walk'), N),
  ('zermatt', '08:40', '08:50', 'train', ('08:50–09:55 马特洪-哥达铁路 采尔马特–菲斯普；10:05–12:15 火车 菲斯普–苏黎世机场', '08:50–09:55 Matterhorn Gotthard Bahn to Visp; 10:05–12:15 train, Visp to Zurich Airport'), N),
  ('zrh', '12:15', '', '', N, ('国际航班至少提前 2 小时到', 'Arrive at least 2 hours before an international flight')),
 ]),
], backups=['pilatus', 'schilthorn']))

# ======================= Japan, 14 days, in and out through Haneda =======================
G.append(dict(id='japan', area=('日本', 'Japan'), title=('日本 14 日', 'Japan in 14 days'), checked='2026-12',
places={
 'hnd': ('羽田机场第 3 航站楼', 'Haneda Airport Terminal 3', '羽田空港第3ターミナル', 35.5437, 139.7684, 'transport', ('国际航班', 'International flights'), [], ''),
 'hotel_tyo': ('新宿站附近的酒店', 'Hotel near Shinjuku Station', '', 35.6909, 139.7003, 'hotel', ('住 3 晚', '3 nights'), [], ''),
 'tocho': ('东京都厅展望室', 'Tokyo Metropolitan Government observatory', '東京都庁展望室', 35.6896, 139.6922, 'sight', ('45 楼的免费观景台，晴天能看到富士山', 'A free 45th-floor observatory; Mount Fuji on clear days'), [('门票', '免费', 'Entry', 'Free')], ''),
 'omoide': ('思出横丁', 'Omoide Yokocho', '思い出横丁', 35.6929, 139.6995, 'food', ('新宿站旁的烤串小巷', 'Yakitori alleys by Shinjuku Station'), [], ''),
 'meiji': ('明治神宫', 'Meiji Jingu', '明治神宮', 35.6764, 139.6993, 'sight', ('城市中心的大片森林', 'A forest in the middle of the city'), [('门票', '免费', 'Entry', 'Free')], 'https://www.meijijingu.or.jp'),
 'takeshita': ('竹下通', 'Takeshita Street', '竹下通り', 35.6715, 139.7031, 'sight', ('原宿的潮流小街和可丽饼', "Harajuku's youth-fashion street and crêpes"), [], ''),
 'omotesando': ('表参道', 'Omotesando', '表参道', 35.6672, 139.7087, 'sight', ('榉树大道两边是名家设计的店铺', 'A zelkova avenue of architect-designed shops'), [], ''),
 'shibuya': ('涩谷十字路口', 'Shibuya Crossing', '渋谷スクランブル交差点', 35.6595, 139.7005, 'sight', ('八公像就在路口旁', 'The Hachiko statue is right by it'), [], ''),
 'sky': ('涩谷 SKY', 'Shibuya Sky', '渋谷スカイ', 35.6585, 139.7022, 'sight', ('楼顶的露天观景台', 'Open-air rooftop deck'), [('门票', '官网提前订日落时段', 'Tickets', 'book a sunset slot online')], 'https://www.shibuya-scramble-square.com/sky/'),
 'tsukiji': ('筑地场外市场', 'Tsukiji Outer Market', '築地場外市場', 35.6654, 139.7707, 'food', ('海鲜丼、玉子烧，早上最热闹', 'Seafood bowls and tamagoyaki; busiest in the morning'), [], ''),
 'hamarikyu': ('滨离宫恩赐庭园', 'Hama-rikyu Gardens', '浜離宮恩賜庭園', 35.6600, 139.7633, 'sight', ('海水引入的江户大名庭园', 'An Edo-era garden with tidal ponds'), [('门票', '300 日元', 'Entry', '¥300')], ''),
 'sensoji': ('浅草寺', 'Senso-ji', '浅草寺', 35.7148, 139.7967, 'sight', ('雷门和仲见世商店街', 'Kaminarimon gate and Nakamise street'), [('门票', '免费', 'Entry', 'Free')], 'https://www.senso-ji.jp'),
 'skytree': ('东京晴空塔', 'Tokyo Skytree', '東京スカイツリー', 35.7101, 139.8107, 'sight', ('634 米，天望甲板在 350 米', '634 m tall, with a deck at 350 m'), [], 'https://www.tokyo-skytree.jp'),
 'hotel_hak': ('箱根汤本的温泉旅馆', 'Ryokan in Hakone-Yumoto', '箱根湯本の旅館', 35.2326, 139.1060, 'hotel', ('住 1 晚，晚饭和早饭在旅馆吃', '1 night, with dinner and breakfast'), [], ''),
 'gora': ('强罗', 'Gora', '強羅', 35.2502, 139.0480, 'transport', ('从登山电车换缆车', 'Change from the mountain railway to the cable car'), [], ''),
 'owakudani': ('大涌谷', 'Owakudani', '大涌谷', 35.2442, 139.0198, 'sight', ('火山喷气地和黑鸡蛋，晴天看富士山', 'Volcanic vents and black eggs; Mount Fuji on clear days'), [], ''),
 'togendai': ('桃源台', 'Togendai', '桃源台', 35.2380, 138.9950, 'transport', ('换芦之湖海盗船', 'Change to the Lake Ashi sightseeing cruise'), [], ''),
 'hakone_shrine': ('箱根神社', 'Hakone Shrine', '箱根神社', 35.2049, 139.0254, 'sight', ('芦之湖边的水中鸟居', 'The torii standing in Lake Ashi'), [], ''),
 'odawara': ('小田原站', 'Odawara Station', '小田原駅', 35.2564, 139.1554, 'transport', ('新干线换乘站', 'Shinkansen stop'), [], ''),
 'hotel_kyo': ('京都站附近的酒店', 'Hotel near Kyoto Station', '', 34.9872, 135.7605, 'hotel', ('住 3 晚', '3 nights'), [], ''),
 'kiyomizu': ('清水寺', 'Kiyomizu-dera', '清水寺', 34.9949, 135.7850, 'sight', ('悬在山坡上的木造清水舞台', 'The wooden stage over the hillside'), [], 'https://www.kiyomizudera.or.jp'),
 'sannenzaka': ('二年坂·三年坂', 'Ninenzaka & Sannenzaka', '二寧坂・産寧坂', 34.9961, 135.7810, 'sight', ('石板坡道，两边是老店', 'Stone-paved lanes lined with old shops'), [], ''),
 'yasaka': ('八坂神社', 'Yasaka Shrine', '八坂神社', 35.0037, 135.7785, 'sight', ('祇园的守护神社', "Gion's guardian shrine"), [('门票', '免费', 'Entry', 'Free')], ''),
 'gion': ('祇园花见小路', 'Hanamikoji, Gion', '花見小路通', 35.0033, 135.7752, 'sight', ('傍晚最有气氛', 'At its best around dusk'), [], ''),
 'inari': ('伏见稻荷大社', 'Fushimi Inari Taisha', '伏見稲荷大社', 34.9671, 135.7727, 'sight', ('上万座朱红鸟居', 'Thousands of vermilion torii'), [('开放', '全天', 'Open', '24 hours'), ('门票', '免费', 'Entry', 'Free')], 'https://inari.jp'),
 'nishiki': ('锦市场', 'Nishiki Market', '錦市場', 35.0050, 135.7649, 'food', ('“京都的厨房”，多数店 17:00 左右关门', '"Kyoto\'s kitchen"; most stalls close around 17:00'), [], ''),
 'nijo': ('二条城', 'Nijo Castle', '二条城', 35.0142, 135.7481, 'sight', ('德川将军的城，走廊踩上去会“唱歌”', "The shoguns' castle with singing nightingale floors"), [], 'https://nijo-jocastle.city.kyoto.lg.jp'),
 'bamboo': ('岚山竹林小径', 'Arashiyama Bamboo Grove', '竹林の小径', 35.0170, 135.6713, 'sight', ('8 点前人最少', 'Quietest before 8:00'), [], ''),
 'tenryuji': ('天龙寺', 'Tenryu-ji', '天龍寺', 35.0158, 135.6737, 'sight', ('世界遗产，曹源池庭园', 'World Heritage temple with the Sogenchi garden'), [], 'https://www.tenryuji.com'),
 'togetsukyo': ('渡月桥', 'Togetsukyo Bridge', '渡月橋', 35.0129, 135.6778, 'sight', ('桂川上的木桥', 'The wooden bridge over the Katsura'), [], ''),
 'kinkakuji': ('金阁寺', 'Kinkaku-ji', '金閣寺', 35.0394, 135.7292, 'sight', ('贴金箔的舍利殿倒映在镜湖池', 'The gold-leaf pavilion over its pond'), [('门票', '500 日元', 'Entry', '¥500')], 'https://www.shokoku-ji.jp/kinkakuji/'),
 'todaiji': ('东大寺', 'Todai-ji', '東大寺', 34.6890, 135.8398, 'sight', ('世界最大的木造建筑之一，里面是大佛', 'One of the largest wooden buildings, home to the Great Buddha'), [], 'https://www.todaiji.or.jp'),
 'nara_park': ('奈良公园', 'Nara Park', '奈良公園', 34.6851, 135.8430, 'sight', ('上千头鹿，鹿饼在路边买', 'Over a thousand deer; deer crackers are sold along the paths'), [], ''),
 'kasuga': ('春日大社', 'Kasuga Taisha', '春日大社', 34.6812, 135.8484, 'sight', ('上千盏石灯笼和铜灯笼', 'Thousands of stone and bronze lanterns'), [], ''),
 'hotel_osa': ('难波站附近的酒店', 'Hotel near Namba', '', 34.6660, 135.5010, 'hotel', ('住 2 晚', '2 nights'), [], ''),
 'osaka_castle': ('大阪城天守阁', 'Osaka Castle', '大阪城天守閣', 34.6873, 135.5262, 'sight', ('天守阁里是历史博物馆', 'A history museum inside the keep'), [], 'https://www.osakacastle.net'),
 'kuromon': ('黑门市场', 'Kuromon Market', '黒門市場', 34.6654, 135.5065, 'food', ('海鲜和小吃', 'Seafood and snacks'), [], ''),
 'shinsekai': ('新世界·通天阁', 'Shinsekai and Tsutenkaku', '新世界・通天閣', 34.6525, 135.5063, 'food', ('昭和风的老街，炸串', 'An old-style quarter famous for kushikatsu'), [], ''),
 'dotonbori': ('道顿堀', 'Dotonbori', '道頓堀', 34.6687, 135.5013, 'food', ('固力果跑步人招牌，章鱼烧和大阪烧', 'The Glico sign, takoyaki and okonomiyaki'), [], ''),
 'hotel_hir': ('广岛站附近的酒店', 'Hotel near Hiroshima Station', '', 34.3970, 132.4760, 'hotel', ('住 1 晚', '1 night'), [], ''),
 'peace': ('和平纪念公园', 'Peace Memorial Park', '平和記念公園', 34.3925, 132.4527, 'sight', ('原爆圆顶和和平纪念资料馆', 'The Atomic Bomb Dome and the Peace Memorial Museum'), [], 'https://hpmmuseum.jp'),
 'itsukushima': ('严岛神社', 'Itsukushima Shrine', '厳島神社', 34.2959, 132.3199, 'sight', ('海上大鸟居，涨潮时像浮在水上', 'The great torii that seems to float at high tide'), [], ''),
 'hotel_kaz': ('金泽站附近的酒店', 'Hotel near Kanazawa Station', '', 36.5770, 136.6500, 'hotel', ('住 2 晚', '2 nights'), [], ''),
 'higashi': ('东茶屋街', 'Higashi Chaya District', 'ひがし茶屋街', 36.5724, 136.6664, 'sight', ('江户时代的茶屋老街，金箔冰淇淋', 'Edo-era teahouse streets; gold-leaf ice cream'), [], ''),
 'kenrokuen': ('兼六园', 'Kenroku-en', '兼六園', 36.5621, 136.6627, 'sight', ('日本三大名园之一', "One of Japan's three great gardens"), [('门票', '320 日元', 'Entry', '¥320')], ''),
 'kz_castle': ('金泽城公园', 'Kanazawa Castle Park', '金沢城公園', 36.5653, 136.6592, 'sight', ('兼六园对面，石垣和白墙', 'Across from Kenroku-en: stone walls and white towers'), [('门票', '免费', 'Entry', 'Free')], ''),
 'museum21': ('金泽 21 世纪美术馆', '21st Century Museum of Contemporary Art', '金沢21世紀美術館', 36.5608, 136.6582, 'sight', ('“游泳池”装置作品，周一闭馆', 'Home of "The Swimming Pool"; closed Mondays'), [], 'https://www.kanazawa21.jp'),
 'omicho': ('近江町市场', 'Omicho Market', '近江町市場', 36.5714, 136.6567, 'food', ('海鲜丼和金泽寿司', 'Seafood bowls and Kanazawa sushi'), [], ''),
 'hotel_tst': ('东京站附近的酒店', 'Hotel near Tokyo Station', '', 35.6800, 139.7680, 'hotel', ('住 1 晚', '1 night'), [], ''),
 'tokyo_st': ('东京站丸之内站舍', 'Tokyo Station Marunouchi Building', '東京駅丸の内駅舎', 35.6812, 139.7660, 'sight', ('1914 年的红砖站舍', 'The 1914 red-brick station'), [], ''),
 'ginza': ('银座', 'Ginza', '銀座', 35.6717, 139.7650, 'sight', ('百货公司和老店', 'Department stores and old shops'), [], ''),
 'garden': ('皇居东御苑', 'Imperial Palace East Gardens', '皇居東御苑', 35.6857, 139.7576, 'sight', ('江户城本丸遗址', 'The grounds of the old Edo Castle keep'), [('闭园', '周一、周五', 'Closed', 'Mondays and Fridays'), ('门票', '免费', 'Entry', 'Free')], ''),
 'himeji': ('姬路城', 'Himeji Castle', '姫路城', 34.8394, 134.6939, 'backup', ('白鹭城，从新大阪坐新干线约 30 分钟', 'The White Heron Castle, about 30 min from Shin-Osaka by Shinkansen'), [], ''),
 'shirakawago': ('白川乡', 'Shirakawa-go', '白川郷', 36.2578, 136.9069, 'backup', ('合掌造村落，从金泽坐巴士约 75 分钟', 'Thatched gassho farmhouses, about 75 min from Kanazawa by bus'), [], ''),
 'teamlab': ('teamLab Planets', 'teamLab Planets', 'チームラボプラネッツ', 35.6491, 139.7898, 'backup', ('光影艺术馆，要提前订票', 'Immersive digital art; book ahead'), [], 'https://www.teamlab.art/e/planets/'),
},
days=[
 (('抵达东京', 'Arrive in Tokyo'), ('第一天轻松一点，晚上在新宿逛逛。', 'An easy first day; an evening around Shinjuku.'), [
  ('hnd', '12:00', '12:45', 'train', ('12:45–13:05 京急 羽田机场第 3 航站楼–品川；13:15–13:35 JR 山手线 品川–新宿；13:35–13:45 步行', '12:45–13:05 Keikyu, Haneda T3 to Shinagawa; 13:15–13:35 JR Yamanote Line to Shinjuku; 13:35–13:45 walk'), N),
  ('hotel_tyo', '13:45', '15:30', 'walk', ('15:30–15:45 步行', '15:30–15:45 walk'), ('办好入住休息一下', 'Check in and rest')),
  ('tocho', '15:45', '17:00', 'walk', ('17:00–17:15 步行', '17:00–17:15 walk'), N),
  ('omoide', '17:15', '19:30', 'walk', ('19:30–19:40 步行', '19:30–19:40 walk'), ('晚饭吃烤串', 'Yakitori for dinner')),
  ('hotel_tyo', '19:40', '', '', N, N),
 ]),
 (('原宿和涩谷', 'Harajuku and Shibuya'), ('涩谷 SKY 提前订日落时段。', 'Book a sunset slot for Shibuya Sky.'), [
  ('hotel_tyo', '', '09:00', 'train', ('09:00–09:05 JR 山手线 新宿–原宿；09:05–09:15 步行', '09:00–09:05 JR Yamanote Line to Harajuku; 09:05–09:15 walk'), N),
  ('meiji', '09:15', '10:30', 'walk', ('10:30–10:40 步行', '10:30–10:40 walk'), N),
  ('takeshita', '10:40', '11:40', 'walk', ('11:40–11:50 步行', '11:40–11:50 walk'), N),
  ('omotesando', '11:50', '14:00', 'walk', ('14:00–14:25 步行经 Cat Street', '14:00–14:25 walk down Cat Street'), ('午饭在表参道', 'Lunch on Omotesando')),
  ('shibuya', '14:25', '16:20', 'walk', ('16:20–16:30 步行', '16:20–16:30 walk'), N),
  ('sky', '16:30', '18:30', 'train', ('18:40–18:50 JR 山手线 涩谷–新宿', '18:40–18:50 JR Yamanote Line to Shinjuku'), N),
  ('hotel_tyo', '18:55', '', '', N, N),
 ]),
 (('筑地、浅草和晴空塔', 'Tsukiji, Asakusa and Skytree'), ('滨离宫到浅草的水上巴士班次少，提前查好时刻表。', 'Water buses from Hama-rikyu to Asakusa are few; check the timetable first.'), [
  ('hotel_tyo', '', '07:30', 'subway', ('07:30–07:50 都营大江户线 新宿西口–筑地市场', '07:30–07:50 Toei Oedo Line to Tsukijishijo'), N),
  ('tsukiji', '07:55', '09:30', 'walk', ('09:30–09:45 步行', '09:30–09:45 walk'), ('早饭在这里吃', 'Breakfast here')),
  ('hamarikyu', '09:45', '11:00', 'boat', ('11:00–11:35 东京水上巴士 滨离宫–浅草', '11:00–11:35 Tokyo water bus to Asakusa'), N),
  ('sensoji', '11:40', '13:30', 'walk', ('13:30–13:50 步行过隅田川', '13:30–13:50 walk across the Sumida River'), ('午饭在浅草', 'Lunch in Asakusa')),
  ('skytree', '13:50', '16:00', 'train', ('16:10–16:15 半藏门线 押上–锦糸町；16:20–16:50 JR 总武线 锦糸町–新宿', '16:10–16:15 Hanzomon Line to Kinshicho; 16:20–16:50 JR Sobu Line to Shinjuku'), N),
  ('hotel_tyo', '17:00', '', '', N, N),
 ]),
 (('箱根', 'Hakone'), ('箱根周游券包含浪漫特快以外的箱根交通，大件行李可以用宅急便寄到京都。', 'The Hakone Free Pass covers the local transport; send big luggage ahead to Kyoto by takkyubin.'), [
  ('hotel_tyo', '', '08:30', 'train', ('08:40–10:10 小田急浪漫特快 新宿–箱根汤本；10:10–10:20 步行', '08:40–10:10 Odakyu Romancecar, Shinjuku to Hakone-Yumoto; 10:10–10:20 walk'), N),
  ('hotel_hak', '10:20', '10:40', 'train', ('10:40–11:20 箱根登山电车 箱根汤本–强罗', '10:40–11:20 Hakone Tozan Railway to Gora'), ('先寄存行李', 'Leave the luggage first')),
  ('gora', '11:20', '11:30', 'cable', ('11:30–11:40 登山缆车 到早云山；11:45–12:00 箱根空中缆车 到大涌谷', '11:30–11:40 cable car to Sounzan; 11:45–12:00 Hakone Ropeway to Owakudani'), N),
  ('owakudani', '12:00', '13:15', 'cable', ('13:15–13:40 箱根空中缆车 到桃源台', '13:15–13:40 Hakone Ropeway to Togendai'), ('午饭和黑鸡蛋', 'Lunch and a black egg')),
  ('togendai', '13:40', '13:50', 'boat', ('13:50–14:30 芦之湖海盗船 桃源台–元箱根', '13:50–14:30 Lake Ashi cruise to Moto-Hakone'), N),
  ('hakone_shrine', '14:40', '15:40', 'bus', ('15:50–16:30 箱根登山巴士 元箱根–箱根汤本', '15:50–16:30 Hakone Tozan bus to Hakone-Yumoto'), N),
  ('hotel_hak', '16:30', '', '', N, ('泡温泉，吃旅馆的怀石晚饭', 'Hot spring and a kaiseki dinner at the ryokan')),
 ]),
 (('去京都，东山', 'To Kyoto: Higashiyama'), ('坐新干线右手边（E 座）看富士山。', 'Sit on the right (seat E) of the Shinkansen for Mount Fuji.'), [
  ('hotel_hak', '', '09:30', 'train', ('09:30–09:45 箱根登山铁道 箱根汤本–小田原', '09:30–09:45 train, Hakone-Yumoto to Odawara'), N),
  ('odawara', '09:45', '10:00', 'train', ('10:00–11:55 东海道新干线 光号 小田原–京都；11:55–12:05 步行', '10:00–11:55 Tokaido Shinkansen (Hikari), Odawara to Kyoto; 11:55–12:05 walk'), N),
  ('hotel_kyo', '12:05', '13:00', 'bus', ('13:00–13:20 打车或巴士', '13:00–13:20 taxi or bus'), ('寄存行李，在车站吃午饭', 'Leave the luggage and have lunch at the station')),
  ('kiyomizu', '13:20', '14:40', 'walk', ('14:40–14:50 步行下坡', '14:40–14:50 walk downhill'), N),
  ('sannenzaka', '14:50', '16:00', 'walk', ('16:00–16:15 步行', '16:00–16:15 walk'), N),
  ('yasaka', '16:15', '16:45', 'walk', ('16:45–16:55 步行', '16:45–16:55 walk'), N),
  ('gion', '16:55', '19:00', 'car', ('19:00–19:15 打车回京都站', '19:00–19:15 taxi to Kyoto Station'), ('花见小路旁的私家小巷禁止游客进入；在附近吃晚饭', 'The private side alleys are closed to visitors; dinner nearby')),
  ('hotel_kyo', '19:15', '', '', N, N),
 ]),
 (('伏见稻荷、锦市场和二条城', 'Fushimi Inari, Nishiki and Nijo Castle'), ('伏见稻荷要早去。', 'Go to Fushimi Inari early.'), [
  ('hotel_kyo', '', '07:30', 'train', ('07:30–07:35 JR 奈良线 京都–稻荷', '07:30–07:35 JR Nara Line to Inari'), N),
  ('inari', '07:40', '10:00', 'train', ('10:05–10:20 京阪本线 伏见稻荷–祇园四条；10:20–10:35 步行', '10:05–10:20 Keihan Line to Gion-Shijo; 10:20–10:35 walk'), ('登到四辻约 1 小时，那里能看京都全城', 'About an hour up to Yotsutsuji, with a view over the city')),
  ('nishiki', '10:35', '12:30', 'subway', ('12:30–12:45 步行到乌丸御池；12:45–12:50 地铁东西线 到二条城前', '12:30–12:45 walk to Karasuma-Oike; 12:45–12:50 Tozai Line to Nijojo-mae'), ('不要边走边吃，在店门口吃完再走', 'Eat at the stall, not while walking')),
  ('nijo', '12:50', '15:00', 'subway', ('15:05–15:20 地铁东西线、乌丸线 二条城前–京都', '15:05–15:20 Tozai and Karasuma lines to Kyoto'), N),
  ('hotel_kyo', '15:25', '', '', N, ('晚上去京都站大楼的空中步道', 'The Kyoto Station skyway in the evening')),
 ]),
 (('岚山和金阁寺', 'Arashiyama and Kinkaku-ji'), ('8 点前到竹林。', 'Reach the bamboo before 8:00.'), [
  ('hotel_kyo', '', '07:00', 'train', ('07:00–07:15 JR 嵯峨野线 京都–嵯峨岚山；07:15–07:30 步行', '07:00–07:15 JR Sagano Line to Saga-Arashiyama; 07:15–07:30 walk'), N),
  ('bamboo', '07:30', '08:15', 'walk', ('08:15–08:25 步行', '08:15–08:25 walk'), N),
  ('tenryuji', '08:30', '09:30', 'walk', ('09:30–09:40 步行', '09:30–09:40 walk'), N),
  ('togetsukyo', '09:40', '11:00', 'car', ('11:00–11:25 打车', '11:00–11:25 taxi'), ('河边吃早午饭', 'Brunch by the river')),
  ('kinkakuji', '11:25', '12:30', 'bus', ('12:40–13:20 205 路巴士 金阁寺道–京都站', '12:40–13:20 bus 205 to Kyoto Station'), N),
  ('hotel_kyo', '13:25', '', '', N, ('下午自由活动', 'A free afternoon')),
 ]),
 (('奈良，然后去大阪', 'Nara, then Osaka'), ('近铁在京都站有站台；鹿会抢食物，鹿饼喂完就把手摊开。', 'Kintetsu trains leave from Kyoto Station; deer grab food, so show empty hands when the crackers are gone.'), [
  ('hotel_kyo', '', '08:30', 'train', ('08:30–08:40 步行；08:45–09:20 近铁特急 京都–近铁奈良；09:20–09:40 步行', '08:30–08:40 walk; 08:45–09:20 Kintetsu Limited Express to Kintetsu-Nara; 09:20–09:40 walk'), ('带上行李，近铁奈良站有寄存柜', 'Take the luggage; Kintetsu-Nara has lockers')),
  ('nara_park', '09:40', '10:20', 'walk', ('10:20–10:30 步行', '10:20–10:30 walk'), N),
  ('todaiji', '10:30', '12:00', 'walk', ('12:00–12:20 步行', '12:00–12:20 walk'), N),
  ('kasuga', '12:20', '13:30', 'train', ('13:30–13:55 步行回近铁奈良；14:05–14:45 近铁奈良线 到大阪难波；14:45–14:55 步行', '13:30–13:55 walk back to Kintetsu-Nara; 14:05–14:45 Kintetsu Nara Line to Osaka-Namba; 14:45–14:55 walk'), N),
  ('hotel_osa', '14:55', '17:00', 'walk', ('17:00–17:10 步行', '17:00–17:10 walk'), N),
  ('dotonbori', '17:10', '20:00', 'walk', ('20:00–20:10 步行', '20:00–20:10 walk'), ('晚饭吃章鱼烧和大阪烧', 'Takoyaki and okonomiyaki for dinner')),
  ('hotel_osa', '20:10', '', '', N, N),
 ]),
 (('大阪', 'Osaka'), ('', ''), [
  ('hotel_osa', '', '09:00', 'subway', ('09:00–09:20 地铁 难波–谷町四丁目；09:20–09:40 步行', '09:00–09:20 subway, Namba to Tanimachi 4-chome; 09:20–09:40 walk'), N),
  ('osaka_castle', '09:40', '11:40', 'car', ('11:40–12:00 打车', '11:40–12:00 taxi'), N),
  ('kuromon', '12:00', '13:30', 'subway', ('13:30–13:45 步行到日本桥；13:45–13:55 地铁堺筋线 到惠美须町', '13:30–13:45 walk to Nippombashi; 13:45–13:55 Sakaisuji Line to Ebisucho'), ('午饭吃海鲜', 'Seafood for lunch')),
  ('shinsekai', '13:55', '16:00', 'subway', ('16:00–16:15 地铁御堂筋线 动物园前–难波', '16:00–16:15 Midosuji Line, Dobutsuen-mae to Namba'), ('通天阁和炸串', 'Tsutenkaku and kushikatsu')),
  ('hotel_osa', '16:20', '', '', N, N),
 ]),
 (('广岛和宫岛', 'Hiroshima and Miyajima'), ('大件行李可以寄存在新大阪站，或用宅急便寄到金泽。', 'Leave big luggage at Shin-Osaka or send it ahead to Kanazawa.'), [
  ('hotel_osa', '', '07:30', 'train', ('07:30–07:45 地铁御堂筋线 难波–新大阪；08:00–09:25 山阳新干线 新大阪–广岛；09:25–09:35 步行', '07:30–07:45 Midosuji Line to Shin-Osaka; 08:00–09:25 Sanyo Shinkansen to Hiroshima; 09:25–09:35 walk'), N),
  ('hotel_hir', '09:35', '09:50', 'tram', ('09:50–10:10 广岛电车 到原爆圆顶前', '09:50–10:10 Hiroshima tram to Genbaku-Dome-mae'), ('寄存行李', 'Leave the luggage')),
  ('peace', '10:10', '13:30', 'boat', ('13:45–14:30 世界遗产航路快船 和平公园–宫岛', '13:45–14:30 World Heritage Sea Route boat, Peace Park to Miyajima'), ('资料馆约 1.5 小时；附近吃广岛烧', 'The museum takes about 1½ hours; okonomiyaki nearby')),
  ('itsukushima', '14:30', '17:30', 'train', ('17:30–17:40 JR 渡轮 到宫岛口；17:50–18:20 JR 山阳本线 到广岛', '17:30–17:40 JR ferry to Miyajimaguchi; 17:50–18:20 JR Sanyo Line to Hiroshima'), ('查一下潮汐表，退潮时能走到鸟居下', 'Check the tides: at low tide you can walk to the torii')),
  ('hotel_hir', '18:30', '', '', N, N),
 ]),
 (('去金泽', 'To Kanazawa'), ('敦贺换乘北陆新干线，换乘时间留足 15 分钟。', 'Change to the Hokuriku Shinkansen at Tsuruga; allow 15 minutes.'), [
  ('hotel_hir', '', '08:30', 'train', ('08:30–08:40 步行；08:50–10:15 山阳新干线 广岛–新大阪；10:30–11:55 雷鸟号 新大阪–敦贺；12:10–13:00 北陆新干线 敦贺–金泽；13:00–13:10 步行', '08:30–08:40 walk; 08:50–10:15 Sanyo Shinkansen to Shin-Osaka; 10:30–11:55 Thunderbird to Tsuruga; 12:10–13:00 Hokuriku Shinkansen to Kanazawa; 13:00–13:10 walk'), N),
  ('hotel_kaz', '13:10', '14:00', 'bus', ('14:00–14:15 城下町金泽周游巴士', '14:00–14:15 Kanazawa loop bus'), ('车站的鼓门值得一看', "Look at the station's Tsuzumi Gate")),
  ('higashi', '14:15', '17:00', 'bus', ('17:00–17:15 巴士回金泽站', '17:00–17:15 bus back to Kanazawa Station'), N),
  ('hotel_kaz', '17:15', '', '', N, N),
 ]),
 (('金泽', 'Kanazawa'), ('21 世纪美术馆周一闭馆。', 'The 21st Century Museum closes on Mondays.'), [
  ('hotel_kaz', '', '08:00', 'bus', ('08:00–08:15 巴士 到兼六园下', '08:00–08:15 bus to Kenrokuen-shita'), N),
  ('kenrokuen', '08:15', '10:00', 'walk', ('10:00–10:10 步行过石川门', '10:00–10:10 walk through the Ishikawa Gate'), N),
  ('kz_castle', '10:10', '11:00', 'walk', ('11:00–11:15 步行', '11:00–11:15 walk'), N),
  ('museum21', '11:15', '12:45', 'walk', ('12:45–13:05 步行', '12:45–13:05 walk'), N),
  ('omicho', '13:05', '14:30', 'walk', ('14:30–14:45 步行', '14:30–14:45 walk'), ('午饭吃海鲜丼', 'A seafood bowl for lunch')),
  ('hotel_kaz', '14:45', '', '', N, N),
 ]),
 (('回东京', 'Back to Tokyo'), ('', ''), [
  ('hotel_kaz', '', '09:00', 'train', ('09:00–09:10 步行；09:20–11:50 北陆新干线 金泽–东京；11:50–12:00 步行', '09:00–09:10 walk; 09:20–11:50 Hokuriku Shinkansen to Tokyo; 11:50–12:00 walk'), N),
  ('hotel_tst', '12:00', '12:30', 'walk', ('12:30–12:40 步行', '12:30–12:40 walk'), ('寄存行李', 'Leave the luggage')),
  ('tokyo_st', '12:40', '13:30', 'walk', ('13:30–13:45 步行', '13:30–13:45 walk'), ('KITTE 楼顶花园看站舍', 'View the station from the KITTE rooftop garden')),
  ('ginza', '13:45', '18:30', 'walk', ('18:30–18:45 步行', '18:30–18:45 walk'), ('最后买买伴手礼', 'Last chance for souvenirs')),
  ('hotel_tst', '18:45', '', '', N, N),
 ]),
 (('返程', 'Home'), ('皇居东御苑周一、周五闭园。', 'The East Gardens close on Mondays and Fridays.'), [
  ('hotel_tst', '', '09:00', 'walk', ('09:00–09:15 步行', '09:00–09:15 walk'), N),
  ('garden', '09:15', '10:45', 'walk', ('10:45–11:00 步行', '10:45–11:00 walk'), N),
  ('hotel_tst', '11:00', '11:20', 'train', ('11:20–11:35 JR 山手线 东京–品川；11:45–12:05 京急 品川–羽田机场第 3 航站楼', '11:20–11:35 JR Yamanote Line to Shinagawa; 11:45–12:05 Keikyu to Haneda Terminal 3'), ('取行李', 'Collect the luggage')),
  ('hnd', '12:05', '', '', N, ('国际航班至少提前 2 小时到', 'Arrive at least 2 hours before an international flight')),
 ]),
], backups=['himeji', 'shirakawago', 'teamlab']))


# ======================= Tokyo, 5 days, in and out through Haneda (shares places with the Japan guide) =======================
_J = next(g for g in G if g['id'] == 'japan')['places']
_t = lambda k, **o: (_J[k][:6] + (o['desc'],) + _J[k][7:]) if 'desc' in o else _J[k]
G.append(dict(id='tokyo', area=('日本', 'Japan'), title=('东京 5 日', 'Tokyo in 5 days'), checked='2026-12',
places={
 **{k: _t(k) for k in ('hnd', 'tocho', 'omoide', 'meiji', 'takeshita', 'omotesando', 'shibuya', 'sky', 'tsukiji', 'hamarikyu', 'sensoji', 'skytree', 'garden', 'tokyo_st', 'ginza', 'teamlab')},
 'hotel_tyo': _t('hotel_tyo', desc=('住 4 晚', '4 nights')),
 'kamakura_st': ('镰仓站', 'Kamakura Station', '鎌倉駅', 35.3190, 139.5503, 'transport', ('JR 和江之电的换乘站', 'Where the JR and Enoden lines meet'), [], ''),
 'hachimangu': ('鹤冈八幡宫', 'Tsurugaoka Hachimangu', '鶴岡八幡宮', 35.3260, 139.5563, 'sight', ('镰仓幕府的守护神社', 'The guardian shrine of the Kamakura shogunate'), [('门票', '免费', 'Entry', 'Free')], 'https://www.hachimangu.or.jp'),
 'komachi': ('小町通', 'Komachi-dori', '小町通り', 35.3207, 139.5523, 'food', ('车站到八幡宫之间的小吃街', 'The snack street between the station and the shrine'), [], ''),
 'daibutsu': ('镰仓大佛', 'Great Buddha of Kamakura', '高徳院', 35.3167, 139.5358, 'sight', ('高德院露天的青铜大佛', 'The open-air bronze Buddha at Kotoku-in'), [], 'https://www.kotoku-in.jp'),
 'hasedera': ('长谷寺', 'Hase-dera', '長谷寺', 35.3124, 139.5332, 'sight', ('半山上能看到由比滨的海', 'A hillside temple looking over Yuigahama'), [], 'https://www.hasedera.jp'),
},
days=[
 (('抵达东京', 'Arrive in Tokyo'), ('第一天轻松一点，晚上在新宿逛逛。', 'An easy first day; an evening around Shinjuku.'), [
  ('hnd', '12:00', '12:45', 'train', ('12:45–13:05 京急 羽田机场第 3 航站楼–品川；13:15–13:35 JR 山手线 品川–新宿；13:35–13:45 步行', '12:45–13:05 Keikyu, Haneda T3 to Shinagawa; 13:15–13:35 JR Yamanote Line to Shinjuku; 13:35–13:45 walk'), N),
  ('hotel_tyo', '13:45', '15:30', 'walk', ('15:30–15:45 步行', '15:30–15:45 walk'), ('办好入住休息一下', 'Check in and rest')),
  ('tocho', '15:45', '17:00', 'walk', ('17:00–17:15 步行', '17:00–17:15 walk'), N),
  ('omoide', '17:15', '19:30', 'walk', ('19:30–19:40 步行', '19:30–19:40 walk'), ('晚饭吃烤串', 'Yakitori for dinner')),
  ('hotel_tyo', '19:40', '', '', N, N),
 ]),
 (('原宿和涩谷', 'Harajuku and Shibuya'), ('涩谷 SKY 提前订日落时段。', 'Book a sunset slot for Shibuya Sky.'), [
  ('hotel_tyo', '', '09:00', 'train', ('09:00–09:05 JR 山手线 新宿–原宿；09:05–09:15 步行', '09:00–09:05 JR Yamanote Line to Harajuku; 09:05–09:15 walk'), N),
  ('meiji', '09:15', '10:30', 'walk', ('10:30–10:40 步行', '10:30–10:40 walk'), N),
  ('takeshita', '10:40', '11:40', 'walk', ('11:40–11:50 步行', '11:40–11:50 walk'), N),
  ('omotesando', '11:50', '14:00', 'walk', ('14:00–14:25 步行经 Cat Street', '14:00–14:25 walk down Cat Street'), ('午饭在表参道', 'Lunch on Omotesando')),
  ('shibuya', '14:25', '16:20', 'walk', ('16:20–16:30 步行', '16:20–16:30 walk'), N),
  ('sky', '16:30', '18:30', 'train', ('18:40–18:50 JR 山手线 涩谷–新宿', '18:40–18:50 JR Yamanote Line to Shinjuku'), N),
  ('hotel_tyo', '18:55', '', '', N, N),
 ]),
 (('筑地、浅草和晴空塔', 'Tsukiji, Asakusa and Skytree'), ('滨离宫到浅草的水上巴士班次少，提前查好时刻表。', 'Water buses from Hama-rikyu to Asakusa are few; check the timetable first.'), [
  ('hotel_tyo', '', '07:30', 'subway', ('07:30–07:50 都营大江户线 新宿西口–筑地市场', '07:30–07:50 Toei Oedo Line to Tsukijishijo'), N),
  ('tsukiji', '07:55', '09:30', 'walk', ('09:30–09:45 步行', '09:30–09:45 walk'), ('早饭在这里吃', 'Breakfast here')),
  ('hamarikyu', '09:45', '11:00', 'boat', ('11:00–11:35 东京水上巴士 滨离宫–浅草', '11:00–11:35 Tokyo water bus to Asakusa'), N),
  ('sensoji', '11:40', '13:30', 'walk', ('13:30–13:50 步行过隅田川', '13:30–13:50 walk across the Sumida River'), ('午饭在浅草', 'Lunch in Asakusa')),
  ('skytree', '13:50', '16:00', 'train', ('16:10–16:15 半藏门线 押上–锦糸町；16:20–16:50 JR 总武线 锦糸町–新宿', '16:10–16:15 Hanzomon Line to Kinshicho; 16:20–16:50 JR Sobu Line to Shinjuku'), N),
  ('hotel_tyo', '17:00', '', '', N, N),
 ]),
 (('镰仓一日', 'A day in Kamakura'), ('镰仓和长谷之间坐江之电，人多时排队进站。', 'The Enoden links Kamakura and Hase; expect queues on busy days.'), [
  ('hotel_tyo', '', '08:00', 'train', ('08:10–09:10 JR 湘南新宿线 新宿–镰仓', '08:10–09:10 JR Shonan-Shinjuku Line, Shinjuku to Kamakura'), N),
  ('kamakura_st', '09:10', '09:15', 'walk', ('09:15–09:30 步行经若宫大路', '09:15–09:30 walk up Wakamiya-oji'), N),
  ('hachimangu', '09:30', '10:45', 'walk', ('10:45–10:55 步行', '10:45–10:55 walk'), N),
  ('komachi', '10:55', '12:30', 'walk', ('12:30–12:35 步行', '12:30–12:35 walk'), ('午饭边逛边吃', 'Lunch along the street')),
  ('kamakura_st', '12:35', '12:45', 'train', ('12:45–12:50 江之电 镰仓–长谷；12:50–13:00 步行', '12:45–12:50 Enoden, Kamakura to Hase; 12:50–13:00 walk'), N),
  ('daibutsu', '13:00', '13:50', 'walk', ('13:50–14:00 步行', '13:50–14:00 walk'), N),
  ('hasedera', '14:00', '15:30', 'train', ('15:30–15:40 步行到长谷站；15:40–15:45 江之电 长谷–镰仓；15:55–16:55 JR 湘南新宿线 镰仓–新宿', '15:30–15:40 walk to Hase; 15:40–15:45 Enoden to Kamakura; 15:55–16:55 JR Shonan-Shinjuku Line to Shinjuku'), N),
  ('hotel_tyo', '17:05', '', '', N, ('晚饭在新宿', 'Dinner in Shinjuku')),
 ]),
 (('东京站、银座和返程', 'Tokyo Station, Ginza and home'), ('皇居东御苑周一、周五闭园。行李存在东京站的投币寄存柜。', 'The East Gardens close on Mondays and Fridays. Leave the luggage in a Tokyo Station locker.'), [
  ('hotel_tyo', '', '08:30', 'train', ('08:30–08:45 JR 中央线快速 新宿–东京', '08:30–08:45 JR Chuo Line Rapid, Shinjuku to Tokyo'), ('退房', 'Check out')),
  ('tokyo_st', '08:45', '09:20', 'walk', ('09:20–09:35 步行', '09:20–09:35 walk'), ('存好行李，看看红砖站舍', 'Leave the luggage and see the red-brick station')),
  ('garden', '09:35', '11:00', 'walk', ('11:00–11:25 步行', '11:00–11:25 walk'), N),
  ('ginza', '11:25', '14:30', 'walk', ('14:30–14:45 步行', '14:30–14:45 walk'), ('午饭，最后买买伴手礼', 'Lunch and last-minute souvenirs')),
  ('tokyo_st', '14:45', '15:00', 'train', ('15:00–15:15 JR 山手线 东京–品川；15:25–15:45 京急 品川–羽田机场第 3 航站楼', '15:00–15:15 JR Yamanote Line to Shinagawa; 15:25–15:45 Keikyu to Haneda Terminal 3'), ('取行李', 'Collect the luggage')),
  ('hnd', '15:45', '', '', N, ('国际航班至少提前 2 小时到', 'Arrive at least 2 hours before an international flight')),
 ]),
], backups=['teamlab']))

# ======================= Kyoto and Osaka, 5 days, in and out through Kansai airport (shares places with the Japan guide) =======================
_K = lambda k, desc=None, kind=None: _J[k][:5] + ((kind or _J[k][5]),) + ((desc,) if desc else (_J[k][6],)) + _J[k][7:]
G.append(dict(id='kansai', area=('日本', 'Japan'), title=('京都·大阪 5 日', 'Kyoto and Osaka in 5 days'), checked='2026-12',
places={
 **{k: _K(k) for k in ('hotel_kyo', 'kiyomizu', 'sannenzaka', 'yasaka', 'gion', 'inari', 'nishiki', 'nijo', 'bamboo', 'tenryuji', 'togetsukyo', 'kinkakuji', 'nara_park', 'todaiji', 'kasuga', 'osaka_castle', 'kuromon', 'dotonbori', 'himeji')},
 'kix': ('关西国际机场', 'Kansai International Airport', '関西国際空港', 34.4347, 135.2440, 'transport', ('JR 特急 Haruka 直达京都，南海 rapi:t 直达难波', 'The JR Haruka runs straight to Kyoto, the Nankai rapi:t to Namba'), [], ''),
 'hotel_osa': _K('hotel_osa', desc=('住 1 晚', '1 night')),
 'shinsekai': _K('shinsekai', kind='backup', desc=('昭和风的老街，炸串；地铁御堂筋线到动物园前', 'An old-style quarter famous for kushikatsu; Midosuji Line to Dobutsuen-mae')),
},
days=[
 (('抵达京都，东山', 'Arrive in Kyoto: Higashiyama'), ('Haruka 的票可以在机场站买，也可以提前在网上订。', 'Buy Haruka tickets at the airport station or book them online.'), [
  ('kix', '12:00', '12:30', 'train', ('12:30–13:50 JR 特急 Haruka 关西机场–京都；13:50–14:00 步行', '12:30–13:50 JR Haruka, Kansai Airport to Kyoto; 13:50–14:00 walk'), N),
  ('hotel_kyo', '14:00', '14:30', 'bus', ('14:30–14:50 打车或巴士', '14:30–14:50 taxi or bus'), ('寄存行李', 'Leave the luggage')),
  ('kiyomizu', '14:50', '16:00', 'walk', ('16:00–16:10 步行下坡', '16:00–16:10 walk downhill'), N),
  ('sannenzaka', '16:10', '17:00', 'walk', ('17:00–17:15 步行', '17:00–17:15 walk'), N),
  ('yasaka', '17:15', '17:45', 'walk', ('17:45–17:55 步行', '17:45–17:55 walk'), N),
  ('gion', '17:55', '19:30', 'car', ('19:30–19:45 打车回京都站', '19:30–19:45 taxi to Kyoto Station'), ('花见小路旁的私家小巷禁止游客进入；在附近吃晚饭', 'The private side alleys are closed to visitors; dinner nearby')),
  ('hotel_kyo', '19:45', '', '', N, N),
 ]),
 (('伏见稻荷、锦市场和二条城', 'Fushimi Inari, Nishiki and Nijo Castle'), ('伏见稻荷要早去。', 'Go to Fushimi Inari early.'), [
  ('hotel_kyo', '', '07:30', 'train', ('07:30–07:35 JR 奈良线 京都–稻荷', '07:30–07:35 JR Nara Line to Inari'), N),
  ('inari', '07:40', '10:00', 'train', ('10:05–10:20 京阪本线 伏见稻荷–祇园四条；10:20–10:35 步行', '10:05–10:20 Keihan Line to Gion-Shijo; 10:20–10:35 walk'), ('登到四辻约 1 小时，那里能看京都全城', 'About an hour up to Yotsutsuji, with a view over the city')),
  ('nishiki', '10:35', '12:30', 'subway', ('12:30–12:45 步行到乌丸御池；12:45–12:50 地铁东西线 到二条城前', '12:30–12:45 walk to Karasuma-Oike; 12:45–12:50 Tozai Line to Nijojo-mae'), ('不要边走边吃，在店门口吃完再走', 'Eat at the stall, not while walking')),
  ('nijo', '12:50', '15:00', 'subway', ('15:05–15:20 地铁东西线、乌丸线 二条城前–京都', '15:05–15:20 Tozai and Karasuma lines to Kyoto'), N),
  ('hotel_kyo', '15:25', '', '', N, ('晚上去京都站大楼的空中步道', 'The Kyoto Station skyway in the evening')),
 ]),
 (('岚山和金阁寺', 'Arashiyama and Kinkaku-ji'), ('8 点前到竹林。', 'Reach the bamboo before 8:00.'), [
  ('hotel_kyo', '', '07:00', 'train', ('07:00–07:15 JR 嵯峨野线 京都–嵯峨岚山；07:15–07:30 步行', '07:00–07:15 JR Sagano Line to Saga-Arashiyama; 07:15–07:30 walk'), N),
  ('bamboo', '07:30', '08:15', 'walk', ('08:15–08:25 步行', '08:15–08:25 walk'), N),
  ('tenryuji', '08:30', '09:30', 'walk', ('09:30–09:40 步行', '09:30–09:40 walk'), N),
  ('togetsukyo', '09:40', '11:00', 'car', ('11:00–11:25 打车', '11:00–11:25 taxi'), ('河边吃早午饭', 'Brunch by the river')),
  ('kinkakuji', '11:25', '12:30', 'bus', ('12:40–13:20 205 路巴士 金阁寺道–京都站', '12:40–13:20 bus 205 to Kyoto Station'), N),
  ('hotel_kyo', '13:25', '', '', N, ('下午自由活动', 'A free afternoon')),
 ]),
 (('奈良，然后去大阪', 'Nara, then Osaka'), ('近铁在京都站有站台；鹿会抢食物，鹿饼喂完就把手摊开。', 'Kintetsu trains leave from Kyoto Station; deer grab food, so show empty hands when the crackers are gone.'), [
  ('hotel_kyo', '', '08:30', 'train', ('08:30–08:40 步行；08:45–09:20 近铁特急 京都–近铁奈良；09:20–09:40 步行', '08:30–08:40 walk; 08:45–09:20 Kintetsu Limited Express to Kintetsu-Nara; 09:20–09:40 walk'), ('带上行李，近铁奈良站有寄存柜', 'Take the luggage; Kintetsu-Nara has lockers')),
  ('nara_park', '09:40', '10:20', 'walk', ('10:20–10:30 步行', '10:20–10:30 walk'), N),
  ('todaiji', '10:30', '12:00', 'walk', ('12:00–12:20 步行', '12:00–12:20 walk'), N),
  ('kasuga', '12:20', '13:30', 'train', ('13:30–13:55 步行回近铁奈良；14:05–14:45 近铁奈良线 到大阪难波；14:45–14:55 步行', '13:30–13:55 walk back to Kintetsu-Nara; 14:05–14:45 Kintetsu Nara Line to Osaka-Namba; 14:45–14:55 walk'), N),
  ('hotel_osa', '14:55', '17:00', 'walk', ('17:00–17:10 步行', '17:00–17:10 walk'), N),
  ('dotonbori', '17:10', '20:00', 'walk', ('20:00–20:10 步行', '20:00–20:10 walk'), ('晚饭吃章鱼烧和大阪烧', 'Takoyaki and okonomiyaki for dinner')),
  ('hotel_osa', '20:10', '', '', N, N),
 ]),
 (('大阪城和返程', 'Osaka Castle and home'), ('退房后把行李寄存在酒店，坐傍晚的航班。', 'Leave the luggage at the hotel after checking out; take an evening flight.'), [
  ('hotel_osa', '', '09:00', 'subway', ('09:00–09:20 地铁 难波–谷町四丁目；09:20–09:40 步行', '09:00–09:20 subway, Namba to Tanimachi 4-chome; 09:20–09:40 walk'), N),
  ('osaka_castle', '09:40', '11:40', 'car', ('11:40–12:00 打车', '11:40–12:00 taxi'), N),
  ('kuromon', '12:00', '13:30', 'walk', ('13:30–13:45 步行', '13:30–13:45 walk'), ('午饭吃海鲜', 'Seafood for lunch')),
  ('hotel_osa', '13:45', '14:15', 'train', ('14:30–15:10 南海 rapi:t 难波–关西机场', '14:30–15:10 Nankai rapi:t, Namba to Kansai Airport'), ('取行李', 'Collect the luggage')),
  ('kix', '15:10', '', '', N, ('国际航班至少提前 2 小时到', 'Arrive at least 2 hours before an international flight')),
 ]),
], backups=['shinsekai', 'himeji']))

# ======================= London, 5 days, in and out through Heathrow =======================
G.append(dict(id='london', area=('英国', 'United Kingdom'), title=('伦敦 5 日', 'London in 5 days'), checked='2026-12',
places={
 'lhr': ('希思罗机场', 'Heathrow Airport', 'London Heathrow Airport', 51.4700, -0.4543, 'transport', ('伊丽莎白线直达市中心，约 35 分钟', 'The Elizabeth line runs straight to the centre in about 35 min'), [], ''),
 'hotel': ('托特纳姆宫路附近的酒店', 'Hotel near Tottenham Court Road', '', 51.5165, -0.1310, 'hotel', ('住 4 晚', '4 nights'), [], ''),
 'bm': ('大英博物馆', 'The British Museum', 'The British Museum', 51.5194, -0.1270, 'sight', ('罗塞塔石碑、帕特农神庙雕塑和埃及木乃伊', 'The Rosetta Stone, the Parthenon sculptures and the Egyptian mummies'), [('开放', '10:00–17:00，周五到 20:30', 'Hours', '10:00–17:00, Fridays until 20:30'), ('门票', '免费', 'Entry', 'Free')], 'https://www.britishmuseum.org'),
 'covent': ('科文特花园', 'Covent Garden', 'Covent Garden Market', 51.5117, -0.1229, 'food', ('老市场大厅和街头表演', 'The old market hall and street performers'), [], ''),
 'ng': ('英国国家美术馆', 'The National Gallery', 'The National Gallery', 51.5089, -0.1283, 'sight', ('正对特拉法加广场', 'Right on Trafalgar Square'), [('开放', '10:00–18:00，周五到 21:00', 'Hours', '10:00–18:00, Fridays until 21:00'), ('门票', '免费', 'Entry', 'Free')], 'https://www.nationalgallery.org.uk'),
 'chinatown': ('唐人街', 'Chinatown', 'Chinatown, London', 51.5112, -0.1313, 'food', ('莱斯特广场旁的中餐馆', 'Chinese restaurants by Leicester Square'), [], ''),
 'buckingham': ('白金汉宫', 'Buckingham Palace', 'Buckingham Palace', 51.5014, -0.1419, 'sight', ('卫兵交接不是每天都有，出发前查官网日程', 'The Changing the Guard is not daily; check the schedule before you go'), [], 'https://www.rct.uk'),
 'stjames': ('圣詹姆斯公园', "St James's Park", "St James's Park", 51.5025, -0.1348, 'sight', ('湖上有鹈鹕', 'Pelicans on the lake'), [], ''),
 'abbey': ('威斯敏斯特教堂', 'Westminster Abbey', 'Westminster Abbey', 51.4993, -0.1273, 'sight', ('历代国王加冕的地方，牛顿和达尔文葬在这里', 'Where monarchs are crowned; Newton and Darwin are buried here'), [('闭馆', '周日（只做礼拜）', 'Closed', 'Sundays (worship only)'), ('门票', '官网订票', 'Tickets', 'book online')], 'https://www.westminster-abbey.org'),
 'bigben': ('大本钟', 'Big Ben', 'Elizabeth Tower', 51.5007, -0.1246, 'sight', ('议会大厦北端的钟楼', 'The clock tower at the north end of the Houses of Parliament'), [], ''),
 'eye': ('伦敦眼', 'London Eye', 'London Eye', 51.5033, -0.1196, 'sight', ('转一圈约 30 分钟', 'One turn takes about 30 min'), [('门票', '官网订时段票', 'Tickets', 'timed tickets online')], 'https://www.londoneye.com'),
 'tate': ('泰特现代美术馆', 'Tate Modern', 'Tate Modern', 51.5076, -0.0994, 'sight', ('电厂改建的现代艺术馆，十楼观景层免费', 'Modern art in a former power station; a free viewing level on the 10th floor'), [('开放', '10:00–18:00', 'Hours', '10:00–18:00'), ('门票', '免费', 'Entry', 'Free')], 'https://www.tate.org.uk'),
 'tower': ('伦敦塔', 'Tower of London', 'Tower of London', 51.5081, -0.0759, 'sight', ('王冠珠宝和千年城堡', 'The Crown Jewels in a thousand-year-old fortress'), [('门票', '官网订票', 'Tickets', 'book online')], 'https://www.hrp.org.uk/tower-of-london'),
 'towerbridge': ('伦敦塔桥', 'Tower Bridge', 'Tower Bridge', 51.5055, -0.0754, 'sight', ('桥顶的玻璃步道', 'The glass walkway at the top'), [], 'https://www.towerbridge.org.uk'),
 'borough': ('博罗市场', 'Borough Market', 'Borough Market', 51.5055, -0.0910, 'food', ('伦敦最老的食品市场', "London's oldest food market"), [('关闭', '周一', 'Closed', 'Mondays')], 'https://boroughmarket.org.uk'),
 'stpauls': ('圣保罗大教堂', "St Paul's Cathedral", "St Paul's Cathedral", 51.5138, -0.0984, 'sight', ('爬上穹顶的回音廊和金廊', 'Climb to the Whispering Gallery and the Golden Gallery'), [('闭馆', '周日（只做礼拜）', 'Closed', 'Sundays (worship only)'), ('最后入场', '约 16:00', 'Last entry', 'about 16:00')], 'https://www.stpauls.co.uk'),
 'epier': ('堤岸码头', 'Embankment Pier', 'Embankment Pier', 51.5074, -0.1219, 'transport', ('Uber Boat 河船可以直接刷银行卡', 'Uber Boat takes contactless cards'), [], ''),
 'cutty': ('卡蒂萨克号', 'Cutty Sark', 'Cutty Sark', 51.4828, -0.0096, 'sight', ('格林尼治码头旁的运茶快船', 'The tea clipper by Greenwich Pier'), [], ''),
 'observatory': ('格林尼治天文台', 'Royal Observatory Greenwich', 'Royal Observatory', 51.4769, -0.0005, 'sight', ('站在本初子午线上', 'Stand on the Prime Meridian'), [('开放', '10:00–17:00', 'Hours', '10:00–17:00'), ('门票', '官网订票', 'Tickets', 'book online')], 'https://www.rmg.co.uk'),
 'gmarket': ('格林尼治市场', 'Greenwich Market', 'Greenwich Market', 51.4816, -0.0090, 'food', ('有顶棚的小吃和手作市场', 'A covered market of street food and crafts'), [], ''),
 'nhm': ('自然史博物馆', 'Natural History Museum', 'Natural History Museum', 51.4967, -0.1764, 'sight', ('大厅的蓝鲸骨架和恐龙馆', 'The blue whale in the hall and the dinosaur gallery'), [('开放', '10:00–17:50', 'Hours', '10:00–17:50'), ('门票', '免费', 'Entry', 'Free')], 'https://www.nhm.ac.uk'),
 'harrods': ('哈罗德百货', 'Harrods', 'Harrods', 51.4994, -0.1632, 'food', ('一楼的食品大厅', 'The Food Halls on the ground floor'), [], ''),
 'portobello': ('波多贝罗路市集', 'Portobello Road Market', 'Portobello Road', 51.5161, -0.2051, 'sight', ('诺丁山的彩色房子和古董摊，周六最热闹', "Notting Hill's coloured houses and antique stalls; busiest on Saturdays"), [], ''),
 'kgardens': ('肯辛顿花园', 'Kensington Gardens', 'The Italian Gardens', 51.5103, -0.1757, 'sight', ('长湖北端的意大利花园', 'The Italian Gardens at the head of the Long Water'), [], ''),
 'windsor': ('温莎城堡', 'Windsor Castle', 'Windsor Castle', 51.4839, -0.6044, 'backup', ('周二、周三闭馆；从帕丁顿坐火车在斯劳换车，约 40 分钟', 'Closed Tuesdays and Wednesdays; train from Paddington, changing at Slough, about 40 min'), [], 'https://www.rct.uk'),
 'kew': ('邱园', 'Kew Gardens', 'Royal Botanic Gardens, Kew', 51.4787, -0.2956, 'backup', ('世界遗产植物园；地铁 District 线到 Kew Gardens 站', 'A World Heritage botanic garden; District line to Kew Gardens'), [], 'https://www.kew.org'),
},
days=[
 (('抵达，大英博物馆和西区', 'Arrival, the British Museum and the West End'), ('大英博物馆和国家美术馆都免费。', 'The British Museum and the National Gallery are free.'), [
  ('lhr', '08:30', '09:00', 'train', ('09:00–09:35 伊丽莎白线 希思罗–托特纳姆宫路；09:35–09:45 步行', '09:00–09:35 Elizabeth line, Heathrow to Tottenham Court Road; 09:35–09:45 walk'), N),
  ('hotel', '09:45', '10:15', 'walk', ('10:15–10:25 步行', '10:15–10:25 walk'), ('先寄存行李', 'Leave the luggage first')),
  ('bm', '10:25', '13:30', 'walk', ('13:30–13:50 步行', '13:30–13:50 walk'), N),
  ('covent', '13:50', '15:30', 'walk', ('15:30–15:40 步行', '15:30–15:40 walk'), ('在市场里吃午饭，看街头表演', 'Lunch in the market and a street show')),
  ('ng', '15:40', '17:40', 'walk', ('17:40–17:50 步行', '17:40–17:50 walk'), ('梵高的《向日葵》', "Van Gogh's Sunflowers")),
  ('chinatown', '17:50', '19:30', 'walk', ('19:30–19:45 步行', '19:30–19:45 walk'), ('晚饭', 'Dinner')),
  ('hotel', '19:45', '', '', N, N),
 ]),
 (('白金汉宫、威斯敏斯特和南岸', 'Buckingham Palace, Westminster and the South Bank'), ('威斯敏斯特教堂周日只做礼拜，不开放参观；伦敦眼提前订票。', 'Westminster Abbey is open only for worship on Sundays; book the London Eye ahead.'), [
  ('hotel', '', '09:30', 'subway', ('09:30–09:45 步行到牛津广场；09:45–09:50 地铁维多利亚线 牛津广场–格林公园；09:50–10:05 步行穿过格林公园', '09:30–09:45 walk to Oxford Circus; 09:45–09:50 Victoria line to Green Park; 09:50–10:05 walk through Green Park'), N),
  ('buckingham', '10:05', '11:15', 'walk', ('11:15–11:20 步行', '11:15–11:20 walk'), ('有卫兵交接的日子 11:00 开始，提前占位', 'On guard-change days it starts at 11:00; arrive early for a spot')),
  ('stjames', '11:20', '12:15', 'walk', ('12:15–12:30 步行', '12:15–12:30 walk'), ('公园的咖啡馆吃简单的午饭', 'A light lunch at the park café')),
  ('abbey', '12:30', '14:10', 'walk', ('14:10–14:15 步行', '14:10–14:15 walk'), N),
  ('bigben', '14:15', '14:35', 'walk', ('14:35–14:50 步行过威斯敏斯特桥', '14:35–14:50 walk over Westminster Bridge'), N),
  ('eye', '14:50', '15:50', 'walk', ('15:50–16:30 沿南岸步行', '15:50–16:30 walk along the South Bank'), N),
  ('tate', '16:30', '17:45', 'subway', ('17:45–18:00 步行过千禧桥到圣保罗站；18:00–18:10 地铁中央线 圣保罗–托特纳姆宫路；18:10–18:20 步行', "17:45–18:00 walk over the Millennium Bridge to St Paul's; 18:00–18:10 Central line to Tottenham Court Road; 18:10–18:20 walk"), N),
  ('hotel', '18:20', '', '', N, ('晚上可以在西区看音乐剧', 'A West End musical in the evening')),
 ]),
 (('伦敦塔、博罗市场和圣保罗', "The Tower, Borough Market and St Paul's"), ('伦敦塔周日、周一 10:00 开门；博罗市场周一不开；圣保罗大教堂周日不开放参观。', "The Tower opens at 10:00 on Sundays and Mondays; Borough Market is closed on Mondays; St Paul's is closed to visitors on Sundays."), [
  ('hotel', '', '08:40', 'subway', ('08:40–08:55 地铁中央线 托特纳姆宫路–银行；08:55–09:15 步行', '08:40–08:55 Central line, Tottenham Court Road to Bank; 08:55–09:15 walk'), N),
  ('tower', '09:15', '12:15', 'walk', ('12:15–12:25 步行', '12:15–12:25 walk'), ('先看王冠珠宝，再跟伦敦塔卫士的导览走一圈', 'See the Crown Jewels first, then join a Yeoman Warder tour')),
  ('towerbridge', '12:25', '13:15', 'walk', ('13:15–13:35 沿河南岸步行', '13:15–13:35 walk along the south bank'), N),
  ('borough', '13:35', '14:50', 'walk', ('14:50–15:15 步行过萨瑟克桥', '14:50–15:15 walk over Southwark Bridge'), ('午饭在市场里吃', 'Lunch in the market')),
  ('stpauls', '15:15', '16:30', 'subway', ('16:30–16:40 地铁中央线 圣保罗–托特纳姆宫路；16:40–16:50 步行', "16:30–16:40 Central line, St Paul's to Tottenham Court Road; 16:40–16:50 walk"), N),
  ('hotel', '16:50', '', '', N, N),
 ]),
 (('格林尼治和南肯辛顿', 'Greenwich and South Kensington'), ('去程坐河船，回程坐 DLR 轻轨和地铁。', 'Out by river boat, back by DLR and Tube.'), [
  ('hotel', '', '08:50', 'subway', ('08:50–09:05 地铁北线 托特纳姆宫路–堤岸；09:05–09:15 步行', '08:50–09:05 Northern line, Tottenham Court Road to Embankment; 09:05–09:15 walk'), N),
  ('epier', '09:15', '09:30', 'boat', ('09:30–10:15 Uber Boat 河船 堤岸码头–格林尼治码头', '09:30–10:15 Uber Boat, Embankment Pier to Greenwich Pier'), ('坐船头一侧看沿岸', 'Sit near the front for the riverside')),
  ('cutty', '10:15', '11:00', 'walk', ('11:00–11:20 步行上山穿过格林尼治公园', '11:00–11:20 walk up through Greenwich Park'), N),
  ('observatory', '11:20', '12:40', 'walk', ('12:40–13:00 步行', '12:40–13:00 walk'), ('山顶能看到金丝雀码头', 'The hilltop looks over Canary Wharf')),
  ('gmarket', '13:00', '14:00', 'train', ('14:05–14:25 DLR 卡蒂萨克–银行；14:30–14:55 地铁区域线 纪念碑–南肯辛顿；14:55–15:05 步行', '14:05–14:25 DLR, Cutty Sark to Bank; 14:30–14:55 District line, Monument to South Kensington; 14:55–15:05 walk'), ('午饭', 'Lunch')),
  ('nhm', '15:05', '17:30', 'walk', ('17:30–17:45 步行', '17:30–17:45 walk'), N),
  ('harrods', '17:45', '19:00', 'subway', ('19:00–19:15 地铁皮卡迪利线 骑士桥–莱斯特广场；19:15–19:25 步行', '19:00–19:15 Piccadilly line, Knightsbridge to Leicester Square; 19:15–19:25 walk'), ('晚饭在食品大厅', 'Dinner in the Food Halls')),
  ('hotel', '19:25', '', '', N, N),
 ]),
 (('诺丁山和返程', 'Notting Hill and home'), ('退房后把行李寄存在酒店，坐傍晚的航班。', 'Leave the luggage at the hotel after checking out; take an evening flight.'), [
  ('hotel', '', '09:00', 'subway', ('09:00–09:15 地铁中央线 托特纳姆宫路–诺丁山门；09:15–09:25 步行', '09:00–09:15 Central line, Tottenham Court Road to Notting Hill Gate; 09:15–09:25 walk'), N),
  ('portobello', '09:25', '11:00', 'walk', ('11:00–11:30 步行', '11:00–11:30 walk'), N),
  ('kgardens', '11:30', '12:30', 'subway', ('12:30–12:40 步行到兰开斯特门；12:40–12:55 地铁中央线 兰开斯特门–托特纳姆宫路；12:55–13:00 步行', '12:30–12:40 walk to Lancaster Gate; 12:40–12:55 Central line to Tottenham Court Road; 12:55–13:00 walk'), N),
  ('hotel', '13:00', '13:30', 'train', ('13:30–14:05 伊丽莎白线 托特纳姆宫路–希思罗', '13:30–14:05 Elizabeth line, Tottenham Court Road to Heathrow'), ('取行李，顺便吃午饭', 'Collect the luggage and have lunch')),
  ('lhr', '14:05', '', '', N, ('国际航班至少提前 2 小时到', 'Arrive at least 2 hours before an international flight')),
 ]),
], backups=['windsor', 'kew']))

# ======================= USA, 14 days, in and out through JFK (New York, Washington, California, Las Vegas, Grand Canyon) =======================
G.append(dict(id='usa', area=('美国', 'United States'), title=('美国 14 日', 'The USA in 14 days'), checked='2026-12',
places={
 'jfk': ('肯尼迪国际机场', 'John F. Kennedy International Airport', '', 40.6413, -73.7781, 'transport', ('AirTrain 到 Jamaica 换长岛铁路，约 50 分钟到宾州车站', 'AirTrain to Jamaica, then the LIRR to Penn Station, about 50 min'), [], ''),
 'hotel_nyc': ('时代广场附近的酒店', 'Hotel near Times Square', '', 40.7570, -73.9870, 'hotel', ('住 3 晚', '3 nights'), [], ''),
 'times': ('时代广场', 'Times Square', '', 40.7580, -73.9855, 'sight', ('天黑以后最亮', 'Brightest after dark'), [], ''),
 'battery': ('炮台公园', 'Battery Park', '', 40.7033, -74.0170, 'transport', ('去自由女神像的渡轮码头，上船前安检', 'The ferry to the Statue of Liberty, with security screening first'), [], ''),
 'liberty': ('自由女神像', 'Statue of Liberty', 'Statue of Liberty National Monument', 40.6892, -74.0445, 'sight', ('基座和皇冠要单独订票，皇冠票常常提前几个月售罄', 'Pedestal and crown need their own tickets; crown tickets sell out months ahead'), [('门票', '只在 Statue City Cruises 官网买，含埃利斯岛', 'Tickets', 'only from Statue City Cruises; Ellis Island included')], 'https://www.nps.gov/stli'),
 'ellis': ('埃利斯岛移民博物馆', 'Ellis Island', 'Ellis Island National Museum of Immigration', 40.6995, -74.0396, 'sight', ('1892–1954 年移民入境的地方', 'Where immigrants entered the US from 1892 to 1954'), [], 'https://www.nps.gov/elis'),
 'wtc': ('9/11 纪念馆', '9/11 Memorial & Museum', 'National September 11 Memorial & Museum', 40.7115, -74.0134, 'sight', ('双子塔原址上的两个纪念水池', 'Two memorial pools in the footprints of the Twin Towers'), [('开放', '博物馆 9:00–19:00；纪念广场免费', 'Hours', 'Museum 9:00–19:00; the plaza is free'), ('闭馆', '博物馆周二（个别周二开放）', 'Closed', 'Museum on Tuesdays (a few Tuesdays open)'), ('门票', '官网订时段票', 'Tickets', 'timed tickets online')], 'https://www.911memorial.org'),
 'nyse': ('华尔街', 'Wall Street', 'New York Stock Exchange', 40.7069, -74.0113, 'sight', ('证券交易所和联邦国家纪念堂', 'The Stock Exchange and Federal Hall'), [], ''),
 'bbridge': ('布鲁克林大桥', 'Brooklyn Bridge', '', 40.7061, -73.9969, 'sight', ('步行过桥约 30 分钟', 'About 30 minutes to walk across'), [], ''),
 'dumbo': ('DUMBO', 'DUMBO', 'Washington Street, Brooklyn', 40.7033, -73.9894, 'food', ('华盛顿街看曼哈顿大桥，河边看曼哈顿夜景', 'The Manhattan Bridge from Washington Street; the skyline from the waterfront'), [], ''),
 'met': ('大都会艺术博物馆', 'The Metropolitan Museum of Art', '', 40.7794, -73.9632, 'sight', ('埃及丹铎神庙、欧洲绘画和屋顶花园', 'The Temple of Dendur, European paintings and the roof garden'), [('开放', '10:00–17:00，周五、周六到 21:00', 'Hours', '10:00–17:00, Fridays and Saturdays until 21:00'), ('闭馆', '周三', 'Closed', 'Wednesdays'), ('门票', '成人 30 美元', 'Entry', 'Adults $30')], 'https://www.metmuseum.org'),
 'cpark': ('中央公园', 'Central Park', 'Bethesda Terrace', 40.7740, -73.9708, 'sight', ('毕士达喷泉、弓桥和草莓园', 'Bethesda Fountain, Bow Bridge and Strawberry Fields'), [], ''),
 'moma': ('现代艺术博物馆', 'Museum of Modern Art', 'MoMA', 40.7614, -73.9776, 'sight', ('梵高《星月夜》和莫奈《睡莲》', "Van Gogh's Starry Night and Monet's Water Lilies"), [('门票', '官网订票', 'Tickets', 'book online')], 'https://www.moma.org'),
 'rock': ('洛克菲勒中心观景台', 'Top of the Rock', 'Top of the Rock', 40.7593, -73.9794, 'sight', ('能拍到帝国大厦和中央公园', 'Views of the Empire State Building and Central Park'), [('门票', '官网订日落时段', 'Tickets', 'book a sunset slot online')], 'https://www.rockefellercenter.com/attractions/top-of-the-rock-observation-deck/'),
 'penn': ('纽约宾州车站', 'New York Penn Station', 'Moynihan Train Hall', 40.7514, -73.9963, 'transport', ('Amtrak 在莫伊尼汉列车大厅候车', 'Amtrak trains board from Moynihan Train Hall'), [], ''),
 'union_dc': ('华盛顿联合车站', 'Washington Union Station', 'Union Station', 38.8973, -77.0063, 'transport', ('', ''), [], ''),
 'hotel_dc': ('国家广场附近的酒店', 'Hotel near the National Mall', '', 38.8960, -77.0230, 'hotel', ('住 1 晚', '1 night'), [], ''),
 'capitol': ('美国国会大厦', 'United States Capitol', '', 38.8899, -77.0091, 'sight', ('从东侧的游客中心进，导览约 1 小时', 'Enter by the Visitor Center on the east side; tours take about an hour'), [('开放', '周一至周六 8:30–16:30', 'Hours', 'Mon–Sat 8:30–16:30'), ('预约', '官网免费预约导览', 'Booking', 'free tour reservations online')], 'https://www.visitthecapitol.gov'),
 'loc': ('国会图书馆', 'Library of Congress', 'Thomas Jefferson Building', 38.8887, -77.0047, 'sight', ('杰斐逊大楼的大厅和主阅览室', 'The Great Hall and Main Reading Room of the Jefferson Building'), [('开放', '10:00–17:00，周四到 20:00', 'Hours', '10:00–17:00, Thursdays until 20:00'), ('闭馆', '周日、周一', 'Closed', 'Sundays and Mondays'), ('预约', '官网免费时段票', 'Booking', 'free timed passes online')], 'https://www.loc.gov/visit/'),
 'airspace': ('国家航空航天博物馆', 'National Air and Space Museum', '', 38.8882, -77.0199, 'sight', ('莱特兄弟的飞机和阿波罗 11 号指令舱', "The Wright Flyer and Apollo 11's command module"), [('开放', '10:00–17:30', 'Hours', '10:00–17:30'), ('预约', '官网免费时段票', 'Booking', 'free timed passes online')], 'https://airandspace.si.edu'),
 'whitehouse': ('白宫', 'The White House', '', 38.8977, -77.0365, 'sight', ('在北边的拉法耶特广场看', 'See it from Lafayette Square on the north side'), [], ''),
 'wmon': ('华盛顿纪念碑', 'Washington Monument', '', 38.8895, -77.0353, 'sight', ('国家广场中间的方尖碑', 'The obelisk at the middle of the Mall'), [], ''),
 'lincoln': ('林肯纪念堂', 'Lincoln Memorial', '', 38.8893, -77.0502, 'sight', ('台阶上看倒影池和华盛顿纪念碑', 'From the steps, the Reflecting Pool and the Monument'), [('开放', '全天', 'Open', '24 hours'), ('门票', '免费', 'Entry', 'Free')], ''),
 'nmnh': ('国家自然历史博物馆', 'National Museum of Natural History', '', 38.8913, -77.0261, 'sight', ('希望钻石和恐龙厅', 'The Hope Diamond and the dinosaur hall'), [('开放', '10:00–17:30', 'Hours', '10:00–17:30'), ('门票', '免费', 'Entry', 'Free')], 'https://naturalhistory.si.edu'),
 'dca': ('里根国家机场', 'Ronald Reagan Washington National Airport', '', 38.8512, -77.0402, 'transport', ('地铁蓝线、黄线直达', 'On the Metro Blue and Yellow lines'), [], ''),
 'sfo': ('旧金山国际机场', 'San Francisco International Airport', '', 37.6213, -122.3790, 'transport', ('BART 进城约 30 分钟', 'BART to downtown in about 30 min'), [], ''),
 'hotel_sf': ('联合广场附近的酒店', 'Hotel near Union Square', '', 37.7880, -122.4075, 'hotel', ('住 3 晚', '3 nights'), [], ''),
 'lombard': ('九曲花街', 'Lombard Street', '', 37.8021, -122.4187, 'sight', ('八个急弯的花坛坡道', 'Eight hairpin turns between flower beds'), [], ''),
 'wharf': ('渔人码头和 39 号码头', "Fisherman's Wharf and Pier 39", 'Pier 39', 37.8087, -122.4098, 'food', ('码头边的海狮，酸面包碗装的蛤蜊浓汤', 'Sea lions on the docks; clam chowder in a sourdough bowl'), [], ''),
 'pier33': ('33 号码头', 'Pier 33 Alcatraz Landing', 'Alcatraz Landing', 37.8075, -122.4055, 'transport', ('去恶魔岛的唯一渡轮码头', 'The only ferry to Alcatraz'), [], ''),
 'alcatraz': ('恶魔岛', 'Alcatraz Island', '', 37.8267, -122.4230, 'sight', ('联邦监狱旧址，语音导览很好听', 'The old federal prison; the audio tour is excellent'), [('门票', '只在 Alcatraz City Cruises 官网买，常常提前几周售罄', 'Tickets', 'only from Alcatraz City Cruises; often sold out weeks ahead')], 'https://www.nps.gov/alca'),
 'ferrybldg': ('渡轮大厦', 'Ferry Building', 'Ferry Building Marketplace', 37.7955, -122.3937, 'food', ('湾区的生蚝、咖啡和面包店', 'Bay Area oysters, coffee and bakeries'), [], 'https://www.ferrybuildingmarketplace.com'),
 'chinatown_sf': ('旧金山唐人街', 'Chinatown, San Francisco', 'Dragon Gate', 37.7906, -122.4056, 'food', ('从格兰特街的龙门进去', 'Enter through the Dragon Gate on Grant Avenue'), [], ''),
 'palace': ('艺术宫', 'Palace of Fine Arts', '', 37.8029, -122.4484, 'sight', ('湖边的罗马式圆顶', 'A Roman-style rotunda by a lagoon'), [], ''),
 'ggb': ('金门大桥', 'Golden Gate Bridge', 'Golden Gate Bridge Welcome Center', 37.8078, -122.4757, 'sight', ('从南端游客中心走上桥，雾常在中午前散', 'Walk on from the south-end Welcome Center; the fog often lifts by noon'), [], ''),
 'teagarden': ('日本茶园', 'Japanese Tea Garden', '', 37.7701, -122.4705, 'sight', ('金门公园里的老茶园', 'The old tea garden in Golden Gate Park'), [], ''),
 'painted': ('彩绘女士', 'Painted Ladies', 'Alamo Square', 37.7762, -122.4328, 'sight', ('阿拉莫广场对面的一排维多利亚式房子', 'A row of Victorian houses facing Alamo Square'), [], ''),
 'twinpeaks': ('双子峰', 'Twin Peaks', '', 37.7544, -122.4477, 'sight', ('俯瞰整个旧金山，风大要带外套', 'The whole city below; bring a jacket for the wind'), [], ''),
 'lonecypress': ('十七英里路孤柏', 'Lone Cypress, 17-Mile Drive', 'The Lone Cypress', 36.5687, -121.9655, 'sight', ('私家风景路，按车收费', 'A private scenic road with a per-car fee'), [], ''),
 'carmel': ('卡梅尔海边小镇', 'Carmel-by-the-Sea', '', 36.5552, -121.9233, 'food', ('童话小屋和白沙滩', 'Storybook cottages and a white beach'), [], ''),
 'bixby': ('比克斯比桥', 'Bixby Creek Bridge', '', 36.3715, -121.9017, 'sight', ('大苏尔最有名的拱桥，北侧路边停车看', 'The famous Big Sur arch; park on the north side to look'), [], ''),
 'mcway': ('麦克威瀑布', 'McWay Falls', '', 36.1578, -121.6720, 'sight', ('瀑布直接落到沙滩上，从步道看', 'A waterfall dropping straight onto the beach, seen from the trail'), [], ''),
 'seals': ('皮德拉斯布兰卡斯象海豹观景点', 'Piedras Blancas Elephant Seal Rookery', 'Elephant Seal Vista Point', 35.6635, -121.2585, 'sight', ('全年都能看到象海豹，冬天最多', 'Elephant seals all year, most in winter'), [('门票', '免费', 'Entry', 'Free')], ''),
 'hotel_cam': ('坎布里亚的酒店', 'Hotel in Cambria', '', 35.5641, -121.0807, 'hotel', ('住 1 晚', '1 night'), [], ''),
 'hearst': ('赫氏古堡', 'Hearst Castle', 'Hearst Castle Visitor Center', 35.6509, -121.1857, 'sight', ('报业大亨赫斯特的山顶庄园，从游客中心坐巴士上山', "Newspaper magnate Hearst's hilltop estate; a bus goes up from the visitor center"), [('预约', '官网订导览', 'Booking', 'book a tour online')], 'https://hearstcastle.org'),
 'sb': ('圣塔芭芭拉', 'Santa Barbara', 'Stearns Wharf', 34.4100, -119.6855, 'food', ('西班牙风格的白墙红瓦小城，海边木栈桥', 'A white-walled, red-roofed Spanish-style town with a wooden wharf'), [], ''),
 'smpier': ('圣莫尼卡码头', 'Santa Monica Pier', '', 34.0094, -118.4973, 'sight', ('66 号公路的终点牌和摩天轮', 'The Route 66 end sign and the Ferris wheel'), [], ''),
 'hotel_la': ('好莱坞的酒店', 'Hotel in Hollywood', '', 34.1010, -118.3380, 'hotel', ('住 2 晚', '2 nights'), [], ''),
 'walkfame': ('好莱坞星光大道', 'Hollywood Walk of Fame', 'TCL Chinese Theatre', 34.1022, -118.3409, 'sight', ('中国剧院门前的手印和星星', 'Handprints and stars outside the Chinese Theatre'), [], ''),
 'getty': ('盖蒂中心', 'Getty Center', '', 34.0780, -118.4741, 'sight', ('山顶的白色美术馆和花园，梵高《鸢尾花》', "A white hilltop museum and garden; Van Gogh's Irises"), [('开放', '10:00–18:30，周六到 21:00', 'Hours', '10:00–18:30, Saturdays until 21:00'), ('闭馆', '周一', 'Closed', 'Mondays'), ('门票', '免费；停车每车 25 美元，15:00 后 15 美元', 'Entry', 'Free; parking $25 a car, $15 after 15:00')], 'https://www.getty.edu'),
 'griffith': ('格里菲斯天文台', 'Griffith Observatory', '', 34.1184, -118.3004, 'sight', ('看好莱坞标志和洛杉矶夜景', 'The Hollywood Sign and the city lights'), [('开放', '周二至周五 12:00–22:00，周末 10:00–22:00', 'Hours', 'Tue–Fri 12:00–22:00, weekends 10:00–22:00'), ('闭馆', '周一', 'Closed', 'Mondays'), ('门票', '免费', 'Entry', 'Free')], 'https://griffithobservatory.lacity.gov'),
 'sevenmagic': ('七魔山', 'Seven Magic Mountains', '', 35.8383, -115.2705, 'sight', ('沙漠里七根彩色石柱，离拉斯维加斯约 30 分钟', 'Seven painted rock towers in the desert, 30 min from Las Vegas'), [('门票', '免费', 'Entry', 'Free')], ''),
 'hotel_lv': ('拉斯维加斯大道上的酒店', 'Hotel on the Las Vegas Strip', '', 36.1147, -115.1728, 'hotel', ('住 2 晚（第 11、13 天）', '2 nights (days 11 and 13)'), [], ''),
 'bellagio': ('百乐宫喷泉', 'Fountains of Bellagio', '', 36.1128, -115.1741, 'sight', ('傍晚起每 15 分钟一场，免费', 'Every 15 min from the evening, free'), [], ''),
 'hoover': ('胡佛水坝', 'Hoover Dam', '', 36.0161, -114.7377, 'sight', ('内华达和亚利桑那的州界，过安检才能开上坝顶', 'On the Nevada–Arizona line; a security check before driving onto the dam'), [], 'https://www.usbr.gov/lc/hooverdam/'),
 'seligman': ('塞利格曼', 'Seligman', '', 35.3256, -112.8749, 'food', ('66 号公路上的老镇，复古加油站和小餐馆', 'An old Route 66 town of vintage gas stations and diners'), [], ''),
 'mather': ('大峡谷南缘马瑟观景点', 'Mather Point, Grand Canyon South Rim', 'Mather Point', 36.0617, -112.1077, 'sight', ('游客中心旁，看日出最好的地方之一', 'By the visitor center; one of the best sunrise spots'), [('门票', '每辆车 35 美元，7 天有效；16 岁以上非美国居民每人另加 100 美元', 'Entry', '$35 a car for 7 days; non-US residents 16 and over pay $100 more each'), ('付款', '只收银行卡', 'Payment', 'cards only')], 'https://www.nps.gov/grca'),
 'hotel_gc': ('大峡谷村的酒店', 'Hotel in Grand Canyon Village', '', 36.0574, -112.1376, 'hotel', ('住 1 晚；园内酒店要很早订，订不到就住南门外的图萨扬', '1 night; park lodges book up early, otherwise stay in Tusayan outside the south gate'), [], ''),
 'yavapai': ('亚瓦帕观景点', 'Yavapai Point', 'Yavapai Geology Museum', 36.0657, -112.1170, 'sight', ('看日落，地质博物馆的大窗正对峡谷', 'Sunset, and a geology museum whose big windows face the canyon'), [], ''),
 'brightangel': ('光明天使步道', 'Bright Angel Trail', 'Bright Angel Trailhead', 36.0578, -112.1435, 'sight', ('走到第一个隧道来回约 1 小时；下去容易上来难，带够水', 'About an hour to the first tunnel and back; going down is easy, coming up is not, so carry water'), [], ''),
 'fremont': ('弗里蒙特街', 'Fremont Street Experience', '', 36.1707, -115.1440, 'sight', ('老城区头顶的 LED 天幕，晚上每小时放灯光秀', 'The old downtown under an LED canopy, with light shows every hour at night'), [('门票', '免费', 'Entry', 'Free')], ''),
 'las': ('哈里·里德国际机场', 'Harry Reid International Airport', '', 36.0855, -115.1498, 'transport', ('租车中心在机场外，坐免费接驳车到航站楼', 'The rental car center is off-site; a free shuttle runs to the terminals'), [], ''),
 'universal': ('好莱坞环球影城', 'Universal Studios Hollywood', '', 34.1381, -118.3534, 'backup', ('想去的话在洛杉矶多留一天', 'Add a day in Los Angeles for it'), [], 'https://www.universalstudioshollywood.com'),
 'yosemite': ('约塞米蒂国家公园', 'Yosemite National Park', 'Yosemite Village', 37.7482, -119.5869, 'backup', ('从旧金山开车约 4 小时，可以在第 7 天和第 8 天之间加两天', 'About 4 hours by car from San Francisco; fits as two extra days after day 7'), [], 'https://www.nps.gov/yose'),
 'philly': ('费城独立宫', 'Independence Hall, Philadelphia', 'Independence Hall', 39.9489, -75.1500, 'backup', ('纽约去华盛顿的火车在费城停，可以中途下车半天', 'The New York–Washington trains stop in Philadelphia; break the journey for half a day'), [], 'https://www.nps.gov/inde'),
},
days=[
 (('抵达纽约', 'Arrive in New York'), ('地铁和公交可以直接刷银行卡或手机（OMNY）。', 'Tap a bank card or phone on subways and buses (OMNY).'), [
  ('jfk', '13:00', '14:00', 'train', ('14:00–14:15 AirTrain 机场–Jamaica；14:25–14:50 长岛铁路 Jamaica–宾州车站；14:50–15:05 步行', '14:00–14:15 AirTrain to Jamaica; 14:25–14:50 LIRR, Jamaica to Penn Station; 14:50–15:05 walk'), ('入境排队可能要 1 小时以上', 'Immigration can take over an hour')),
  ('hotel_nyc', '15:05', '18:00', 'walk', ('18:00–18:10 步行', '18:00–18:10 walk'), ('办好入住休息一下', 'Check in and rest')),
  ('times', '18:10', '20:00', 'walk', ('20:00–20:10 步行', '20:00–20:10 walk'), ('晚饭在附近吃，也可以看一场百老汇', 'Dinner nearby, or a Broadway show')),
  ('hotel_nyc', '20:10', '', '', N, N),
 ]),
 (('自由女神像和下曼哈顿', 'Statue of Liberty and Lower Manhattan'), ('自由女神像的渡轮票和 9/11 博物馆的时段票都要提前订；博物馆周二通常不开。', 'Book the Statue of Liberty ferry and a 9/11 Museum slot ahead; the museum is usually closed on Tuesdays.'), [
  ('hotel_nyc', '', '07:45', 'subway', ('07:50–08:15 地铁 1 号线 时代广场–South Ferry；08:15–08:20 步行', '07:50–08:15 subway line 1, Times Sq to South Ferry; 08:15–08:20 walk'), N),
  ('battery', '08:20', '09:00', 'boat', ('09:00–09:15 渡轮 炮台公园–自由岛', '09:00–09:15 ferry, Battery Park to Liberty Island'), ('坐第一班船人最少', 'The first boat is the least crowded')),
  ('liberty', '09:15', '11:15', 'boat', ('11:15–11:30 渡轮 自由岛–埃利斯岛', '11:15–11:30 ferry to Ellis Island'), N),
  ('ellis', '11:30', '12:45', 'boat', ('12:45–13:00 渡轮 埃利斯岛–炮台公园', '12:45–13:00 ferry back to Battery Park'), N),
  ('battery', '13:00', '13:05', 'walk', ('13:05–13:20 步行', '13:05–13:20 walk'), N),
  ('wtc', '13:20', '16:00', 'walk', ('16:00–16:10 步行', '16:00–16:10 walk'), ('先在附近吃午饭，博物馆约 2 小时', 'Lunch nearby first; the museum takes about 2 hours')),
  ('nyse', '16:10', '16:40', 'walk', ('16:40–17:00 步行', '16:40–17:00 walk'), ('铜牛在南边的鲍灵格林公园', 'The Charging Bull is just south at Bowling Green')),
  ('bbridge', '17:00', '17:40', 'walk', ('17:40–17:50 步行下桥', '17:40–17:50 walk off the bridge'), ('从曼哈顿这头走向布鲁克林', 'Walk from Manhattan towards Brooklyn')),
  ('dumbo', '17:50', '20:00', 'subway', ('20:00–20:10 步行到 York St；20:10–20:35 地铁 F 线 到 42 街–布莱恩特公园；20:35–20:45 步行', '20:00–20:10 walk to York St; 20:10–20:35 F train to 42 St–Bryant Park; 20:35–20:45 walk'), ('河边看日落，晚饭在这里吃', 'Sunset by the river and dinner here')),
  ('hotel_nyc', '20:45', '', '', N, N),
 ]),
 (('大都会博物馆、中央公园和 MoMA', 'The Met, Central Park and MoMA'), ('大都会博物馆周三闭馆；洛克菲勒中心观景台提前订日落时段。', 'The Met is closed on Wednesdays; book a sunset slot at Top of the Rock.'), [
  ('hotel_nyc', '', '09:20', 'subway', ('09:20–09:50 地铁 S 线 到中央车站，换 4/5 号线 到 86 街；09:50–10:00 步行', '09:20–09:50 shuttle S to Grand Central, then the 4/5 to 86 St; 09:50–10:00 walk'), N),
  ('met', '10:00', '13:00', 'walk', ('13:00–13:10 步行', '13:00–13:10 walk'), ('上屋顶花园看中央公园', 'Go up to the roof garden for the view over the park')),
  ('cpark', '13:10', '15:00', 'walk', ('15:00–15:40 穿过公园沿第五大道步行', '15:00–15:40 walk through the park and down Fifth Avenue'), ('午饭在公园里随便吃点', 'A light lunch in the park')),
  ('moma', '15:40', '17:30', 'walk', ('17:30–17:40 步行', '17:30–17:40 walk'), N),
  ('rock', '17:40', '19:30', 'walk', ('19:30–19:45 步行', '19:30–19:45 walk'), N),
  ('hotel_nyc', '19:45', '', '', N, N),
 ]),
 (('坐火车去华盛顿', 'By train to Washington'), ('Amtrak 车票越早买越便宜；国会大厦周日不开放，国会图书馆周日、周一闭馆，两处都要预约。', "Amtrak fares rise as the date nears; the Capitol is closed on Sundays and the Library of Congress on Sundays and Mondays; book both."), [
  ('hotel_nyc', '', '07:15', 'walk', ('07:15–07:30 步行', '07:15–07:30 walk'), N),
  ('penn', '07:30', '08:00', 'train', ('08:00–11:25 Amtrak 东北区域列车 纽约–华盛顿联合车站', '08:00–11:25 Amtrak Northeast Regional, New York to Washington Union Station'), ('Acela 快线约 3 小时，票价更高', 'Acela takes about 3 hours and costs more')),
  ('union_dc', '11:25', '11:40', 'car', ('11:40–11:55 打车', '11:40–11:55 taxi'), N),
  ('hotel_dc', '11:55', '12:45', 'walk', ('12:45–13:10 步行', '12:45–13:10 walk'), ('寄存行李，附近吃午饭', 'Leave the luggage and have lunch nearby')),
  ('capitol', '13:10', '14:40', 'walk', ('14:40–14:50 步行过地下通道', '14:40–14:50 walk through the tunnel'), ('提前 45 分钟到，要过安检', 'Arrive 45 min early for security')),
  ('loc', '14:50', '15:40', 'walk', ('15:40–16:00 步行', '15:40–16:00 walk'), N),
  ('airspace', '16:00', '17:30', 'walk', ('17:30–17:50 步行', '17:30–17:50 walk'), N),
  ('hotel_dc', '17:50', '', '', N, N),
 ]),
 (('国家广场，飞旧金山', 'The National Mall, then fly to San Francisco'), ('旧金山比华盛顿晚 3 小时。里根机场直飞旧金山的航班不多，也可以从杜勒斯机场（IAD）飞。', 'San Francisco is 3 hours behind Washington. Few flights go nonstop from Reagan National to SFO; Dulles (IAD) has more.'), [
  ('hotel_dc', '', '08:00', 'walk', ('08:00–08:20 步行', '08:00–08:20 walk'), N),
  ('whitehouse', '08:20', '08:45', 'walk', ('08:45–09:00 步行', '08:45–09:00 walk'), N),
  ('wmon', '09:00', '09:20', 'walk', ('09:20–09:45 沿倒影池步行，经过二战纪念碑', '09:20–09:45 walk along the Reflecting Pool past the WWII Memorial'), N),
  ('lincoln', '09:45', '10:30', 'car', ('10:30–10:45 打车', '10:30–10:45 taxi'), N),
  ('nmnh', '10:45', '12:30', 'walk', ('12:30–12:45 步行', '12:30–12:45 walk'), N),
  ('hotel_dc', '12:45', '13:15', 'subway', ('13:15–13:25 步行到 Metro Center；13:30–13:50 地铁蓝线 到里根国家机场', '13:15–13:25 walk to Metro Center; 13:30–13:50 Metro Blue Line to Reagan National Airport'), ('取行李', 'Collect the luggage')),
  ('dca', '13:50', '15:00', 'flight', ('15:00–18:15 航班 DCA–SFO（当地时间）', '15:00–18:15 flight, DCA to SFO (local times)'), N),
  ('sfo', '18:15', '18:45', 'train', ('18:45–19:20 BART 旧金山机场–Powell St；19:20–19:30 步行', '18:45–19:20 BART, SFO to Powell St; 19:20–19:30 walk'), N),
  ('hotel_sf', '19:30', '', '', N, N),
 ]),
 (('恶魔岛和渔人码头', "Alcatraz and Fisherman's Wharf"), ('恶魔岛船票提前几周订。', 'Book the Alcatraz ferry weeks ahead.'), [
  ('hotel_sf', '', '08:00', 'cable', ('08:00–08:10 步行到 Powell 和 Market 街口；08:15–08:35 Powell-Hyde 线缆车 到 Hyde 和 Lombard 街口', '08:00–08:10 walk to Powell and Market; 08:15–08:35 Powell–Hyde cable car to Hyde and Lombard'), ('缆车起点排队长，可以在后面的站上车', 'The queue at the turnaround is long; board at a later stop')),
  ('lombard', '08:35', '09:00', 'walk', ('09:00–09:20 步行下坡', '09:00–09:20 walk downhill'), N),
  ('wharf', '09:20', '10:20', 'walk', ('10:20–10:30 步行', '10:20–10:30 walk'), N),
  ('pier33', '10:30', '10:50', 'boat', ('10:50–11:05 渡轮 33 号码头–恶魔岛', '10:50–11:05 ferry to Alcatraz'), N),
  ('alcatraz', '11:05', '13:30', 'boat', ('13:30–13:45 渡轮回 33 号码头', '13:30–13:45 ferry back to Pier 33'), N),
  ('pier33', '13:45', '13:50', 'tram', ('13:50–14:05 F 线有轨电车 到渡轮大厦', '13:50–14:05 F-line streetcar to the Ferry Building'), N),
  ('ferrybldg', '14:05', '15:30', 'walk', ('15:30–15:50 步行', '15:30–15:50 walk'), ('晚一点的午饭', 'A late lunch')),
  ('chinatown_sf', '15:50', '17:30', 'walk', ('17:30–17:40 步行', '17:30–17:40 walk'), N),
  ('hotel_sf', '17:40', '', '', N, N),
 ]),
 (('金门大桥和旧金山西边', 'The Golden Gate and the west side'), ('旧金山夏天也冷，多带一件外套。', 'San Francisco is cold even in summer; bring a jacket.'), [
  ('hotel_sf', '', '08:45', 'car', ('08:45–09:05 打车', '08:45–09:05 taxi'), N),
  ('palace', '09:05', '09:45', 'car', ('09:45–09:55 打车', '09:45–09:55 taxi'), N),
  ('ggb', '09:55', '12:00', 'car', ('12:00–12:20 打车', '12:00–12:20 taxi'), ('走到第一座桥塔再回来，约 1 小时', 'Walk to the first tower and back, about an hour')),
  ('teagarden', '12:20', '13:45', 'car', ('13:45–14:00 打车', '13:45–14:00 taxi'), ('午饭在金门公园附近吃', 'Lunch near Golden Gate Park')),
  ('painted', '14:00', '14:40', 'car', ('14:40–15:00 打车', '14:40–15:00 taxi'), N),
  ('twinpeaks', '15:00', '15:45', 'car', ('15:45–16:10 打车', '15:45–16:10 taxi'), N),
  ('hotel_sf', '16:10', '', '', N, ('晚上自由活动', 'A free evening')),
 ]),
 (('一号公路：蒙特雷和大苏尔', 'Highway 1: Monterey and Big Sur'), ('今天开始租车，一路到拉斯维加斯还车（异地还车要加费）。大苏尔一段雨季偶尔塌方封路，出发前查 Caltrans QuickMap；沿途很长一段没有信号和加油站。', 'Pick up a rental car today and return it in Las Vegas (one-way fees apply). Landslides sometimes close Big Sur in the rainy season; check Caltrans QuickMap first. Long stretches have no signal and no fuel.'), [
  ('hotel_sf', '', '08:00', 'car', ('08:00–10:30 开车 旧金山–十七英里路', '08:00–10:30 drive, San Francisco to 17-Mile Drive'), ('在城里取车', 'Pick up the car in the city')),
  ('lonecypress', '10:30', '11:30', 'car', ('11:30–11:45 开车', '11:30–11:45 drive'), N),
  ('carmel', '11:45', '13:00', 'car', ('13:00–13:30 开车', '13:00–13:30 drive'), ('午饭', 'Lunch')),
  ('bixby', '13:30', '13:50', 'car', ('13:50–14:40 开车', '13:50–14:40 drive'), N),
  ('mcway', '14:40', '15:10', 'car', ('15:10–16:40 开车', '15:10–16:40 drive'), N),
  ('seals', '16:40', '17:10', 'car', ('17:10–17:35 开车', '17:10–17:35 drive'), N),
  ('hotel_cam', '17:35', '', '', N, N),
 ]),
 (('赫氏古堡、圣塔芭芭拉和圣莫尼卡', 'Hearst Castle, Santa Barbara and Santa Monica'), ('赫氏古堡导览提前在官网订。', 'Book the Hearst Castle tour online ahead.'), [
  ('hotel_cam', '', '08:30', 'car', ('08:30–08:50 开车', '08:30–08:50 drive'), N),
  ('hearst', '08:50', '11:30', 'car', ('11:30–14:00 开车', '11:30–14:00 drive'), N),
  ('sb', '14:00', '15:30', 'car', ('15:30–17:15 开车，经马里布沿海', '15:30–17:15 drive along the Malibu coast'), ('午饭在海边', 'Lunch by the sea')),
  ('smpier', '17:15', '19:00', 'car', ('19:00–19:45 开车', '19:00–19:45 drive'), ('看日落', 'Watch the sunset')),
  ('hotel_la', '19:45', '', '', N, N),
 ]),
 (('洛杉矶', 'Los Angeles'), ('盖蒂中心和格里菲斯天文台都是周一闭馆。', 'The Getty Center and Griffith Observatory both close on Mondays.'), [
  ('hotel_la', '', '09:00', 'walk', ('09:00–09:10 步行', '09:00–09:10 walk'), N),
  ('walkfame', '09:10', '10:15', 'car', ('10:15–11:00 开车', '10:15–11:00 drive'), N),
  ('getty', '11:00', '14:30', 'car', ('14:30–15:30 开车', '14:30–15:30 drive'), ('停车后坐山下的小火车上去；午饭在馆内', 'Park and ride the tram up the hill; lunch at the museum')),
  ('griffith', '15:30', '19:00', 'car', ('19:00–19:20 开车', '19:00–19:20 drive'), ('天文台旁边的停车场很快就满，可以停在山下走上来', 'The lot fills fast; park lower down and walk up')),
  ('hotel_la', '19:20', '', '', N, N),
 ]),
 (('开车去拉斯维加斯', 'Drive to Las Vegas'), ('早点出发避开洛杉矶的早高峰。', "Leave early to beat Los Angeles traffic."), [
  ('hotel_la', '', '07:30', 'car', ('07:30–12:00 开车 洛杉矶–七魔山（I-15）', '07:30–12:00 drive, Los Angeles to Seven Magic Mountains (I-15)'), ('中途在 Barstow 休息吃饭', 'Stop for a meal in Barstow')),
  ('sevenmagic', '12:00', '12:30', 'car', ('12:30–13:00 开车', '12:30–13:00 drive'), N),
  ('hotel_lv', '13:00', '17:30', 'walk', ('17:30–17:45 步行', '17:30–17:45 walk'), ('入住，下午在泳池或赌场', 'Check in; the pool or the casinos in the afternoon')),
  ('bellagio', '17:45', '19:30', 'walk', ('19:30–19:45 步行', '19:30–19:45 walk'), ('晚饭在大道上的自助餐', 'Dinner at a Strip buffet')),
  ('hotel_lv', '19:45', '', '', N, N),
 ]),
 (('胡佛水坝、66 号公路和大峡谷', 'Hoover Dam, Route 66 and the Grand Canyon'), ('亚利桑那比内华达晚 1 小时（夏天两边时间相同）。大峡谷园内住宿要提前很久订。', 'Arizona is an hour ahead of Nevada in winter (the same time in summer). Book park lodging far ahead.'), [
  ('hotel_lv', '', '08:00', 'car', ('08:00–08:45 开车', '08:00–08:45 drive'), N),
  ('hoover', '08:45', '10:00', 'car', ('10:00–12:30 开车', '10:00–12:30 drive'), ('走上旁边的迈克·奥卡拉汉–帕特·蒂尔曼纪念大桥看水坝全景', 'Walk onto the Mike O’Callaghan–Pat Tillman Bridge for the view of the dam')),
  ('seligman', '12:30', '13:30', 'car', ('13:30–15:30 开车', '13:30–15:30 drive'), ('午饭', 'Lunch')),
  ('mather', '15:30', '16:30', 'car', ('16:30–16:45 开车', '16:30–16:45 drive'), N),
  ('hotel_gc', '16:45', '17:15', 'bus', ('17:15–17:35 园内免费班车 蓝线', '17:15–17:35 free park shuttle, Blue route'), N),
  ('yavapai', '17:35', '18:45', 'bus', ('18:45–19:05 园内免费班车 回村子', '18:45–19:05 free shuttle back to the village'), ('查好当天日落时间', 'Check the sunset time for the day')),
  ('hotel_gc', '19:05', '', '', N, N),
 ]),
 (('大峡谷日出，回拉斯维加斯', 'Grand Canyon sunrise, back to Las Vegas'), ('峡谷边冬天很冷，日出前要穿厚外套。', 'The rim is very cold in winter; dress warmly for sunrise.'), [
  ('hotel_gc', '', '05:45', 'car', ('05:45–06:00 开车', '05:45–06:00 drive'), N),
  ('mather', '06:00', '07:15', 'car', ('07:15–07:30 开车', '07:15–07:30 drive'), N),
  ('brightangel', '07:30', '09:30', 'car', ('09:30–14:00 开车 大峡谷–拉斯维加斯（经威廉姆斯、金曼）', '09:30–14:00 drive, Grand Canyon to Las Vegas (via Williams and Kingman)'), N),
  ('hotel_lv', '14:00', '19:00', 'car', ('19:00–19:20 打车', '19:00–19:20 taxi'), ('入住休息', 'Check in and rest')),
  ('fremont', '19:20', '21:30', 'car', ('21:30–21:50 打车', '21:30–21:50 taxi'), ('晚饭在老城区', 'Dinner downtown')),
  ('hotel_lv', '21:50', '', '', N, N),
 ]),
 (('飞回纽约', 'Fly back to New York'), ('纽约比拉斯维加斯早 3 小时。在肯尼迪机场转国际航班至少留 4 小时，或者在纽约多住一晚。', 'New York is 3 hours ahead of Las Vegas. Allow at least 4 hours to connect to an international flight at JFK, or stay one more night in New York.'), [
  ('hotel_lv', '', '05:45', 'car', ('05:45–06:00 开车到机场租车中心；06:10–06:25 接驳车 到航站楼', '05:45–06:00 drive to the rental car center; 06:10–06:25 shuttle to the terminal'), ('还车', 'Return the car')),
  ('las', '06:25', '08:00', 'flight', ('08:00–16:20 航班 LAS–JFK（当地时间）', '08:00–16:20 flight, LAS to JFK (local times)'), N),
  ('jfk', '16:20', '', '', N, ('国际航班至少提前 3 小时到', 'Arrive at least 3 hours before an international flight')),
 ]),
], backups=['universal', 'yosemite', 'philly']))

G.sort(key=lambda g: len(g['days']))  # the home page lists guides from shortest to longest

def build(g, L):
    zh = L == 'zh'
    places = {}
    for pid, (nz, ne, loc, lat, lng, kind, desc, facts, link) in g['places'].items():
        o = {'name': nz if zh else ne}
        if loc and loc != o['name']: o['nameLocal'] = loc
        other = ne if zh else nz
        if other and other != o['name'] and other != loc: o['nameEn' if zh else 'nameZh'] = other
        o.update({'lat': lat, 'lng': lng, 'approx': kind == 'hotel', 'kind': kind, 'desc': desc[0 if zh else 1],
                  'facts': [[f[0], f[1]] if zh else [f[2], f[3]] for f in facts]})
        if link: o['link'] = link
        places[pid] = o
    days = []
    for (title, notes, stops) in g['days']:
        ss = []
        for (pid, t, e, mode, leg, note) in stops:
            s = {'place': pid, 'time': t, 'end': e}
            if mode and leg[0]: s['mode'] = mode
            s['leg'] = leg[0 if zh else 1]
            n = note[0 if zh else 1]
            if n: s['note'] = n
            ss.append(s)
        days.append({'date': '', 'weekday': '', 'title': title[0 if zh else 1], 'notes': notes[0 if zh else 1], 'stops': ss})
    cur = {'paris': 'EUR', 'chengdu': 'CNY', 'swiss': 'CHF', 'japan': 'JPY', 'tokyo': 'JPY', 'kansai': 'JPY', 'london': 'GBP', 'usa': 'USD'}.get(g['id'])
    return {'version': 1, 'title': g['title'][0 if zh else 1], 'dateRange': '', **({'currency': cur} if cur else {}), 'places': places, 'days': days, 'backups': list(g['backups'])}


import io, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stale(today=None):
    """Guides whose facts were last checked more than six months ago."""
    import datetime
    t = today or datetime.date.today()
    out = []
    for g in G:
        y, m = map(int, g['checked'].split('-'))
        if (t.year - y) * 12 + t.month - m > 6: out.append((g['id'], g['checked']))
    return out


def check():
    out = {}
    ids = [g['id'] for g in G]
    assert len(ids) == len(set(ids)), 'duplicate guide ids'
    for g in G:
        assert re.fullmatch(r'20\d\d-(0[1-9]|1[0-2])', g.get('checked', '')), f"{g['id']}: checked='YYYY-MM' is missing"
        first, last = g['days'][0][2][0][0], g['days'][-1][2][-1][0]
        assert first == last and g['places'][first][5] == 'transport', f"{g['id']}: must arrive and leave through the same hub ({first} / {last})"
        for L in ('zh', 'en'):
            t = build(g, L)
            used = {s['place'] for d in t['days'] for s in d['stops']} | set(t['backups'])
            for d in t['days']:
                for s in d['stops']: assert s['place'] in t['places'], (g['id'], s['place'])
            assert used == set(t['places']), (g['id'], 'unused places', set(t['places']) - used)
            out[f"{g['id']}-{L}"] = t
        print(f"{g['id']:8} {len(g['days']):2} days {len(g['places']):3} places  checked {g['checked']}")
    for gid, c in stale(): print(f'** {gid} was last checked {c}: check line names, closing days, tickets and transfers again')
    return out


def render(s, out):
    nl = '\r\n' if '\r\n' in s[:3000] else '\n'
    old = re.findall(r'<script type="application/json" id="guide-[^"]*">.*?</script>\r?\n?', s, re.S)
    assert old, 'no guide-* blocks found in index.html'
    first = s.index(old[0])
    for o in old: s = s.replace(o, '')
    esc = '<' + chr(92) + '/'
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')).replace('</', esc)
    s = s[:first] + ''.join(f'<script type="application/json" id="guide-{k}">{js(v)}</script>{nl}' for k, v in out.items()) + s[first:]
    i = s.index('const SAMPLES=['); j = s.index('];', i) + 2
    meta = ','.join("{id:'%s',zh:'#guide-%s-zh',en:'#guide-%s-en',area:['%s','%s']}" % (g['id'], g['id'], g['id'], *g['area']) for g in G)
    return s[:i] + 'const SAMPLES=[' + meta + '];' + s[j:]


def main():
    out = check()
    if '--check' in sys.argv: return
    p = os.path.join(ROOT, 'index.html')
    s = io.open(p, encoding='utf-8', newline='').read()
    s2 = render(s, out)
    if '--verify' in sys.argv:
        if s2 != s: sys.exit('index.html guides differ from tools/guides.py: edit tools/guides.py, then run python tools/guides.py')
        print('index.html guides match tools/guides.py'); return
    io.open(p, 'w', encoding='utf-8', newline='').write(s2)
    print('written to index.html:', len(out), 'guide blocks')


if __name__ == '__main__':
    main()
