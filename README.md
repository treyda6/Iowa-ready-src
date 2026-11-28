# Iowa Ready

An offline-first, installable survival and preparedness encyclopedia for Iowa. It is a static site built by Python and published to GitHub Pages. After the first visit it works with no signal.

> Educational content only. Not a substitute for professional medical, legal or emergency guidance. Always follow official instructions during an emergency.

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
| `content/areas.yml` | The 15 encyclopedia areas |
| `content/map_states.yml` | Map state packs: all 50 states and DC, default state, basemap zoom |
| `content/glossary.yml` | Tap-to-define terms |
| `build/build.py`, `build/templates/` | The build and page templates |
| `site/` | App shell: CSS, JS, service worker, icons, manifest |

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
