"""Training course: loads content/course/, validates it, renders the course
pages and returns search documents. Called from build.py.

Layout:
  content/course/course.yml          levels and the planned chapter order
  content/course/chapters/<slug>.md  one chapter: lesson body plus quiz,
                                     scenario problems and drills in front matter

A chapter listed in course.yml without a file shows as "in development".
Everything (model answers included) ships in the static site so it works
offline. Learner progress is saved on the device by site/js/course.js.
"""
from __future__ import annotations

import random
import re
from pathlib import Path

CHAPTER_REQUIRED = ["title", "slug", "level", "summary", "objectives", "quiz", "scenarios", "sources", "reviewed"]
PASS_PCT = 80
LINK_RE = re.compile(r'href="(topic|chapter):([a-z0-9-]+(?:/[a-z0-9-]+)?)"')


def _err(cls, msg):
    raise cls(msg)


def load_course(content: Path, split_front_matter, load_yaml, BuildError) -> dict | None:
    cfg_path = content / "course" / "course.yml"
    if not cfg_path.exists():
        return None
    cfg = load_yaml(cfg_path)
    planned = {}
    for lv in cfg["levels"]:
        for i, ch in enumerate(lv["chapters"]):
            if ch["slug"] in planned:
                _err(BuildError, f"course.yml: chapter '{ch['slug']}' listed twice")
            planned[ch["slug"]] = {**ch, "level": lv["id"], "order": i}

    chapters = {}
    for path in sorted((content / "course" / "chapters").glob("*.md")):
        meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
        where = f"content/course/chapters/{path.name}"
        missing = [k for k in CHAPTER_REQUIRED if meta.get(k) in (None, "", [])]
        if missing:
            _err(BuildError, f"{where}: missing {', '.join(missing)}")
        slug = meta["slug"]
        if path.stem != slug:
            _err(BuildError, f"{where}: file name must match slug '{slug}'")
        if slug not in planned:
            _err(BuildError, f"{where}: add '{slug}' to content/course/course.yml")
        if planned[slug]["level"] != meta["level"]:
            _err(BuildError, f"{where}: level {meta['level']} does not match course.yml")
        for n, q in enumerate(meta["quiz"], 1):
            if not q.get("q") or not q.get("why") or not isinstance(q.get("choices"), list) or len(q["choices"]) < 2:
                _err(BuildError, f"{where}: quiz question {n} needs q, choices (2+) and why")
            if not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(q["choices"]):
                _err(BuildError, f"{where}: quiz question {n} answer must be a 0-based index into choices")
        for n, s in enumerate(meta["scenarios"], 1):
            for k in ("title", "setup", "ask", "model", "points"):
                if not s.get(k):
                    _err(BuildError, f"{where}: scenario {n} is missing {k}")
        for s in meta["sources"]:
            if not isinstance(s, dict) or not s.get("name") or not s.get("license"):
                _err(BuildError, f"{where}: every source needs a name and a license")
        meta["reviewed"] = str(meta["reviewed"])
        meta.setdefault("drills", [])
        meta.setdefault("read", [])
        meta.setdefault("minutes", 30)
        chapters[slug] = {**meta, "body": body, "source_path": where}
    return {"cfg": cfg, "planned": planned, "chapters": chapters}


def build_course(course, *, md_to_html, link_glossary, glossary, topic_urls, render, BuildError, plain_text):
    """Render course/ and course/<slug>/ pages. Returns search documents."""
    cfg, planned, chapters = course["cfg"], course["planned"], course["chapters"]
    chapter_urls = {s: f"course/{s}/" for s in chapters}

    def resolve(html_text: str, where: str) -> str:
        def repl(m):
            kind, key = m.group(1), m.group(2)
            if kind == "topic":
                target = (topic_urls.get(key) or {}).get("url")
            else:
                target = chapter_urls.get(key)
            if not target:
                if kind == "chapter" and key in planned:
                    return 'href="__ROOT__course/#ch-' + key + '"'
                _err(BuildError, f"{where}: link to unknown {kind} '{key}'")
            return f'href="__ROOT__{target}"'
        return LINK_RE.sub(repl, html_text)

    def md(text: str, where: str, terms: bool = False):
        h = md_to_html(loosen_lists(text))
        used = []
        if terms:
            h, used = link_glossary(h, glossary)
        return resolve(h, where), used

    order = []
    levels = []
    for lv in cfg["levels"]:
        items = []
        for ch in lv["chapters"]:
            built = ch["slug"] in chapters
            c = chapters.get(ch["slug"], {})
            items.append({**ch, "built": built, "url": chapter_urls.get(ch["slug"]),
                          "minutes": c.get("minutes"), "quiz_count": len(c.get("quiz", [])),
                          "scen_count": len(c.get("scenarios", []))})
            if built:
                order.append(ch["slug"])
        levels.append({**lv, "items": items})

    docs = []
    for slug in order:
        c = chapters[slug]
        where = c["source_path"]
        body_html, used = md(c["body"], where, terms=True)
        quiz = []
        for qi, q in enumerate(c["quiz"]):
            # Authors may put the right answer anywhere; the build shuffles choices with a
            # fixed seed so the order is stable between builds but not guessable.
            idx = list(range(len(q["choices"])))
            if not q.get("keep_order"):
                random.Random(f"{slug}:{qi}").shuffle(idx)
            quiz.append({"q": q["q"], "choices": [q["choices"][k] for k in idx],
                         "answer": idx.index(q["answer"]), "why": md(q["why"], where)[0]})
        scenarios = [{"title": s["title"], "setup": md(s["setup"], where)[0], "ask": md(s["ask"], where)[0],
                      "ask_text": plain_text(md_to_html(s["ask"])), "setup_text": plain_text(md_to_html(s["setup"])),
                      "model": md(s["model"], where)[0], "points": s["points"]} for s in c["scenarios"]]
        reads = []
        for key in c["read"]:
            key = str(key).removeprefix("topic:")
            if key not in topic_urls:
                _err(BuildError, f"{where}: read list links to unknown topic '{key}'")
            reads.append({"key": key, "url": topic_urls[key]["url"], "title": topic_urls[key]["title"]})
        i = order.index(slug)
        level = next(lv for lv in levels if lv["id"] == c["level"])
        ch = {**c, "url": chapter_urls[slug], "body_html": body_html, "quiz": quiz, "scenarios": scenarios,
              "reads": reads, "terms": {t: glossary[t] for t in used},
              "drills_html": [md(d, where)[0] for d in c["drills"]],
              "objectives": c["objectives"], "level_info": level,
              "number": planned[slug]["order"] + 1}
        prev_slug = order[i - 1] if i > 0 else None
        next_slug = order[i + 1] if i + 1 < len(order) else None
        render("chapter.html", ch["url"], c=ch, pass_pct=PASS_PCT,
               prev=chapters[prev_slug] if prev_slug else None,
               next=chapters[next_slug] if next_slug else None)
        docs.append({"type": "course", "title": c["title"], "url": ch["url"], "area": "course",
                     "areaName": f"Training course · {level['name']}", "state": "general",
                     "summary": c["summary"], "tags": "course training lesson quiz scenario",
                     "headings": " ".join(s["title"] for s in c["scenarios"]),
                     "text": plain_text(body_html)})

    total_planned = len(planned)
    render("course.html", "course/", levels=levels, built=len(order), planned=total_planned,
           pass_pct=PASS_PCT, intro_html=md(cfg.get("intro", ""), "content/course/course.yml")[0])
    return docs


LIST_ITEM = re.compile(r"^(\d+\.|[-*+]) ")


def loosen_lists(text: str) -> str:
    """Python-Markdown needs a blank line before a list; add one when a list
    starts right after a paragraph line, as people naturally write it."""
    out = []
    for line in text.split("\n"):
        prev = out[-1] if out else ""
        if LIST_ITEM.match(line) and prev.strip() and not LIST_ITEM.match(prev) and not prev.startswith((" ", "\t", "|")):
            out.append("")
        out.append(line)
    return "\n".join(out)


def topic_index(topics) -> dict:
    """topic key (slug or ia/slug) -> {url, title} for course links."""
    out = {}
    for t in topics:
        key = t["slug"] if t["state"] == "general" else f"{t['state']}/{t['slug']}"
        out[key] = {"url": t["url"], "title": t["title"]}
    return out
