# Iowa Ready

An offline-first, installable survival and preparedness encyclopedia for Iowa. It is a static site built by Python and published to GitHub Pages. After the first visit it works with no signal.

> Educational content only. Not a substitute for professional medical, legal or emergency guidance. Always follow official instructions during an emergency.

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

## Offline

- `sw.js` precaches the app shell and search index on install, then serves everything cache first.
- The Offline settings page reads `offline-manifest.json` (every file with size and hash) and downloads only what changed.
- Nothing personal is ever sent to a server or committed. Checklist ticks and preferences live in the browser.

## Licenses

Code: MIT (see `LICENSE`). Topic content credits its sources and their licenses on each page; CC BY-SA material stays under CC BY-SA. MiniSearch is MIT licensed (`site/vendor/`).
