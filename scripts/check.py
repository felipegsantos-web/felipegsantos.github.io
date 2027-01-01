#!/usr/bin/env python3
"""Checks the built site and the data it is made from. Prints every problem, and fails if there is one.

Usage: python3 scripts/check.py [SITE_DIR]   (default: _site)

pages            links, images and #places inside the site exist; each page has its pair in the other language; titles and descriptions
structured data  valid JSON-LD; Felipe is defined once in each page; authors and media pieces are those of _data/
texts            the other spellings of the name are in no visible text, except the authors of a publication; llms.txt
data             media.yml, theme-answers.yml, the details of each PDF and the old addresses of the PDFs
colors           contrast of every pair of colors, light and dark (WCAG 2.2 AA)

Links to other websites are in check_links.py, and accessibility is in check_a11y.py.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin

import pikepdf
import yaml
from bs4 import BeautifulSoup, Comment

from pdf_metadata import expected

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"
URL = "https://www.felipegsantos.com"
PERSON = {"@id": f"{URL}/#person"}
DASH = re.compile("[–—]")


def data(name):
    return yaml.safe_load((ROOT / f"_data/{name}.yml").read_text(encoding="utf-8"))


profile, publications, media, themes, answers = map(data, ("profile", "publications", "media", "themes", "theme-answers"))
works = {p["id"]: p for p in publications}
pages = {"/" + p.relative_to(SITE).as_posix().removesuffix("index.html"): BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser")
         for p in sorted(SITE.rglob("*.html"))}


def check_links_inside():
    places = {address: {tag["id"] for tag in page.find_all(id=True)} for address, page in pages.items()}
    for address, page in pages.items():
        for name, attribute in (("a", "href"), ("link", "href"), ("img", "src"), ("script", "src")):
            for tag in page.find_all(name, attrs={attribute: True}):
                target, place = urldefrag(urljoin(URL + address, tag[attribute]))
                if not target.startswith(URL):
                    continue
                path = unquote(target.removeprefix(URL).split("?")[0])
                if path not in pages and not (SITE / path.lstrip("/")).is_file():
                    yield f"{address}: {tag[attribute]} does not exist"
                elif place and path in pages and unquote(place) not in places[path]:
                    yield f"{address}: {tag[attribute]} goes to a place that is not in that page"
        for image in page.find_all("img"):
            if not image.get("alt"):
                yield f"{address}: {image['src']} has no alt text"


def check_languages_and_titles():
    seen = set()
    for address, page in pages.items():
        title, description = page.title.string, page.find("meta", attrs={"name": "description"})
        if not description or not description["content"]:
            yield f"{address}: no description"
        elif address in ("/", "/en/", "/es/") and len(description["content"]) > 160:
            yield f"{address}: the description has {len(description['content'])} characters (160 at most, or search engines cut it)"
        lang = address[1:3]
        if lang not in ("en", "es"):
            continue
        if (lang, title) in seen:
            yield f"{address}: another page has the same title"
        seen.add((lang, title))
        links = {tag["hreflang"]: tag["href"].removeprefix(URL) for tag in page.find_all("link", hreflang=True)}
        canonical = page.find("link", rel="canonical")["href"].removeprefix(URL)
        if page.html["lang"] != lang or canonical != address or links.get(lang) != address or links.get("x-default") != links.get("en"):
            yield f"{address}: the language or the address in the head of the page is wrong"
        pair = pages.get(links.get("es" if lang == "en" else "en"))
        if not pair or pair.find("link", hreflang=lang)["href"] != URL + address:
            yield f"{address}: no pair in the other language"


def nodes(node):
    """Every object inside a block of structured data."""
    if isinstance(node, dict):
        yield node
    for value in node.values() if isinstance(node, dict) else node if isinstance(node, list) else ():
        yield from nodes(value)


def check_structured_data():
    names = [profile["name"], *profile["name_variants"]]
    for address, page in pages.items():
        try:
            found = list(nodes([json.loads(tag.string) for tag in page.find_all("script", type="application/ld+json")]))
        except json.JSONDecodeError as error:
            yield f"{address}: structured data is not valid ({error})"
            continue
        people = [n for n in found if n.get("@type") == "Person" and n.get("@id") == PERSON["@id"]]
        if len(people) != 1 or people[0]["alternateName"] != profile["name_variants"]:
            yield f"{address}: Felipe must be defined once, with the names of profile.yml"
        for n in found:
            if "/#work-" in n.get("@id", "") and "name" in n:
                work = works[n["@id"].split("/#work-")[1]]
                authors = [profile["name"] if a == PERSON else a["name"] for a in n.get("author") or n["editor"]]
                if authors != [profile["name"] if a in names else a for a in work["authors"]]:
                    yield f"{address}: the authors of {work['id']} are not those of publications.yml"
            if n.get("@type") == "ItemList" and [item["item"]["url"] for item in n["itemListElement"]] != [m["url"] for m in media]:
                yield f"{address}: the pieces are not those of media.yml"


def check_texts():
    for address, page in pages.items():
        for text in page.body.find_all(string=True):
            if isinstance(text, Comment) or text.find_parent("script") or text.find_parent(class_="work__authors"):
                continue
            for name in profile["name_variants"]:
                if name in " ".join(text.split()):
                    yield f"{address}: visible text with another spelling of the name: {text.strip()[:80]!r}"
    llms = (SITE / "llms.txt").read_text(encoding="utf-8")
    listed = llms.split("## Publications\n", 1)[-1].split("\n## ", 1)[0].count("\n- ")
    if listed != len(publications) or not all(name in llms for name in profile["name_variants"]):
        yield f"llms.txt: {listed} publications of {len(publications)}, or a spelling of the name is missing"


def check_media():
    fields = {"id", "outlet", "date", "role", "headline", "language", "summary_en", "summary_es", "url"}
    for above, piece in zip([None, *media], media):
        where = f"media.yml, {piece.get('id', '?')}"
        if fields - piece.keys():
            yield f"{where}: missing {', '.join(sorted(fields - piece.keys()))}"
            continue
        if above and above["date"][:len(piece["date"])] < piece["date"][:len(above["date"])]:
            yield f"{where}: newer than the piece above it"
        if piece["role"] not in ("quoted", "guest", "oped"):
            yield f"{where}: role must be quoted, guest or oped"
        if "authors" in piece and (piece["role"] != "oped" or profile["name"] not in piece["authors"]):
            yield f"{where}: authors are only for op-eds, and must include {profile['name']}"
        for key in ("summary_en", "summary_es"):
            if len(piece[key]) > 100 or DASH.search(piece[key]) or len(re.findall(r"[.?!](?:\s|$)", piece[key])) != 1:
                yield f"{where}: {key} must be one sentence of 100 characters at most, without dashes (it has {len(piece[key])})"


def check_theme_answers():
    plain = lambda html: " ".join(re.sub(r"<[^>]+>", "", html).split())
    avoided = re.compile(r"[–—]|\b(leading|pioneering|extrema derecha|derecha radical|radical right)\b", re.I)
    if {t["slug"] for t in themes} != set(answers):
        yield "theme-answers.yml and themes.yml have different themes"
    for slug, theme in answers.items():
        for q in theme["questions"]:
            for source in q["sources"]:
                if slug not in works.get(source, {}).get("themes", []):
                    yield f"theme-answers.yml, {slug}: {source} is not a publication of this theme"
            for lang in ("en", "es"):
                where = f"theme-answers.yml, {slug}, {q['q_' + lang]!r}"
                answer, note = q[f"a_{lang}"], q[f"note_{lang}"]
                if "<" in answer or not 30 <= len(answer.split()) <= 120:
                    yield f"{where}: the answer must be plain text of 30 to 120 words"
                if sorted(re.findall(r'href="#pub-([^"]+)"', note)) != sorted(q["sources"]):
                    yield f"{where}: the note must link to every publication in sources, and no other"
                if avoided.search(" ".join((q[f"q_{lang}"], answer, plain(note)))):
                    yield f"{where}: a dash or a word to avoid"


def check_pdfs():
    for work in publications:
        if work.get("pdf"):
            with pikepdf.open(ROOT / work["pdf"].lstrip("/")) as pdf:
                if any(str(pdf.docinfo.get(key)) != value for key, value in expected(work).items()):
                    yield f"{work['pdf']}: title, authors or venue are not those of publications.yml (run scripts/pdf_metadata.py)"
    not_found = (SITE / "404.html").read_text(encoding="utf-8")
    for moved in data("pdf_redirects"):
        if (SITE / moved["old"].lstrip("/")).exists() or not (SITE / moved["new"].lstrip("/")).exists() or moved["old"] not in not_found:
            yield f"pdf_redirects.yml: {moved['old']} does not lead to {moved['new']}"


def check_colors():
    tokens = (ROOT / "assets/css/tokens.css").read_text(encoding="utf-8")

    def block(selector):
        return dict(re.findall(r"(--[\w-]+)\s*:\s*#([0-9A-Fa-f]{6})\b", re.search(re.escape(selector) + r"\s*\{([^}]*)\}", tokens)[1]))

    def light_of(color):
        channels = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return sum(k * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for k, c in zip((0.2126, 0.7152, 0.0722), channels))

    light, dark = block(":root"), block(":root[data-theme='dark']")
    if block(":root:not([data-theme])") != dark:
        yield "tokens.css: the two blocks of dark colors are different"
    if re.search(r"#[0-9A-Fa-f]{3,8}\b|\b(?:rgb|hsl|oklch)a?\(", (ROOT / "assets/css/site.css").read_text(encoding="utf-8")):
        yield "site.css: colors go in tokens.css"
    # text needs 4.5:1; lines under links, drawings and the focus ring need 3:1
    for front, back, least in (("--ink", "--bg", 4.5), ("--muted", "--bg", 4.5), ("--open", "--bg", 4.5), ("--button-text", "--button", 4.5),
                               ("--accent", "--bg", 3), ("--quiet", "--bg", 3)):
        for name, colors in (("light", light), ("dark", light | dark)):
            a, b = sorted((light_of(colors[front]), light_of(colors[back])))
            if (b + 0.05) / (a + 0.05) < least:
                yield f"tokens.css, {name}: {front} on {back} has a contrast of {(b + 0.05) / (a + 0.05):.2f}, and needs {least}"


checks = (check_links_inside, check_languages_and_titles, check_structured_data, check_texts, check_media, check_theme_answers, check_pdfs, check_colors)
problems = [problem for check in checks for problem in check()]
print("\n".join(problems + [f"{len(pages)} pages, {len(publications)} publications and {len(media)} media pieces checked: {len(problems)} problems"]))
sys.exit(bool(problems))
