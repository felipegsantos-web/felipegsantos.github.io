#!/usr/bin/env python3
"""Writes the title, the authors and the venue of each work of _data/publications.yml into its PDF. The pages are not touched.

Usage: python3 scripts/pdf_metadata.py     (after adding a PDF or changing its entry; check.py fails if they do not match)
"""
import re
from pathlib import Path

import pikepdf
import yaml

ROOT = Path(__file__).resolve().parent.parent


def plain(html):
    return " ".join(re.sub(r"<[^>]+>", "", html).split())


def venue(work):
    """The line under the authors, as _includes/work.html builds it in English."""
    if work["type"] != "article":
        return plain(work["venue"])
    if "volume" not in work:
        return f"{work['venue']}, online first."
    issue = f"({work['issue']})" if "issue" in work else ""
    pages = f", {work['pages']}" if "pages" in work else ""
    return f"{work['venue']}, {work['volume']}{issue}{pages}."


def expected(work):
    return {"/Title": plain(work["title"]), "/Author": ", ".join(work["authors"]), "/Subject": venue(work)}


if __name__ == "__main__":
    for work in yaml.safe_load((ROOT / "_data/publications.yml").read_text(encoding="utf-8")):
        if not work.get("pdf"):
            continue
        path = ROOT / work["pdf"].lstrip("/")
        with pikepdf.open(path, allow_overwriting_input=True) as pdf:
            if all(str(pdf.docinfo.get(key)) == value for key, value in expected(work).items()):
                continue
            # the other place for these details (XMP) goes, so that it cannot say something else
            if "/Metadata" in pdf.Root:
                del pdf.Root["/Metadata"]
            for key, value in expected(work).items():
                pdf.docinfo[key] = value
            pdf.save(path, object_stream_mode=pikepdf.ObjectStreamMode.preserve, compress_streams=False, recompress_flate=False)
        print(f"{path.name}: {expected(work)['/Title'][:60]}")
