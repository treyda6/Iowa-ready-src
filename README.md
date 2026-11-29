# Handcrank

An offline-first, installable preparedness field guide for everyone. Life runs on systems that work so well most of us have never had to know the basics. Handcrank keeps those basics on your phone, adapted to your state, and it works with no signal.

It was first built for Iowa, which is still the most complete state pack. It is a static site built by Python and published to GitHub Pages.

> Educational content only. Not a substitute for professional medical, legal or emergency guidance. Always follow official instructions during an emergency.

Internal storage names (`iowa-ready-personal`, `iowa-ready-manuals`, the `iowa-ready-backup` file format) and the repository names keep the old name on purpose, so data people already saved and backups they already made keep working.

## Publishing

This repo is private. Every push to `main` (plus the weekly Sunday refresh) builds the site and pushes only the built files to the public repo [treyda6/Iowa-ready](https://github.com/treyda6/Iowa-ready), which serves https://treyda6.github.io/Iowa-ready/ from its `main` branch. That branch is replaced with one commit on each publish, so no source or history is public.

The push uses a fine-grained token stored as the Actions secret `SITE_DEPLOY_TOKEN` (access to `Iowa-ready` only, Contents read and write). When it expires, publishing fails: create a new token the same way and update the secret.

## Build locally

```sh
pip install -r requirements.txt
python build/build.py           # writes dist/
python -m http.server -d dist   # open http://localhost:8000
```

## Layout

| Path | What |
| --- | --- |
| `content/general/<area>/<slug>.md` | Topics that apply anywhere |
| `content/states/<xx>/` | A state data pack (`state.yml` plus topics). Iowa is `ia`. |
| `content/regions.yml` | All 50 states plus DC, each in one of 12 regions, with each region's hazards, climate, snakes and wildlife |
| `content/areas.yml` | The 15 encyclopedia areas |
| `content/map_states.yml` | Map state packs: all 50 states and DC, default state, basemap zoom |
| `content/glossary.yml` | Tap-to-define terms |
| `build/build.py`, `build/templates/` | The build and page templates |
| `site/` | App shell: CSS, JS, service worker, icons, manifest |
| `scripts/make_brand.js` | Regenerates the logo assets (favicon, PWA and maskable icons, Apple touch icon, iOS splash screens) from one spec. Run `node scripts/make_brand.js` with Playwright installed. |

## My household profile

Tools > Household lets a person describe their home: city, suburb or rural, city water or a well, stove type, generator, solar, laying hens and feed on hand, a garden, and rain barrel storage. It is stored only on the device, as IRStore key `household` (`site/js/household.js`), so it is part of the encrypted backup and is cleared by Erase.

The profile turns into `when` tags (`hens`, `garden`, `rain`, `gas`, `electric`, `city`, `rural`, `well`, `generator`, `solar`):

- `content/household.yml` maps each tag to recommended guides, shown on the home page ("For your household") and on the Household tab. The build fails on an unknown tag or topic.
- An item in `content/readiness.yml` with `when: <tag>` shows, and counts toward the readiness score, only when the profile matches. Items without `when` always show.

## Pantry barcode scanning

Tools > Pantry > "Scan a barcode" opens the camera (`site/js/barcode.js`). Everything it uses is free:

- **Reading the code:** the browser's built-in `BarcodeDetector` where it exists (Chrome on Android). Elsewhere (iPhone, Firefox) it falls back to [ZXing](https://github.com/zxing-js/library) (Apache-2.0), vendored at `site/scan-lib/zxing.min.js`. It is not in the precached shell, so devices that never need it never download it; on a device without a built-in detector, opening the Pantry tab while online saves it, and "Download everything" saves it too. Typing the number under the bars always works.
- **Naming the item:** first codes this device has already seen (IRStore key `barcodes`, so it is in the encrypted backup and cleared by Erase), then [Open Food Facts](https://world.openfoodfacts.org) when online. Only the barcode number is sent. When there is no match, the name the person types is remembered for that code.
- Scanning something already in the pantry offers to add one more instead of a duplicate row. Pantry items keep their code in a `code` field.

To update ZXing, replace `zxing.min.js` with `umd/index.min.js` from the `@zxing/library` npm package and drop its `sourceMappingURL` line.

## Regions and state packs

Each person picks a home state on the "Your state" page (`region/`). It is stored on the device only, as `localStorage["ir-region"]` (a lowercase USPS code, default `ia`), and read through `window.IRRegion` in `site/js/region.js`. The map uses the same setting. Content resolves from most to least specific:

1. **State pack** (`content/states/<code>/`): local topics, contacts and data. Iowa is the only complete pack so far.
2. **Region guide** (`content/regions.yml`, rendered to `regions/<id>/`): the hazards to plan for, climate, venomous snakes and other wildlife.
3. **General topics** (`content/general/`): these apply anywhere.

A state without a pack gets its region guide and every general topic. When you add a pack under `content/states/<code>/`, it shows up for that state automatically. The build fails if a state is missing from a region, is listed in two regions, or names an unknown hazard.

## Writing a topic

Each topic is Markdown with front matter. The build fails if a required field is missing.

```yaml
---
title: Purifying water by boiling
slug: boil-water
area: water             # id from content/areas.yml
state: general          # or a state code such as ia
summary: One sentence shown in lists and search.
tags: [water, purification]
essential: true         # include in the print binder
level: basic            # basic | advanced
checklist:              # optional: before / during / after
  before: [...]
sources:
  - {name: "CDC: ...", url: https://..., license: Public domain (US government)}
reviewed: 2026-11-27
---
```

Link to another topic with `[text](topic:slug)` for a general topic or `[text](topic:ia/slug)` for a state topic. The build fails on a link to a topic that does not exist.

Callouts: wrap text in `:::tip` / `:::warning` / `:::danger` and `:::`.

## Training course

The course lives in `content/course/`. `course.yml` lists the levels and every planned chapter in order; a chapter listed there without a file shows as "in development". Each chapter is `content/course/chapters/<slug>.md`: the lesson is the Markdown body, and the front matter holds the exercises. `build/course.py` validates and renders it to `course/<slug>/`.

```yaml
---
title: Water fundamentals
slug: water-fundamentals      # must match the file name and course.yml
level: 1                      # must match the level in course.yml
minutes: 30
summary: One sentence.
objectives: [...]
read: [boil-water, ia/flood]  # encyclopedia topics to read alongside
quiz:
  - q: Question text
    choices: [right answer, wrong, wrong, wrong]
    answer: 0                 # 0-based; the build shuffles choices with a fixed seed
    why: Explanation shown after checking (Markdown)
    # keep_order: true        # for "all of the above" style questions
scenarios:
  - title: Short name
    setup: The situation (Markdown)
    ask: What the learner must decide (Markdown)
    model: The model answer (Markdown)
    points: [what a good answer covers, used for self-grading]
drills: [real-world practice, Markdown]
sources: [{name, url, license}]
reviewed: 2026-11-28
---
```

Links work as in topics, plus `[text](chapter:slug)` to another chapter. A chapter is complete when the learner scores 80% or more on the quiz and reveals and self-grades every scenario. Progress and written answers are stored only on the device (IndexedDB key `course`), so the encrypted backup includes them. "Copy for AI coach" copies the problem, the learner's answer and the grading points to the clipboard for pasting into any AI chat; the app itself never calls an AI or a server.

## Map data

Every state has its own map pack: a street basemap (Protomaps, from OpenStreetMap), points such as hospitals, water, fuel and shelters, power and rail lines, and county lines. The map page has a States picker: the home state is always shown and others can be added on top. The Offline page lists each state as a separate download with its size.

Map data is heavy, so it is not fetched on every push. The `data` job in `build.yml` runs on the Sunday schedule, or when you run the workflow by hand with "Re-download map data" ticked (optionally only for some states, such as `ia ne`). It downloads each state's OpenStreetMap extract from Geofabrik, filters it with osmium, cuts the basemap with `pmtiles extract`, and stores everything in the Actions cache. Every other build restores the newest cached copy. A state that fails keeps last week's files.

Size: GitHub Pages sites must stay under 1 GB and files under 100 MB. Street maps for most states stop at zoom 10 (highways, main roads, towns); the default state goes to zoom 12 (every street). `scripts/check_map_data.py` prints a size table on every build; if map data passes 900 MB it drops the largest optional street maps and warns. Raise `zoom` for a state in `content/map_states.yml` only when the report shows room.

## Offline

- `sw.js` precaches the app shell and search index on install, then serves everything cache first.
- The Offline settings page reads `offline-manifest.json` (every file with size and hash) and downloads only what changed.
- Nothing personal is ever sent to a server or committed. Checklist ticks and preferences live in the browser.

## Licenses

Code: MIT (see `LICENSE`). Topic content credits its sources and their licenses on each page; CC BY-SA material stays under CC BY-SA. MiniSearch is MIT licensed (`site/vendor/`).
