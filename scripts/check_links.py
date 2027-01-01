#!/usr/bin/env python3
"""Checks the links from the site to other websites: media pieces, publications, projects and profiles (every address and DOI in _data/).

Usage: python3 scripts/check_links.py     (once a month on its own, see .github/workflows/links.yml)

Broken: the page or the website is gone, a DOI is not registered, or a newspaper sends the visitor to its front page. The run fails, and
GitHub sends an email to the owner of the repository.
Not checked: websites that turn robots away or do not answer. They are listed so that somebody can open them by hand, and the run does not fail.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
BROWSER = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
           "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8", "Accept-Language": "es,en;q=0.8"}


def addresses(node, where=""):
    """(address, where it is) for every link inside a data file."""
    if isinstance(node, dict):
        where = node.get("id") or where
        if node.get("doi"):
            yield f"https://doi.org/{node['doi']}", where
    if isinstance(node, str):
        for address in re.findall(r"https?://[^\s\"<>]+", node):
            yield address, where
    for value in node.values() if isinstance(node, dict) else node if isinstance(node, list) else ():
        yield from addresses(value, where)


def get(address):
    with urllib.request.urlopen(urllib.request.Request(address, headers=BROWSER), timeout=40) as answer:
        return answer.url, answer.read(200_000)


def look(address):
    """'' if the link works, or ('broken' | 'not checked', reason)."""
    parts = urllib.parse.urlparse(address)
    try:
        if parts.netloc == "doi.org":  # asks the register of DOIs, because the publishers turn robots away
            _, body = get(f"https://doi.org/api/handles{parts.path}")
            return "" if json.loads(body)["responseCode"] == 1 else ("broken", "the DOI is not registered")
        if parts.netloc.endswith("youtube.com"):  # a deleted video still has a page
            get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(address, safe=""))
            return ""
        final, _ = get(address)
        if urllib.parse.urlparse(final).path.strip("/") == "" and parts.path.strip("/"):
            return "broken", f"goes to the front page, {final}"
        return ""
    except urllib.error.HTTPError as error:
        return "broken" if error.code in (404, 410) else "not checked", f"error {error.code}"
    except urllib.error.URLError as error:
        return "broken" if "Name or service not known" in str(error.reason) else "not checked", str(error.reason)
    except Exception as error:  # noqa: BLE001 (any other failure of the connection)
        return "not checked", f"{type(error).__name__}: {error}"


links = {}
for file in sorted((ROOT / "_data").glob("*.yml")):
    for address, where in addresses(yaml.safe_load(file.read_text(encoding="utf-8"))):
        links.setdefault(address, f"{file.name}, {where}".rstrip(", "))

report = {"broken": [], "not checked": []}
for address, where in links.items():
    result = look(address)
    if result:  # once more, later: many failures last a few seconds
        time.sleep(10)
        result = look(address)
    if result:
        report[result[0]].append(f"- {address} ({where}): {result[1]}")
    time.sleep(1)

lines = [f"{len(links)} links: {len(report['broken'])} broken, {len(report['not checked'])} not checked"]
for name, found in report.items():
    lines += [f"\n{name.capitalize()}:", *found] if found else []
print("\n".join(lines))
if "GITHUB_STEP_SUMMARY" in os.environ:
    Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text("\n".join(lines), encoding="utf-8")
sys.exit(bool(report["broken"]))
