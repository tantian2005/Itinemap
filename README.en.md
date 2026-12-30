# Itinemap

[中文](README.md) | **English**

Itinemap is a free, open-source travel planner that runs in your browser. Give it a travel guide or a trip written by an AI, and it makes an itinerary map you can edit: where you go each day, when you get there and how, on a map and a timeline.

**Try it: <https://tantian2005.github.io/Itinemap/>**

You don't need an account. It works on phones and computers, in English and Chinese.

![A trip on a computer: the timeline for day 2 in Paris on the left, that day's route on the map on the right](screenshots/desktop-en.webp)

<p align="center">
  <img src="screenshots/phone-en.webp" width="300" alt="A trip on a phone: the map on top and the day's plan below">
  <img src="screenshots/on-trip-en.webp" width="300" alt="The On the trip screen on a phone: the next stop is the Louvre, in 8 minutes">
</p>

<p align="center"><sub>Planning and On the trip, on a phone. The trip shown is the built-in guide “Paris in 3 days”. Map © OpenStreetMap contributors, OpenMapTiles, OpenFreeMap.</sub></p>

## How to use it

1. On the **Import** page, press **Copy prompt** and send it to ChatGPT, Claude or another AI together with your travel guide.
2. Paste the reply back, or open the .json file the AI made, and press **Make map**.
3. Look through the problems it lists, fix the times and the order, then share the trip or take it with you.

If you have no guide, start a blank trip, search for places on the map and add them one by one.

To see a finished trip first, open one of the guides on the **Trips** page: Paris, Chengdu, Tokyo, Kyoto and Osaka, London, Switzerland, Japan or the USA, from 3 to 14 days.

## What it does

**Planning**

- Drag stops to reorder them or move them to another day. Changes can be undone.
- Get around on foot, by bike, public transport, train, car, boat or plane. Legs without times get an estimate.
- After an import, it checks for common mistakes, such as a place that is too far away, times that run backwards, or arriving after closing time. Some can be fixed with one click; the rest can be copied and sent back to the AI.
- Keep booking references, costs, tickets and a to-do list with the trip. Costs are added up by type and by day, and converted between currencies.
- See the weather for each day, and the usual temperatures and rainy days for each month.

**On the trip**

- See the next stop, when you should get there and what is left today, with directions one tap away.
- If you are running late, rearrange the rest of the day.
- Note what you spend, and show a saved ticket (image or PDF) at the door.
- Saved trips open without a connection, and trips with dates can have their map downloaded in advance.

**Sharing**

- Send a link. Whoever opens it can view the trip and save a copy.
- Export a long image, a replay video, a calendar file, Word, Excel or PDF.
- Send a trip to another device with a QR code or a 4-digit code.

In mainland China the Clear map comes from Amap, Streets and Offline from OpenStreetMap, and coordinates in Amap and Baidu place links are converted for you.

## Where your data is

Trips and tickets are kept only in your browser. There are no accounts, and we run no server. Clearing your browser data also deletes your trips, so back them up in **Settings** from time to time.

When you search for a place or load maps, routes and weather, your browser sends place names or coordinates to the [services listed below](#data-sources). When you send a trip to another device online, it is encrypted and passed through ppng.io. A share link contains the whole trip, so anyone who has the link can read it.

## Run it locally

It is a static page with all its code in `index.html` and no build step. Open the file directly, or start a local server:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000/>. To host it yourself, put the repository root on any static host.

After changing the code, run the checks (the tests need Node.js and Playwright):

```bash
python tools/lint.py
node tools/run_tests.mjs
```

## JSON format

You rarely need to write this by hand: the prompt on the Import page tells the AI how, and holds the full rules. Here is a small example:

<details>
<summary>Example and fields</summary>

```json
{
  "version": 1,
  "title": "Paris in 2 days",
  "dateRange": "5.1–5.2",
  "places": {
    "hotel": {"name": "Hôtel du Nord", "lat": 48.8721, "lng": 2.3426, "approx": true, "kind": "hotel", "desc": "", "facts": []},
    "louvre": {"name": "Louvre", "nameLocal": "Musée du Louvre", "lat": 48.8606, "lng": 2.3376, "approx": false,
               "kind": "sight", "desc": "Booking required", "facts": [["Hours", "09:00–18:00"]], "link": "https://www.louvre.fr"}
  },
  "days": [
    {"date": "5.2", "weekday": "Sat", "title": "Louvre", "notes": "Breakfast 07:30",
     "stops": [
       {"place": "hotel", "time": "", "end": "08:30", "mode": "subway", "leg": "08:30–08:50 Metro line 7"},
       {"place": "louvre", "time": "09:00", "end": "12:00", "leg": ""}
     ]}
  ],
  "backups": []
}
```

| Field | Meaning |
|---|---|
| `places` | the list of places; `days` refers to them by id |
| `kind` | `sight`, `food`, `hotel`, `transport` or `backup` |
| `lat` / `lng` | WGS-84 coordinates, also in mainland China |
| `approx` | whether the coordinates are only approximate |
| `nameLocal`, `nameEn`, `nameZh`, `link` | name in the local language, English name, Chinese name and website; optional |
| `time` / `end` | when you arrive and when you leave, in 24-hour time |
| `stay` | minutes spent there, used when `end` is missing; optional |
| `leg` | how to get to the next stop; separate several legs with `;` |
| `mode` | main way to the next stop: `walk`, `bike`, `subway`, `bus`, `tram`, `cable`, `train`, `hsr`, `car`, `boat` or `flight`; optional |
| `note` | a note for this stop; optional |
| `cost`, `cur`, `ref` | cost, currency code and booking reference; optional |
| `meal` | a meal with no place yet, written as a stop without `place`: `breakfast`, `lunch` or `dinner` |
| `backups` | ids of backup places |

</details>

## Data sources

- Maps: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, with tiles from [OpenStreetMap France](https://www.openstreetmap.fr), [OpenFreeMap](https://openfreemap.org) (© [OpenMapTiles](https://www.openmaptiles.org/)), Esri and Amap
- Place search: [Nominatim](https://nominatim.org), [Photon](https://photon.komoot.io), [Transitous](https://transitous.org), Wikipedia and Wikidata
- Routes: OSRM and Valhalla run by [FOSSGIS](https://routing.openstreetmap.de/about.html); public transport lines from [Transitous](https://transitous.org/sources/), with the metro, city train and tram lines of 233 cities such as Paris, London and Tokyo kept in `lib/metro/` so that lines and stations can be picked from a list; the metro and tram lines of 175 places (cities in mainland China, and Taipei, Kyoto, Singapore, Bangkok, Dubai, Rome, Mexico City and others), the bus lines of Kyoto and the terminal trains of 14 airports (also in `lib/metro/`) are made from data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors and available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
- Weather: [Open-Meteo](https://open-meteo.com) (CC BY 4.0)
- Exchange rates: [ExchangeRate-API](https://www.exchangerate-api.com)

The repository includes [Leaflet](https://leafletjs.com) (BSD-2), [MapLibre GL JS](https://maplibre.org) (BSD-3) and its Leaflet plugin (ISC), [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) (MIT), [jsQR](https://github.com/cozmo/jsQR) (Apache-2.0), [pdf.js](https://mozilla.github.io/pdf.js/) (Apache-2.0), the Traditional to Simplified character table of [OpenCC](https://github.com/BYVoid/OpenCC) (Apache-2.0) and the Itinemap Sans (Barlow Semi Condensed, adapted by `tools/font.py`) font ([SIL OFL 1.1](fonts/OFL.txt)).

## Licence

Itinemap's own code is released under the MIT licence, see [LICENSE](LICENSE). It does not cover the following, which keep their own licences:

- the third-party components in `lib/` and the font in `fonts/`, with licences listed in the section above
- maps, places, weather and other outside data, including the maps shown in `screenshots/`

## Contact

If you find a problem or have a suggestion, [open an issue](https://github.com/tantian2005/Itinemap/issues) or write to [tantian0v0@gmail.com](mailto:tantian0v0@gmail.com).
