# 路书 Itinemap

**中文** | [English](README.en.md)

路书是一个免费、开源的旅行规划网页。把旅行攻略或 AI 写的行程放进来，它会生成一张可以编辑的行程地图：每天去哪、几点到、怎么走，都在地图和时间线上。

**打开就能用：<https://tantian2005.github.io/Itinemap/>**

不用注册，手机和电脑都能用，界面有中文和英文。

![电脑上的行程页：左边是巴黎第 2 天的时间线，右边是当天的路线地图](screenshots/desktop-zh.webp)

<p align="center">
  <img src="screenshots/phone-zh.webp" width="300" alt="手机上的行程页：上面是地图，下面是当天的安排">
  <img src="screenshots/on-trip-zh.webp" width="300" alt="手机上的旅行中页面：下一站是卢浮宫，8 分钟后到">
</p>

<p align="center"><sub>手机上的行程页和旅行中页面。截图里的行程是自带的「巴黎 3 日」，地图 © OpenStreetMap 贡献者、OpenMapTiles、OpenFreeMap。</sub></p>

## 怎么用

1. 在「导入」页点「复制提示词」，连同你的攻略一起发给 ChatGPT、Claude 或其他 AI。
2. 把 AI 的回复粘贴回来，或者打开它生成的 .json 文件，点「生成地图」。
3. 看一下列出的问题，改好时间和顺序，就可以分享或带着出发了。

没有攻略也可以新建一个空白行程，在地图上搜索地点，自己一站一站地加。

想先看看效果，可以打开「行程」页里的官方攻略：巴黎、成都、东京、京都·大阪、伦敦、瑞士、日本和美国，3 到 14 天。

## 能做什么

**规划**

- 拖动调整顺序，或把一站拖到另一天；改动可以撤销。
- 支持步行、骑行、公共交通、火车、开车、坐船和飞机。没写时间的路段会估算用时。
- 导入后会检查常见错误，比如地点离得太远、时间倒着走、到的时候已经关门。一部分可以一键修好，其余的可以复制给 AI 去改。
- 记录预订号、费用、门票和行前待办。费用按类别和每天合计，不同货币会换算。
- 查看每天的天气，以及往年各月的气温和下雨天数。

**旅行中**

- 显示下一站、预计到达时间和今天剩下的安排，点一下就能导航。
- 晚了可以重排今天剩下的行程。
- 随手记下花的钱，到门口直接出示存好的门票图片或 PDF。
- 没有网络时也能打开已保存的行程。填了日期的行程还可以提前下载地图。

**分享**

- 发一个链接，对方打开就能看，也能存成自己的行程。
- 导出长图、回放视频、日历、Word、Excel 或 PDF。
- 扫码或输入 4 位代码，把行程传到另一台设备。

在中国大陆，「清晰」地图使用高德，「街道」和「离线」使用 OpenStreetMap，粘贴高德和百度的地点链接会自动换算坐标。

## 数据存在哪里

行程和票据只保存在你的浏览器里，没有账号，也没有我们的服务器。清除浏览器数据会一起删掉行程，所以请不时在「设置」里备份。

搜索地点、加载地图、查路线和天气时，浏览器会把地名或坐标发给[下面列出的服务](#数据来源)。联网传到另一台设备时，行程加密后经 ppng.io 中转。分享链接里就包含整个行程，拿到链接的人都能看到。

## 本地运行

这是一个静态网页，程序都在 `index.html` 里，没有构建步骤。可以直接双击打开，也可以起一个本地服务器：

```bash
python -m http.server 8000
```

然后打开 <http://localhost:8000/>。要自己部署，把仓库根目录放到任意静态托管上就行。

改完代码后运行检查（测试需要 Node.js 和 Playwright）：

```bash
python tools/lint.py
node tools/run_tests.mjs
```

## JSON 格式

一般不用手写，「导入」页的提示词会告诉 AI 怎么写，完整的规则也在提示词里。下面是一个最小的例子：

<details>
<summary>例子和字段说明</summary>

```json
{
  "version": 1,
  "title": "巴黎2日",
  "dateRange": "5.1–5.2",
  "places": {
    "hotel": {"name": "Hôtel du Nord", "lat": 48.8721, "lng": 2.3426, "approx": true, "kind": "hotel", "desc": "", "facts": []},
    "louvre": {"name": "卢浮宫", "nameLocal": "Musée du Louvre", "lat": 48.8606, "lng": 2.3376, "approx": false,
               "kind": "sight", "desc": "需预约", "facts": [["开放", "09:00–18:00"]], "link": "https://www.louvre.fr"}
  },
  "days": [
    {"date": "5.2", "weekday": "周六", "title": "卢浮宫", "notes": "07:30 早饭",
     "stops": [
       {"place": "hotel", "time": "", "end": "08:30", "mode": "subway", "leg": "08:30–08:50 地铁 7 号线"},
       {"place": "louvre", "time": "09:00", "end": "12:00", "leg": ""}
     ]}
  ],
  "backups": []
}
```

| 字段 | 说明 |
|---|---|
| `places` | 地点表。`days` 里用这里的 id 引用地点 |
| `kind` | `sight`、`food`、`hotel`、`transport`、`backup` |
| `lat` / `lng` | WGS-84 坐标，中国大陆也一样 |
| `approx` | 坐标是否只是大致位置 |
| `nameLocal`、`nameEn`、`nameZh`、`link` | 当地语言名称、英文名、中文名、官网，可以省略 |
| `time` / `end` | 到达和离开时间，24 小时制 |
| `stay` | 停留的分钟数，没写 `end` 时用，可以省略 |
| `leg` | 怎么去下一站。多段交通用「；」分开 |
| `mode` | 去下一站的主要交通方式：`walk`、`bike`、`subway`、`bus`、`tram`、`cable`、`train`、`hsr`、`car`、`boat`、`flight`，可以省略 |
| `note` | 这一站的备注，可以省略 |
| `cost`、`cur`、`ref` | 费用、货币代码、预订号，可以省略 |
| `meal` | 还没定地点的饭，写成没有 `place` 的一站：`breakfast`、`lunch` 或 `dinner` |
| `backups` | 备选地点的 id |

</details>

## 数据来源

- 地图：© [OpenStreetMap](https://www.openstreetmap.org/copyright) 贡献者，图块来自 [OpenStreetMap France](https://www.openstreetmap.fr)、[OpenFreeMap](https://openfreemap.org)（© [OpenMapTiles](https://www.openmaptiles.org/)）、Esri 和高德
- 地点搜索：[Nominatim](https://nominatim.org)、[Photon](https://photon.komoot.io)、[Transitous](https://transitous.org)、维基百科和 Wikidata
- 路线：[FOSSGIS](https://routing.openstreetmap.de/about.html) 的 OSRM 和 Valhalla；公共交通线路来自 [Transitous](https://transitous.org/sources/)，其中巴黎、伦敦、东京等 233 座城市的地铁、城铁和电车线路存在 `lib/metro/`，可以直接选线路和车站；175 个地区（中国大陆的城市，以及台北、京都、大阪、新加坡、曼谷、迪拜、罗马、墨西哥城等）的地铁和电车线路、京都的公交线路、14 个机场的航站楼小火车（也在 `lib/metro/`）整理自 © [OpenStreetMap](https://www.openstreetmap.org/copyright) 贡献者的数据，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供
- 天气：[Open-Meteo](https://open-meteo.com)（CC BY 4.0）
- 汇率：[ExchangeRate-API](https://www.exchangerate-api.com)

仓库里带了这些组件：[Leaflet](https://leafletjs.com)（BSD-2）、[MapLibre GL JS](https://maplibre.org)（BSD-3）和它的 Leaflet 插件（ISC）、[qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator)（MIT）、[jsQR](https://github.com/cozmo/jsQR)（Apache-2.0）、[pdf.js](https://mozilla.github.io/pdf.js/)（Apache-2.0）、[OpenCC](https://github.com/BYVoid/OpenCC) 的繁简字表（Apache-2.0），以及 Itinemap Sans（由 Barlow Semi Condensed 改制，见 `tools/font.py`） 字体（[SIL OFL 1.1](fonts/OFL.txt)）。

## 许可

路书自己的代码以 MIT 许可发布，见 [LICENSE](LICENSE)。以下内容不在此列，各按原来的许可使用：

- `lib/` 里的第三方组件和 `fonts/` 里的字体，许可见上一节
- 地图、地点、天气等外部数据，以及 `screenshots/` 截图里的地图

## 联系

发现问题或有建议，可以[提 issue](https://github.com/tantian2005/Itinemap/issues)，或写信到 [tantian0v0@gmail.com](mailto:tantian0v0@gmail.com)。
