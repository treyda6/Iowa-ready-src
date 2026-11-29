#!/usr/bin/env python3
"""Build the Handcrank static site.

Reads Markdown topics from content/, renders them with Jinja templates,
writes the search documents, the offline manifest and a versioned
service worker into dist/. Run:  python build/build.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

import course as course_mod

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"
TEMPLATES = Path(__file__).resolve().parent / "templates"
DIST = ROOT / os.environ.get("DIST_DIR", "dist")

APP_NAME = "Handcrank"
LEVELS = {"basic", "advanced"}
REQUIRED = ["title", "slug", "area", "state", "summary", "sources", "reviewed"]
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class BuildError(Exception):
    pass


# ---------------------------------------------------------------- loading
def load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def split_front_matter(text: str, path: Path) -> tuple[dict, str]:
    if not text.startswith("---"):
        raise BuildError(f"{path}: missing front matter")
    parts = text.split("\n---", 1)
    if len(parts) != 2:
        raise BuildError(f"{path}: front matter is not closed with ---")
    meta = yaml.safe_load(parts[0][3:]) or {}
    body = parts[1].lstrip("-").lstrip("\n")
    return meta, body


def validate(meta: dict, path: Path, areas: dict, states: dict) -> None:
    missing = [k for k in REQUIRED if not meta.get(k)]
    if missing:
        raise BuildError(f"{path}: missing {', '.join(missing)}")
    if not SLUG_RE.match(str(meta["slug"])):
        raise BuildError(f"{path}: slug must be lowercase-with-dashes")
    if meta["area"] not in areas:
        raise BuildError(f"{path}: unknown area '{meta['area']}'")
    if meta["state"] != "general" and meta["state"] not in states:
        raise BuildError(f"{path}: unknown state '{meta['state']}'")
    if meta.get("level", "basic") not in LEVELS:
        raise BuildError(f"{path}: level must be basic or advanced")
    for s in meta["sources"]:
        if not isinstance(s, dict) or not s.get("name") or not s.get("license"):
            raise BuildError(f"{path}: every source needs a name and a license")
    cl = meta.get("checklist")
    if cl is not None:
        if not isinstance(cl, dict) or set(cl) - {"before", "during", "after"}:
            raise BuildError(f"{path}: checklist keys are before, during, after")


HOUSEHOLD_WHEN = {"hens", "garden", "rain", "gas", "electric", "city", "rural", "well", "generator", "solar"}


def load_household(path: Path, topics: list) -> list:
    """Household profile rules, with each topic resolved to its title, summary and URL."""
    by_key = {(t["slug"] if t["state"] == "general" else f"{t['state']}/{t['slug']}"): t for t in topics}
    rules = []
    for r in load_yaml(path):
        if r.get("when") not in HOUSEHOLD_WHEN:
            raise BuildError(f"{path}: unknown when '{r.get('when')}'")
        out = []
        for key in r["topics"]:
            if key not in by_key:
                raise BuildError(f"{path}: unknown topic '{key}'")
            t = by_key[key]
            out.append({"key": key, "title": t["title"], "summary": t["summary"], "url": t["url"]})
        rules.append({"when": r["when"], "label": r["label"], "topics": out})
    return rules


# ---------------------------------------------------------------- rendering
CALLOUT_RE = re.compile(r"^:::(tip|warning|danger|note)\s*\n(.*?)\n:::\s*$", re.S | re.M)
CALLOUT_LABEL = {"tip": "TIP", "warning": "WARNING", "danger": "DANGER", "note": "NOTE"}


def md_to_html(text: str) -> str:
    md = markdown.Markdown(extensions=["tables", "sane_lists", "toc", "attr_list"],
                           extension_configs={"toc": {"permalink": False}})

    def callout(m):
        kind, inner = m.group(1), m.group(2)
        inner_html = markdown.markdown(inner, extensions=["sane_lists"])
        return (f'\n<aside class="callout callout-{kind}" role="note">'
                f'<span class="callout-label">{CALLOUT_LABEL[kind]}</span>{inner_html}</aside>\n')

    text = CALLOUT_RE.sub(callout, text)
    return md.convert(text)


SKIP_TAGS = {"a", "code", "pre", "h1", "h2", "h3", "h4", "button", "script", "style"}
TAG_RE = re.compile(r"(<[^>]+>)")


def link_glossary(body_html: str, glossary: dict[str, str]) -> tuple[str, list[str]]:
    """Wrap the first use of each glossary term in a tap-to-define button."""
    if not glossary:
        return body_html, []
    terms = sorted(glossary, key=len, reverse=True)
    pattern = re.compile(r"\b(" + "|".join(re.escape(t) for t in terms) + r")\b", re.I)
    lookup = {t.lower(): t for t in terms}
    used: list[str] = []
    stack: list[str] = []
    out = []
    for part in TAG_RE.split(body_html):
        if part.startswith("<"):
            m = re.match(r"<\s*(/)?\s*([a-zA-Z0-9]+)", part)
            if m and not part.endswith("/>"):
                name = m.group(2).lower()
                if m.group(1):
                    if name in stack:
                        while stack and stack.pop() != name:
                            pass
                elif name in SKIP_TAGS:
                    stack.append(name)
            out.append(part)
            continue
        if stack or not part.strip():
            out.append(part)
            continue

        def repl(m):
            key = lookup[m.group(1).lower()]
            # Acronyms (AED, SAME, FRS) match only in capitals, so "same" stays plain.
            if key in used or (key.isupper() and m.group(0) != key):
                return m.group(0)
            used.append(key)
            return (f'<button type="button" class="term" data-term="{html.escape(key)}">'
                    f'{m.group(0)}</button>')

        out.append(pattern.sub(repl, part))
    return "".join(out), used


TOPIC_LINK_RE = re.compile(r'href="topic:([a-z0-9-]+(?:/[a-z0-9-]+)?)"')


def resolve_topic_links(topics: list[dict]) -> None:
    """Turn href="topic:slug" (general) or href="topic:ia/slug" (state) into
    links with a __ROOT__ placeholder (filled per page by the template), and
    fail the build on a link to a missing topic."""
    by_key = {}
    for t in topics:
        key = t["slug"] if t["state"] == "general" else f"{t['state']}/{t['slug']}"
        by_key[key] = t["url"]
    for t in topics:
        def repl(m, t=t):
            target = by_key.get(m.group(1))
            if not target:
                raise BuildError(f"{t['source_path']}: link to unknown topic '{m.group(1)}'")
            return f'href="__ROOT__{target}"'

        t["body_html"] = TOPIC_LINK_RE.sub(repl, t["body_html"])
        t["raw_html"] = TOPIC_LINK_RE.sub(repl, t["raw_html"])


def plain_text(body_html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", body_html)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def headings(body_html: str) -> list[str]:
    return [plain_text(h) for h in re.findall(r"<h[23][^>]*>(.*?)</h[23]>", body_html, re.S)]


# ---------------------------------------------------------------- helpers
def rel_root(url: str) -> str:
    """Relative path from a page URL (like 't/x/') back to the site root."""
    depth = url.strip("/").count("/") + 1 if url.strip("/") else 0
    return "../" * depth or "./"


def topic_url(meta: dict) -> str:
    if meta["state"] == "general":
        return f"t/{meta['slug']}/"
    return f"states/{meta['state']}/t/{meta['slug']}/"


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


# ---------------------------------------------------------------- main build
def load_library(path: Path) -> dict:
    """Free library list (content/library.yml): validated so a typo fails the build."""
    lib = load_yaml(path) or {}
    need = {"shelf": ("title", "ia", "about"), "links": ("title", "url", "license", "about"),
            "archives": ("name", "file", "size", "q"), "others": ("name", "what", "url"),
            "not_free": ("name", "instead")}
    for section, fields in need.items():
        groups = lib.get(section) or []
        if not groups:
            raise BuildError(f"{path.name}: '{section}' is missing or empty")
        items = [i for g in groups for i in g["items"]] if section in ("shelf", "archives") else groups
        for i, it in enumerate(items):
            for f in fields:
                if not it.get(f):
                    raise BuildError(f"{path.name}: {section} item {i + 1} ({it.get('title') or it.get('name')}) needs '{f}'")
    for key in ("apps", "browser", "library", "files"):
        if not (lib.get("kiwix") or {}).get(key):
            raise BuildError(f"{path.name}: kiwix.{key} is missing")
    return lib


def load_regions(path: Path, states: dict) -> dict:
    """content/regions.yml: every state in exactly one region, hazards from the table."""
    data = load_yaml(path)
    names, hazards = data["states"], data["hazards"]
    seen: dict[str, str] = {}
    for r in data["regions"]:
        for f in ("id", "name", "states", "climate", "hazards", "snakes", "wildlife"):
            if not r.get(f):
                raise BuildError(f"{path.name}: region '{r.get('id')}' needs '{f}'")
        for code in r["states"]:
            if code not in names:
                raise BuildError(f"{path.name}: region '{r['id']}' lists unknown state '{code}'")
            if code in seen:
                raise BuildError(f"{path.name}: state '{code}' is in both '{seen[code]}' and '{r['id']}'")
            seen[code] = r["id"]
        for h in r["hazards"]:
            if h["id"] not in hazards:
                raise BuildError(f"{path.name}: region '{r['id']}' uses unknown hazard '{h['id']}'")
            h.update(hazards[h["id"]])
        r["state_names"] = [(c, names[c]) for c in sorted(r["states"], key=lambda c: names[c])]
    missing = sorted(set(names) - set(seen))
    if missing:
        raise BuildError(f"{path.name}: states with no region: {', '.join(missing)}")
    for code in states:
        if code not in names:
            raise BuildError(f"{path.name}: state pack '{code}' is not in the states list")
    return {"names": names, "regions": data["regions"], "region_of": seen}


def build() -> dict:
    areas_list = load_yaml(CONTENT / "areas.yml")
    areas = {a["id"]: a for a in areas_list}
    glossary = load_yaml(CONTENT / "glossary.yml") or {}
    states = {}
    for p in sorted((CONTENT / "states").glob("*/state.yml")):
        s = load_yaml(p)
        states[s["code"]] = s
    regions = load_regions(CONTENT / "regions.yml", states)

    topics = []
    seen_urls = {}
    for path in sorted(CONTENT.rglob("*.md")):
        if path.is_relative_to(CONTENT / "course"):
            continue  # training course chapters are built by build/course.py
        meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
        validate(meta, path, areas, states)
        meta.setdefault("level", "basic")
        meta["tags"] = [str(x) for x in meta.get("tags") or []]
        meta.setdefault("essential", False)
        meta["reviewed"] = str(meta["reviewed"])
        url = topic_url(meta)
        if url in seen_urls:
            raise BuildError(f"{path}: slug clashes with {seen_urls[url]}")
        seen_urls[url] = path
        body_html = md_to_html(body)
        linked_html, used_terms = link_glossary(body_html, glossary)
        topics.append({**meta, "url": url, "body_html": linked_html, "raw_html": body_html,
                       "terms": {t: glossary[t] for t in used_terms},
                       "source_path": str(path.relative_to(ROOT))})

    topics.sort(key=lambda t: (t["area"], t["title"].lower()))
    resolve_topic_links(topics)

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SITE, DIST, ignore=shutil.ignore_patterns("sw.js"))
    map_states = build_map_states(DIST)

    built_at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    env = Environment(loader=FileSystemLoader(TEMPLATES),
                      autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["slug"] = slugify
    common = {"app_name": APP_NAME, "areas": areas_list, "states": states,
              "built_at": built_at.isoformat(), "built_date": built_at.strftime("%Y-%m-%d %H:%M UTC")}

    pages: list[str] = []

    def render(template: str, url: str, **ctx):
        out = DIST / url / "index.html" if url else DIST / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        page = env.get_template(template).render(**common, **ctx, root=rel_root(url), url=url)
        out.write_text(page, encoding="utf-8")
        pages.append(url)

    by_area = {a: [t for t in topics if t["area"] == a] for a in areas}
    topic_keys = {(t["slug"] if t["state"] == "general" else f"{t['state']}/{t['slug']}"): t["url"] for t in topics}
    household = load_household(CONTENT / "household.yml", topics)

    render("home.html", "", by_area=by_area, topic_count=len(topics), household=household,
           state_topics={c: [t for t in topics if t["state"] == c] for c in states})
    for a in areas_list:
        render("area.html", f"a/{a['id']}/", area=a, topics=by_area[a["id"]])
    for t in topics:
        area = areas[t["area"]]
        state = states.get(t["state"])
        render("topic.html", t["url"], t=t, area=area, state=state)
    for code, s in states.items():
        st = [t for t in topics if t["state"] == code]
        render("state.html", f"states/{code}/", state=s,
               groups=[(areas[a], [t for t in st if t["area"] == a]) for a in areas if any(t["area"] == a for t in st)])
    general_urls = {t["slug"]: t["url"] for t in topics if t["state"] == "general"}
    for h in [h for r in regions["regions"] for h in r["hazards"]]:
        if h.get("topic"):
            if h["topic"] not in general_urls:
                raise BuildError(f"content/regions.yml: hazard '{h['id']}' links to unknown topic '{h['topic']}'")
            h["url"] = general_urls[h["topic"]]
    for r in regions["regions"]:
        render("region.html", f"regions/{r['id']}/", region=r,
               packs=[(c, states[c]) for c in r["states"] if c in states])
    render("region_pick.html", "region/", regions=regions["regions"])
    write_json(DIST / "regions.json", {
        "states": {c: {"name": n, "region": regions["region_of"][c], "pack": c in states,
                       **({"blurb": states[c].get("blurb", "")} if c in states else {})}
                   for c, n in regions["names"].items()},
        "regions": {r["id"]: r["name"] for r in regions["regions"]},
        # Region guide content, so any page can show "where you live" blocks (site/js/region-blocks.js).
        "guides": {r["id"]: {"climate": r["climate"], "snakes": r["snakes"], "wildlife": r["wildlife"],
                             "hazards": [{k: h[k] for k in ("name", "first", "where", "url") if h.get(k)}
                                         for h in r["hazards"]]}
                   for r in regions["regions"]}})
    render("search.html", "search/")
    render("glossary.html", "glossary/", glossary=sorted(glossary.items(), key=lambda kv: kv[0].lower()))
    essentials = [t for t in topics if t["essential"]]
    render("binder.html", "print/binder/", topics=essentials, areas_by_id=areas)
    render("offline.html", "offline/")
    render("about.html", "about/", topics=topics)
    render("map.html", "map/", map_states=map_states)
    readiness = load_yaml(CONTENT / "readiness.yml")
    for g in readiness:
        for it in g["items"]:
            if it.get("when") and it["when"] not in HOUSEHOLD_WHEN:
                raise BuildError(f"content/readiness.yml: {it['id']} has unknown when '{it['when']}'")
            if it.get("link"):
                key = it["link"].removeprefix("topic:")
                if key not in topic_keys:
                    raise BuildError(f"content/readiness.yml: link to unknown topic '{key}'")
                it["url"] = topic_keys[key]
    render("tools.html", "tools/", readiness=readiness, household=household)
    library = load_library(CONTENT / "library.yml")
    render("manuals.html", "manuals/", shelf=library["shelf"])
    render("library.html", "library/", library=library)
    render("vehicles.html", "vehicles/")
    render("status.html", "status/", map_state="ia")

    # ---- training course (content/course/, logic in build/course.py)
    course = course_mod.load_course(CONTENT, split_front_matter, load_yaml, BuildError)
    course_docs = []
    if course:
        course_docs = course_mod.build_course(
            course, md_to_html=md_to_html, link_glossary=link_glossary, glossary=glossary,
            topic_urls=course_mod.topic_index(topics), render=render, BuildError=BuildError,
            plain_text=plain_text)

    # ---- search documents (MiniSearch indexes these in the browser)
    docs = []
    for i, t in enumerate(topics):
        docs.append({"id": i, "type": "topic", "title": t["title"], "url": t["url"],
                     "area": t["area"], "areaName": areas[t["area"]]["name"], "state": t["state"],
                     "summary": t["summary"], "tags": " ".join(t["tags"]),
                     "headings": " ".join(headings(t["raw_html"])),
                     "text": plain_text(t["raw_html"])})
    for j, (term, definition) in enumerate(sorted(glossary.items())):
        docs.append({"id": len(topics) + j, "type": "term", "title": term, "url": "glossary/#" + slugify(term),
                     "area": "glossary", "areaName": "Glossary", "state": "general",
                     "summary": definition, "tags": "", "headings": "", "text": definition})
    for d in course_docs:
        docs.append({"id": len(docs), **d})
    write_json(DIST / "search-index.json", {"built": common["built_at"], "docs": docs})
    write_json(DIST / "glossary.json", glossary)

    # ---- offline manifest: every file with size and hash, grouped in packs
    files = []
    for p in sorted(DIST.rglob("*")):
        if p.is_file():
            rel = p.relative_to(DIST).as_posix()
            files.append((rel, p.stat().st_size, file_hash(p)))

    state_names = {s["code"]: s["name"] for s in map_states["states"]}

    def pack_of(rel: str) -> str:
        if rel.startswith(("css/", "js/", "vendor/", "icons/")) or rel in SHELL_FILES:
            return "core"
        m = re.match(r"maps/([a-z]{2})-", rel)
        if m and m.group(1) in state_names:
            return "map-" + m.group(1)  # one downloadable pack per state
        if rel.startswith(("maps/", "maps-lib/")):
            return "maps"
        return "content"

    packs: dict[str, dict] = {}
    for rel, size, h in files:
        url = rel[:-len("index.html")] if rel.endswith("index.html") else rel
        pk = packs.setdefault(pack_of(rel), {"bytes": 0, "files": []})
        if pack_of(rel).startswith("map-"):
            pk["state"] = pack_of(rel)[4:]
            pk["label"] = state_names[pk["state"]]
        pk["bytes"] += size
        pk["files"].append({"url": url or "./", "bytes": size, "hash": h})

    version = hashlib.sha256("".join(h for _, _, h in files).encode()).hexdigest()[:12]
    manifest = {"version": version, "built": common["built_at"],
                "totalBytes": sum(p["bytes"] for p in packs.values()), "defaultState": map_states["default"],
                "packs": packs}
    write_json(DIST / "offline-manifest.json", manifest)

    # ---- versioned service worker with the shell list baked in
    shell = sorted({f["url"] for f in packs["core"]["files"]} | {"./", "offline/", "search/",
                                                                  "search-index.json", "glossary.json",
                                                                  "regions.json", "region/"}
                   | {f["url"] for f in packs.get("maps", {}).get("files", []) if f["url"] == "maps/states.json"}
                   # County lists are small and the Status page needs the home state's, whatever it is
                   | {f["url"] for p, pk in packs.items() if p.startswith("map-")
                      for f in pk["files"] if f["url"].endswith("-counties.json")})
    sw = (SITE / "sw.js").read_text(encoding="utf-8")
    sw = sw.replace("__VERSION__", version).replace("__SHELL__", json.dumps(shell))
    (DIST / "sw.js").write_text(sw, encoding="utf-8")
    (DIST / ".nojekyll").write_text("")

    return {"topics": len(topics), "pages": len(pages), "version": version,
            "bytes": manifest["totalBytes"]}


SHELL_FILES = {"manifest.webmanifest", "favicon.svg"}


def bbox_of(counties: list[dict]) -> list[float]:
    """Rough state box from county centers, for data fetched before boxes were stored."""
    xs = [c["center"][0] for c in counties]
    ys = [c["center"][1] for c in counties]
    return [min(xs) - 0.4, min(ys) - 0.4, max(xs) + 0.4, max(ys) + 0.4]


def build_map_states(dist: Path) -> dict:
    """Copy data/maps into dist/maps and write maps/states.json: every state in
    content/map_states.yml with what its pack holds and how big it is. The map page and
    the Offline page read it to offer one pack per state."""
    config = load_yaml(CONTENT / "map_states.yml")
    data = ROOT / "data" / "maps"
    out = {"default": config["default"], "states": []}
    if data.exists():
        shutil.copytree(data, dist / "maps", ignore=shutil.ignore_patterns("*.tmp"))
    else:
        (dist / "maps").mkdir(parents=True, exist_ok=True)
    for code, s in sorted(config["states"].items(), key=lambda kv: kv[1]["name"]):
        has = lambda suffix: (data / f"{code}-{suffix}").exists()
        entry = {"code": code, "name": s["name"], "available": has("counties.json")}
        if entry["available"]:
            counties = json.loads((data / f"{code}-counties.json").read_text())
            meta = json.loads((data / f"{code}-basemap.json").read_text()) if has("basemap.json") else {}
            poi_date = None
            if has("poi.json"):
                poi_date = json.loads((data / f"{code}-poi.json").read_text()).get("fetched")
            entry.update({
                "bbox": counties.get("bbox") or bbox_of(counties["counties"]),
                "bytes": sum(f.stat().st_size for f in data.glob(f"{code}-*")),
                "basemap": has("basemap.pmtiles"), "zoom": meta.get("maxzoom"),
                "poi": has("poi.json"), "lines": has("lines.geojson"), "counties": has("counties.geojson"),
                "fetched": poi_date or meta.get("fetched") or counties.get("fetched"),
            })
        out["states"].append(entry)
    out["outline"] = (data / "us-states.geojson").exists()
    write_json(dist / "maps" / "states.json", out)
    return out


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    try:
        r = build()
    except BuildError as e:
        print(f"BUILD FAILED: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"Built {r['topics']} topics, {r['pages']} pages, version {r['version']}, "
          f"{r['bytes'] / 1024:.0f} KB total -> {DIST}")
