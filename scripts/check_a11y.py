#!/usr/bin/env python3
"""Accessibility of every page of the built site, with axe in Google Chrome (WCAG 2.2 AA). Prints every problem, and fails if there is one.

Usage: python3 scripts/check_a11y.py [SITE_DIR]   (default: _site)

Each page opens at 1280 and 375 px, in light and dark: as it loads, and with its summaries, the chapters of Publications and the menu on phones open.
Two more things, which axe does not check: one h1 and no level of heading skipped, and a visible ring, not cut by anything, around every
element that takes the focus of the keyboard.
"""
import functools
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from itertools import product
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "_site"
RULES = {"runOnly": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"], "resultTypes": ["violations"]}

# clicks every visible button that the selector finds, and says whether there was any
CLICK = """(selector) => {
  const buttons = [...document.querySelectorAll(selector)].filter((button) => button.offsetWidth);
  buttons.forEach((button) => button.click());
  return buttons.length > 0;
}"""
STATES = {"as it loads": None, "summaries and menu open": ".toggle, .menu-button", "chapters": '[data-filter="chapter"]'}

HEADINGS = """() => {
  const levels = [...document.querySelectorAll('h1, h2, h3, h4, h5, h6')].filter((h) => h.getClientRects().length).map((h) => +h.tagName[1]);
  const skipped = levels.filter((level, i) => i && level > levels[i - 1] + 1);
  return [levels.filter((level) => level === 1).length === 1 ? [] : ['not exactly one h1'], skipped.map((level) => `an h${level} skips a level`)].flat();
}"""

FOCUS = """() => {
  const el = document.activeElement;
  if (el === document.body) return null;
  const { outlineStyle, outlineWidth, outlineOffset } = getComputedStyle(el);
  const problems = outlineStyle === 'none' ? ['no ring'] : [];
  const ring = parseFloat(outlineWidth) + parseFloat(outlineOffset) - 0.5;
  const box = el.getBoundingClientRect();
  for (let parent = el.parentElement; parent !== document.documentElement; parent = parent.parentElement) {
    if (getComputedStyle(parent).overflow === 'visible') continue;
    const limit = parent.getBoundingClientRect();
    if (box.left - ring < limit.left || box.right + ring > limit.right || box.top - ring < limit.top || box.bottom + ring > limit.bottom)
      problems.push(`ring cut by .${parent.className || parent.tagName}`);
  }
  el.dataset.seen = Number(el.dataset.seen || 0) + 1;
  return { seen: el.dataset.seen > 1, problems: problems.map((problem) => `${problem}: ${el.outerHTML.slice(0, 120)}`) };
}"""


class Server(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(theme, width, site, addresses):
    problems = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme=theme, reduced_motion="reduce")
        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(site) else route.abort())
        page.route("**/router.js", lambda route: route.abort())  # it sends visitors from / to /en/ or /es/
        for address in addresses:
            page.goto(site + address)
            for state, buttons in STATES.items():
                if buttons and not page.evaluate(CLICK, buttons):
                    continue
                found = page.evaluate(HEADINGS)
                for rule in Axe().run(page, options=RULES).response["violations"]:
                    found += [f"{rule['help']}: {node['html'][:120]}" for node in rule["nodes"]]
                while not buttons and theme == "light":
                    page.keyboard.press("Tab")
                    focus = page.evaluate(FOCUS)
                    if not focus or focus["seen"]:
                        break
                    found += focus["problems"]
                problems += [f"{address}, {state}, {theme}, {width} px: {problem}" for problem in found]
        browser.close()
    return problems


server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Server, directory=SITE))
threading.Thread(target=server.serve_forever, daemon=True).start()
addresses = sorted("/" + path.relative_to(SITE).as_posix().removesuffix("index.html") for path in SITE.rglob("*.html"))
with ThreadPoolExecutor() as pool:
    runs = [pool.submit(check, theme, width, f"http://127.0.0.1:{server.server_port}", addresses) for theme, width in product(("light", "dark"), (1280, 375))]
    problems = [problem for run in runs for problem in run.result()]
print("\n".join(problems + [f"Accessibility of {len(addresses)} pages checked: {len(problems)} problems"]))
sys.exit(bool(problems))
