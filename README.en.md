# Itinera 路书

[中文](README.md) | **English**

Turn a travel guide into an itinerary map you can edit: day-by-day timeline, transport, drag to reorder, share as an image.

**Use it online: <https://tantian2005.github.io/Itinera/>**

There are no accounts and no server. Your trips are kept in your own browser, and your guide is never uploaded.

## How it works

1. On the start page, press **Copy prompt** and send the prompt to ChatGPT, Claude or another AI together with your travel guide.
2. Paste the AI's reply, upload the .json file it made, or drop the file on the page.
3. Fix what the checks at the top point out, edit and reorder as you like, then share an image or back up the JSON.

To see what it looks like first, open one of the official guides in Gallery: Paris in 3 days, Chengdu in 5, Switzerland in 7, Japan in 14 or the USA in 14. Each one flies in and out of the same airport.

## Features

**Import**
- Text outside the code block is ignored.
- Small format errors are fixed, such as comments, single quotes, missing commas and output that was cut off. The page tells you what it fixed.
- Field names are matched loosely: case is ignored, and common aliases are accepted, such as `latitude` or `coords`.
- Coordinates can be written in degrees, for example `51.5089° N`.
- Places without coordinates are looked up by name and marked approximate; only those that cannot be found are reported.
- AIs often write the departure time as the arrival time. Arrival and departure times are worked out from the times in the transport notes around each stop.

**Checks**
After import, the side panel lists the mistakes AIs often make:
- a stop that is far from the stops before and after it
- a day that does not start or end at the place you stay
- the same journey written twice
- transport written into the notes, where the map cannot show it

Some of these can be fixed with one click. For the rest, **Copy notes for the AI** writes a message you can send back to the AI.

**Map**
- Curved routes, with dashed lines for long trips and flights and arrows showing the direction.
- Three base maps: Clear (default, OpenStreetMap France, with plenty of street and shop detail up close), Streets (Esri) and Satellite. A scale bar, and place names next to markers when you zoom in.
- Sights and food are numbered 1, 2, 3… in each day's order; stays show a bed and transport a ring. The numbers in the list and on the map match.
- A search box on the map finds places by their Chinese, English or local name, and also accepts coordinates or a link from Google Maps, Amap or Baidu Maps.
- From a place, open Google Maps by its Chinese, English or local name, or get directions there.
- Mainland China uses WGS-84 coordinates throughout. Links from Amap, Baidu or Google's China map are converted from GCJ-02 or BD-09, and places in China can be opened in Amap.
- Right-click the map (long-press on a phone) to add a place right there.

**Timeline**
- Each stop shows when you arrive and leave.
- Between stops, the transport is shown with an icon for each leg and its times.
- Transport can be walk, bike, metro, bus, tram, train, car, boat or flight, chosen by hand. Otherwise it is read from the text, or the speed tells walking, a vehicle or a flight.
- Legs without times get an estimated travel time, and each leg links to its directions (Amap in mainland China).
- Each stop has its own note, so the same place visited twice can have different notes.
- During the trip, the itinerary opens on today; stops already passed fade, and a red line marks the time now, with directions to the next stop.
- A day with a date within the next 16 days shows the local forecast in its header: the weather, high and low, and chance of rain (Open-Meteo; nothing when offline). A trip with no dates, such as an official guide, shows each day's weather as if it started today.
- The All view starts with **Weather**: the next 16 days around the trip, each month's average high, low and rainy days over the last three years, and the best months to go (highs around 18–26°, little rain).
- The All view starts with **Before you go**: your own to-do items to tick off, plus every stop that needs booking (its details, description or note mention booking, reservations, timed tickets and so on) but has no booking ref yet; one tap goes to fill it in. When the trip has costs, **Costs** totals them by stay, transport, sights, food and day.
- Each visit can hold a booking reference and a cost; days and the whole trip are totalled per currency, and a visit on a place's closing day is flagged.
- Day, multi-day and weekly transit passes: add one with the ticket button while editing a day, with its price, how many days it covers and what it covers (metro, bus, tram and train by default, boat optional). Train (RER, S-Bahn, regional) and high-speed (TGV, ICE, Eurostar, Shinkansen) are separate modes, and high-speed is always paid separately. Rides on the pass have their fares are struck through and the totals count only the pass. While editing, the ticket beside a fare switches one ride on or off the pass. 24, 48 and 72-hour passes run from their start time (or the first ride), and a pass stops once you fly.
- The Share menu makes a share link, copies the trip as text (for a chat or a note), makes an image, exports to your calendar (.ics), to Word (.docx) or Excel (.xlsx), or prints or saves a PDF; Backup is only for JSON.
- A share link carries the whole trip, compressed, after the `#`, and never goes through a server. Whoever opens it gets the trip in their own My trips, once. Pasting the link into the import box works too.

**Editing**
- Everything is edited in place, with no pop-ups. Opening a stop shows that visit, where you can change its times and note or move it to another day.
- Drag the handles to reorder stops, also from one day to another.
- Each day ends with **Add a place**, grouped as stay, sights and food, plus a new place. A new stop goes before the day's return to the stay.
- Toolbar: Undo, Redo, Add, Move, Connect, Share, Backup. **Connect**: pick a day, then click places on the map in order to add them to it.
- While editing a day, **Insert a day after this one** offers a blank day or a copy of this one.
- While editing a day, **Shortest order** keeps the first and last stops (the stay, a station, the airport) and puts the ones between in the order that travels least. Times stay in their slots, and it can be undone.
- The search box lists the trip's own places first, by any of their names or their description; one tap opens them.
- A place opens with directions and map buttons on top, and during the trip whether it is open now (from its hours and closing days); opened from a day, **Previous** and **Next** step through its stops.
- The location button shows where you are and how far the nearest stop is; a place shows its distance from you.
- Keyboard on a computer: ← → change day, / search, F show all, L location, A add on the map, ? all shortcuts. On a phone, swipe the list sideways to change day.

**Sharing**
- **Share image** makes one long image with the map on top and the timeline below.
- On a phone you can send it straight from the share sheet; on a computer it saves as a PNG.

**Other**
- The start page has two tabs, Import and Gallery. Gallery shows your trips and the official guides, each card with a small map of its route. On a phone the tabs sit in a bottom bar, and you can swipe between them.
- **Transfer** backs up all your trips to one file (on a phone you can send it straight to another device), and opening that file on the other device restores them all.
- Deleting a trip asks first.
- Chinese and English; the appearance follows the system, or stays light or dark (top right of the start page).
- With two or more trips, a box next to My trips finds one by title, dates or place name.
- My trips are grouped by year. A trip whose dates have no year shows "+ Year" on its card, and the trip title menu can set it too; the countdown, weather and dates across New Year (such as 12.31 to 1.6) then use that year.
- A dated trip's card says how many days until it starts, or which day of it you are on; trips under way come first.
- On a computer you can drag the edge of the side panel to change its width.
- On a phone the map fills the screen and the itinerary sits in a bottom sheet you can drag.
- It can be installed on a phone or computer. Saved trips open without a connection, but the base map and place search need one.

## Run it locally

It is a static page with everything in `index.html`, and no build step:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000/>. Leaflet and the fonts are in the repository; only the base map and place search need a connection. Open <http://localhost:8000/tests.html> to run the regression tests; from the command line use `node tools/run_tests.mjs` (needs Playwright) and `python tools/lint.py`, which GitHub Actions also runs on every push.

You can also open `index.html` directly. If the base map does not load, the page switches to Esri's street map.

## Deploy

Publish the repository root on any static host. This project uses GitHub Pages from the root of the `main` branch.

## JSON format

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
| `kind` | `sight`, `food`, `hotel`, `transport` or `backup` |
| `approx` | whether the coordinates are only approximate |
| `time` / `end` | when you arrive and when you leave |
| `leg` | how to get to the next stop; separate several legs with `;` and start each with its times |
| `mode` | main way to the next stop: `walk`, `bike`, `subway`, `bus`, `tram`, `train`, `car`, `boat` or `flight`; optional |
| `note` | a note for this stop; optional |
| `meal` | A meal whose place is not decided yet: a stop in `stops` without `place`, e.g. `{"meal":"lunch","time":"12:00","end":"13:00","note":"nearby"}`; `meal` is `breakfast`, `lunch` or `dinner`. Not on the map or in the distances, drags like a stop, and becomes a normal stop once a place is picked |
| `nameLocal`, `nameEn`, `nameZh`, `link` | name in the local language (or address), English name, Chinese name, and website; optional |

## Data sources

- Maps: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, tiles by [OpenStreetMap France](https://www.openstreetmap.fr); Streets is Esri World Street Map; satellite images from Esri World Imagery
- Place search: [Photon](https://photon.komoot.io) and Nominatim (OpenStreetMap data)
- Weather: [Open-Meteo](https://open-meteo.com) (CC BY 4.0)
- Exchange rates: [ExchangeRate-API](https://www.exchangerate-api.com) (open.er-api.com, for converting cost totals)
- Map library: [Leaflet](https://leafletjs.com) 1.9.4 (BSD-2, in `lib/`)
- QR codes: made with [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) 2.0.4 (MIT) and read with [jsQR](https://github.com/cozmo/jsQR) 1.4.0 (Apache-2.0), both in `lib/` and loaded only when used
- PDF tickets: [pdf.js](https://mozilla.github.io/pdf.js/) 5.4.530, legacy build (Apache-2.0), in `lib/`, loaded the first time a PDF is shown; `lib/pdf-5.4.530/` holds its CJK character maps and JPEG 2000 decoder, fetched when needed
- Walking and driving routes: OSRM foot and car routing run by [FOSSGIS](https://routing.openstreetmap.de/about.html) (OpenStreetMap data, at most one request a second)
- Walking reach (Nearby): isochrones from [Valhalla](https://valhalla1.openstreetmap.de/) run by FOSSGIS (same terms)
- Font: Barlow Condensed (SIL OFL 1.1, in `fonts/`; licence in `fonts/OFL.txt`)

## Contact

[tantian0v0@gmail.com](mailto:tantian0v0@gmail.com)
