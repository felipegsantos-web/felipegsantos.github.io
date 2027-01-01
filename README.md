# felipegsantos.com

Bilingual (English/Spanish) academic website of Felipe G. Santos, built with [Jekyll](https://jekyllrb.com/) and deployed to GitHub Pages with GitHub Actions.

**Live site:** <https://www.felipegsantos.com>

## How the site is built

Content lives in `_data/` and the pages are templates, so a new publication, media piece or project is a change to one YAML file. Both languages and the five theme pages are generated from the same entries.

```
_data/               content: publications, themes, theme-answers, media, projects, cv, book, profile, i18n
_layouts/            the page layout
_includes/           head, header, footer, rows, cards, icons
_includes/pages/     one template for each kind of page, used by both languages
_includes/drawings/  the drawing of each research theme (<slug>.svg)
_includes/name/      the name of the homepage, set in dots (one line, and two lines for phones)
en/  es/             one page per URL: front matter and one include
assets/              css, js, fonts (self-hosted WOFF2), favicons
404.html             the not-found page (bilingual, noindex)
images/ documents/   photo, cover, CV and publication PDFs
index.html           language router at / (plain links to /en/ and /es/ for readers without JavaScript)
sitemap.xml llms.txt generated from the pages and _data/ (lastmod from git, see _plugins/last_modified.rb)
robots.txt           static
_plugins/            last_modified.rb: git dates for the sitemap; typography.rb: curly quotes and no line break inside far-right or 902-926
scripts/             checks that run in CI
docs/                historical notes and publications-content.md (verified publication content, the source for publication data)
```

Every page has `lang` and `ref` in its front matter. `ref` pairs a page with its translation, and the `hreflang` tags are generated from that pair.

Strings in `_data/` may contain inline HTML (`<em>`, `&amp;`) exactly as it should appear on the page. Write straight quotes and plain hyphens: `_plugins/typography.rb` makes quotes curly in the visible text of the built pages and keeps short compounds and number ranges on one line.

## Adding content

### A publication

Add an entry to `_data/publications.yml`. The lists go by year, newest first, and keep the order of the file within a year. The entry appears in the English and Spanish lists, on the theme pages named in `themes`, in `llms.txt` and in the JSON-LD. Put its PDF in `documents/publications/<id>.pdf`, set `pdf`, and run `python3 scripts/pdf_metadata.py`.

```yaml
- id: 2027-short-slug          # unique, stable
  type: article                # article | chapter | book | edited_volume | encyclopedia_entry
  status: published
  year: 2027
  authors:                     # in the order they are shown
    - Felipe G. Santos
    - Coauthor Name
  title: Title of the article
  venue: Journal Name          # as displayed (chapters and books: the full line shown)
  doi: 10.1000/xyz123          # optional
  url: https://doi.org/10.1000/xyz123   # where the title links to ("" for no link)
  themes: [protest]            # care | farright | protest | movementparties | democracy
  keywords: [protest, participation]    # used by the page filters
  summary_en: ...
  summary_es: ...
  why_en: ...
  why_es: ...
  pdf: /documents/publications/2027-short-slug.pdf   # optional: the PDF link of the row
  pdf_version: published
  oa_url: https://...          # optional: link to a free PDF (never ResearchGate); shown only without `pdf`
  oa_version: published        # published | accepted (only needed with oa_url)
```

Open-access order of preference: the publisher's open version, then City Research Online, then the CEU repository. Run `python3 scripts/check_oa_links.py` after changing any `oa_url` (needs network and `pdftotext`; not part of CI). `isbn_print` / `isbn_ebook` feed the JSON-LD and the book page; a chapter's `isbn_print` is the ISBN of the book that contains it (it goes inside `isPartOf`). ISBNs are not shown in the lists.

Optional fields: `venue_es` (if the Spanish line differs), `book_title`, `publisher`, `volume`, `issue`, `pages`, `online` (online-first date when it differs from `year`), `summary_list_en` / `summary_list_es` (bullet list after the summary), `page` (slug of a dedicated page under the publications section), `version_of` (id of the article a chapter reproduces: the chapter is then a line under that article, and has a row of its own only in the Chapters filter). `year` is the year of the issue or volume. Leave `why_en` / `why_es` out when there is no "Why it matters" line. `edited_volume` adds "(eds.)" ("(coords.)" in Spanish) after the authors. Author names that differ from `name` in `profile.yml` (e.g. as printed in a book) go in `name_variants` so they are still highlighted.

`python3 scripts/print_publications.py` prints authors, year, venue, volume, issue and pages for every work, to compare with `docs/publications-content.md`.

### Identity, structured data and theme texts

`_data/profile.yml` is the single source for the JSON-LD `Person` (`_includes/jsonld-person.html`), `llms.txt`, the homepage texts (`home_*`), the footer and the meta tags: name and variants, position, current and past posts (`posts`: the footer, the CV and `worksFor` in the JSON-LD show every post with `status: current`, in file order), canonical descriptions (`description_en` / `description_es`, for the JSON-LD and `llms.txt`), the visible bio of the root page without the other spellings of the name (`bio_en` / `bio_es`), the short descriptions for search results (`meta_description_en` / `meta_description_es`, about 155 characters, used only for the homepages and the root page's `<meta name="description">`), profiles (`profiles` are the icons, `other_profiles` only feed `sameAs` and `llms.txt`) and the images. Each publication gets its own block from `_includes/jsonld-work.html`. The questions of each theme page are in `_data/theme-answers.yml`: each has an answer (the finding first) and a note with the data, the co-authors and a link to the publication on the same page. The Research page lists the same questions.

### A media item

Add an entry at the top of `_data/media.yml` (newest first) with: `id`, `outlet`, `date` (`YYYY-MM-DD`, or `YYYY-MM`), `role` (`quoted`, `guest` or `oped`), `headline` (as published, never translated), `language` of the piece (`es` or `en`), `with` (op-eds only: the co-authors, used as authors in the structured data and not shown on the page), `summary_en` and `summary_es`, `url`, and, rarely, `schema_type`. Both summaries are required: one line on the topic of the piece (not what Felipe argues), a noun phrase ending in a period, at most 100 characters, with no dashes. The page shows the summary in its own language under every headline, whatever the language of the piece. `schema_type` is optional and rarely used: it replaces the schema.org type of the structured data, which is otherwise derived from `role`. The only value in use is `VideoObject`, for a TV segment on YouTube (it publishes `name` and `uploadDate` instead of `headline` and `datePublished`). Anything such as the minutes of a segment goes in a YAML comment on the entry, not on the page.

### A project

Add an entry to `_data/projects.yml` with `status: current` or `past` (newest first within each). Both need `name`, `years`, `title` (official, never translated), `tag_en` / `tag_es` ("Funded by ...") and `description_en` / `description_es`. A current project is shown large and also takes `funder`, `coordination` and `partners`; a past one is a single row whose description opens with a button. `url` is the project website; with `url_label: report` the link says that it is a report. The Research page and the CV section "Grants and projects" are generated from this file. The posts shown on the CV, in the footer and in the structured data come from `posts` in `_data/profile.yml`, and the texts of the homepage are `home_*` in the same file; the email address is `email` there and is the only place it is written.

### Interface texts and a new theme

Interface strings (navigation, buttons, filter labels) are in `_data/i18n.yml`; the title and the opening sentence of each page are `heading` and `intro` in its front matter. A new research theme needs an entry in `_data/themes.yml`, its questions in `_data/theme-answers.yml`, a drawing in `_includes/drawings/<slug>.svg`, and two page files like `en/publications/theme/care/index.html`.

## Preview locally

```bash
bundle install
bundle exec jekyll serve
```

Open <http://localhost:4000/en/>. The root `/` redirects with JavaScript; go straight to `/en/` or `/es/`.

## Deployment

Pushing to `main` runs `.github/workflows/site.yml`: it builds the site, runs the checks below and, only if they pass, publishes `_site` with `actions/upload-pages-artifact` and `actions/deploy-pages`. Pull requests run the build and the checks but do not deploy.

The repository's Pages source must be set to **GitHub Actions** (Settings → Pages). The custom domain is configured there; the `CNAME` file is kept for reference.

## Checks in CI

1. `jekyll build` must finish with no warnings or errors.
2. `htmlproofer ./_site --disable-external`: internal links and images. External links are not checked.
3. `python3 scripts/check_hreflang.py`: every English page has a Spanish pair and the `hreflang` tags are reciprocal; `x-default` is the English version of the same page.
4. `python3 scripts/check_jsonld.py _site`: every JSON-LD block parses, publication blocks have the authors of `_data/publications.yml` in order, every page defines the Person once, and the media pages have an `ItemList` with one item per entry of `_data/media.yml`.
4b. `python3 scripts/check_visibility.py _site`: the other spellings of the name are in no visible text except publication author lists, the homepage meta descriptions are at most 160 characters, and `llms.txt` has the "Also published as" line and one line per publication.
4c. `python3 scripts/check_media.py`: every entry of `_data/media.yml` has non-empty `summary_en` and `summary_es` of exactly one sentence and at most 100 characters, with no em or en dashes, no leftover `gloss_en`, `gloss_es` or `always_gloss`, and `with` only on op-eds.
5. `python3 scripts/check_theme_answers.py`: length, links and sources of the questions in `_data/theme-answers.yml`.
6. `python3 scripts/check_contrast.py`: every color pair of the design, in light and dark (4.5:1 for text, 3:1 for icons, lines under links and focus rings), and no color outside `tokens.css`.
7. `scripts/a11y/axe.mjs` (axe with Playwright and Chromium): every page of `_site`, in both themes at 1280 and 375 px, plus the open menu on phones, every summary open and the Chapters filter. It fails on any violation of the axe tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` and `wcag22aa`, on a page without exactly one `h1` or with a skipped heading level, and on any focusable element without a visible, unclipped focus indicator. Locally: `cd scripts/a11y && npm ci && npx playwright install chromium && node axe.mjs ../../_site`.

`scripts/paridad.py OLD_DIR _site` compares two builds page by page (text, metadata, JSON-LD, links and images). It was used to check the migration to Jekyll against the previous static HTML.

## Branches

| Branch | Purpose |
|--------|---------|
| `main` | Production. Every push is built and deployed. |
| `migracion-jekyll` | The Jekyll migration (PR 1 of 4). |
| `legacy-site-archive`, `redesign-bilingual-2026`, `feature/discoverability-content-updates`, `code-reference` | Older branches kept as history. They are not sources for the current site. |

## Analytics

[GoatCounter](https://www.goatcounter.com/) counts page views (`https://felipegsantos.goatcounter.com`); the script is loaded once, in `_layouts/default.html`. There are no cookies and no other analytics. Clicks are counted with `data-goatcounter-click` on the link, with stable names: `cv-download`, `email`, `publication-<id>`, `pdf-<id>`, `media-<id>`, `project-<id>` (ids from the files in `_data/`), `book-home` (the book on the homepage) and `profile-<site>` (the profile links). The root redirect page (`index.html`) is not instrumented. Search Console is verified by DNS, so no verification tag is needed.

There is no contact form: the contact page shows the email address only.

## Design

Design of January 2027. The name on the homepage and the drawing of each theme are set in dots. Everything else is quiet: one typeface, white or dark purple, thin lines between rows, no cards, boxes or labels in capitals.

- Files: `assets/css/tokens.css` (fonts, colors, sizes of the large titles) and `assets/css/site.css` (everything else, by component; the rules for wide screens are at the end, from 761 and from 1181 px, and then those for high contrast and for paper). `assets/js/site.js` has the language choice, light and dark, the menu on phones, the filters and the summaries.
- Without JavaScript every page can be read: summaries are open and the controls do not show. `head.html` sets `.js` on `<html>` before the first paint, so nothing jumps.
- Lengths are in rem and the breakpoints in em (1 is 16 px), so the page follows the text size chosen in the browser. Lines of up to 3 px stay in px.
- Colors: `--ink` text, `--muted` secondary text, `--accent` orange for highlighted people and for the line under links, `--open` for words that open something and for links under the pointer, `--quiet` for the thin line under titles that are links, `--button` with dark text in both modes. Orange is never text. After changing a color run `python3 scripts/check_contrast.py`.
- Light/dark: system preference or the header toggle; the choice is stored in `localStorage` (`site-theme`).
- Language: the `site_lang` cookie (365 days) set by the language toggle; the root router uses it.
- Font: Archivo, one variable file (weights 400 to 800, widths 62 to 100; titles are condensed), self-hosted in `assets/fonts/` (SIL OFL 1.1, license alongside), with a second file for letters such as ș and ă. Nothing is requested from Google. `python3 scripts/build_fonts.py SOURCE_DIR` rebuilds the files from the official variable font and takes the space out of its kerning pairs (without this, the gap in "PP y Vox" closes); it needs `pip install fonttools brotli`.
- A theme card is a link as a whole: the name is the `<a>` and its `::after` covers the card, so that the accessible name stays short.
- The year of a row shows once per year and stays in every row for screen readers (`.is-repeated`).
- Accessibility target: WCAG 2.2 AA.
- `en/consultancy/` and `es/consultoria/` are not published (`published: false`) and still have the markup of the earlier design.

### Name variants and search visibility

The other spellings of the name (`name_variants` in `profile.yml`) are metadata only: the JSON-LD `alternateName`, the meta description of the homepages and the "Also published as" line of `llms.txt`. They never appear in visible text, except in the author list of a publication, which gives each name as printed in the work. Every page defines the `Person` once (inside the `ProfilePage` on the homepages and CV pages, as a block of its own elsewhere), and the media pages add an `ItemList` of `media.yml`. `scripts/check_visibility.py` checks the visible text, the meta description lengths and `llms.txt`; `scripts/check_jsonld.py` checks the structured data.

Every work has its summary behind the Summary button, on the full list and on the theme pages. `images/felipe-g-santos-400.webp` is no longer used by the site and stays because search engines know that address.
