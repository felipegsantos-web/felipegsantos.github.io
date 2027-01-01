#!/usr/bin/env python3
"""Check _data/theme-answers.yml: 2 or 3 questions per theme; answers of 30 to 120 words, in plain text; a note under each answer that links
every publication in `sources`, and no other; every publication belongs to the theme; no dashes, no excluded vocabulary.
Usage: python3 scripts/check_theme_answers.py [--table]"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
answers = yaml.safe_load((ROOT / "_data/theme-answers.yml").read_text(encoding="utf-8"))
pubs = {p["id"]: p for p in yaml.safe_load((ROOT / "_data/publications.yml").read_text(encoding="utf-8"))}
themes = [t["slug"] for t in yaml.safe_load((ROOT / "_data/themes.yml").read_text(encoding="utf-8"))]
BANNED = re.compile(r"[–—]|\b(leading|pioneering|extrema derecha|derecha radical|radical right)\b", re.I)


def text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


errors = []
if sorted(answers) != sorted(themes):
    errors.append(f"themes in theme-answers.yml {sorted(answers)} do not match themes.yml {sorted(themes)}")
for slug in themes:
    questions = answers[slug]["questions"]
    if not 2 <= len(questions) <= 3:
        errors.append(f"{slug}: {len(questions)} questions")
    for q in questions:
        for pid in q["sources"]:
            if slug not in pubs.get(pid, {}).get("themes", []):
                errors.append(f"{slug}: {pid} is not a publication of this theme")
        for lang in ("en", "es"):
            where = f"{slug}/{lang}: '{q['q_' + lang]}'"
            if not q[f"q_{lang}"].endswith("?"):
                errors.append(f"{where} is not a question")
            n = len(text(q[f"a_{lang}"]).split())
            if not 30 <= n <= 120:
                errors.append(f"{where}: answer has {n} words")
            if "<" in q[f"a_{lang}"]:
                errors.append(f"{where}: answer has HTML")
            linked = re.findall(r'href="#pub-([^"]+)"', q[f"note_{lang}"])
            if sorted(linked) != sorted(q["sources"]):
                errors.append(f"{where}: note links {linked}, sources are {q['sources']}")
            for k in ("q_", "a_", "note_"):
                if BANNED.search(text(q[k + lang])):
                    errors.append(f"{where}: dash or excluded wording in {k}{lang}")
for e in errors:
    print("ERROR", e)
if "--table" in sys.argv:
    for slug in themes:
        for q in answers[slug]["questions"]:
            print(f"| {slug} | {q['q_en']} | " + ", ".join(q["sources"]) + " |")
print(f"{sum(len(answers[s]['questions']) for s in themes)} questions checked, {len(errors)} problems")
sys.exit(1 if errors else 0)
