# felipegsantos.com

Academic website of Felipe G. Santos, in English and Spanish. It is built with [Jekyll](https://jekyllrb.com/) and published on GitHub Pages.

**Live site:** <https://www.felipegsantos.com>

## How it is built

The content is in `_data/` and the pages are templates, so a new publication, media piece or project is one entry in one file, and both languages take it from there.

```
_data/               content: publications, media, projects, themes, theme-answers, book, cv, profile, and i18n (the words of the interface)
en/  es/             one file per page: its address, its title and description for search engines, and the template it uses
_layouts/            the layout of every page
_includes/           header, footer, rows, cards, icons and structured data
_includes/pages/     one template for each kind of page, used by both languages
_includes/drawings/  the drawing of each research theme
_includes/name/      the name of the homepage, set in dots (one line, and two lines for phones)
_plugins/            dates for the sitemap, and typography: curly quotes, and no line break inside far-right or 902-926
assets/              styles, script, font and favicons
images/ documents/   photo, share image and cover; CV and publications in PDF
index.html           the page at /, which sends visitors to /en/ or /es/
404.html             page not found; it also sends old addresses to the new ones
scripts/             the checks, and two tools for PDFs and fonts
docs/ _inputs/       notes and original files, which are not part of the website
```

Every page has `lang` and `ref` in its front matter. Two pages with the same `ref` are the two languages of one page.

In `_data/`, write straight quotes and plain hyphens: `_plugins/typography.rb` does the rest. Texts may have HTML (`<em>`, `&amp;`).

## Adding content

### A publication

Add an entry to `_data/publications.yml`, put the PDF in `documents/publications/<id>.pdf` and run `python3 scripts/pdf_metadata.py`. The work appears on Publications, on the pages of its themes, in `llms.txt` and in the structured data. The lists go by year, newest first, and within a year in the order of the file.

```yaml
- id: 2027-short-slug          # unique, and it never changes
  type: article                # article | chapter | book | edited_volume | encyclopedia_entry
  lang: en                     # language of the work
  year: 2027                   # of the issue or the volume
  authors:                     # in the order of the work
    - Felipe G. Santos
    - Coauthor Name
  title: Title of the article
  venue: Journal Name          # chapters and books: the whole line that the page shows
  volume: 12                   # an article without a volume shows "online first"
  issue: 3
  pages: 100-120
  doi: 10.1000/xyz123
  url: https://doi.org/10.1000/xyz123   # where the title goes ("" for no link)
  themes: [protest]            # democracy | protest | movementparties | care | farright
  summary_en: ...
  summary_es: ...
  why_en: ...                  # "Why it matters"; leave both out if there is none
  why_es: ...
  pdf: /documents/publications/2027-short-slug.pdf
  oa_url: https://...          # a free copy elsewhere; the page links to it only if there is no `pdf`
```

Other fields: `online` (date of the online version, if the year is different), `venue_es`, `book_title` and `publisher` (chapters), `isbn_print` and `isbn_ebook`, `summary_list_en` and `summary_list_es` (a list under the summary), `page` (the work has a page of its own), and `version_of` (a chapter that reproduces an article: it is a line under the article, and a row of its own only when somebody chooses Chapters). A name printed in another way in a work goes in `name_variants`, in `_data/profile.yml`, so that the list of authors still highlights it.

### A media piece

Add an entry at the top of `_data/media.yml`: `id`, `outlet`, `date` (`YYYY-MM-DD`, or `YYYY-MM`), `role` (`quoted`, `guest` or `oped`), `headline` as published, `language` of the piece, `summary_en`, `summary_es` and `url`. Each summary is one line on the topic of the piece, not on what Felipe argues: 100 characters at most, a period at the end, no dashes. An opinion article with co-authors also has `authors`, everybody in the printed order; the page does not show them, and the structured data does. A video has `schema_type: VideoObject`.

### A project

Add an entry to `_data/projects.yml`: `id`, `name`, `status` (`current` or `past`), `years`, `title` (the official one, never translated), `tag_en` and `tag_es` (who funds it), `description_en`, `description_es` and `url`. With `url_label: report`, the link says that it is a report. All projects have the same row on Research: a current one shows its description, and a past one shows who funds it and opens its description with a button. The CV page lists them all with their funder.

### Texts

- **Homepage, short bio, lines for journalists, posts, email and profiles**: `_data/profile.yml`. The email is written only there.
- **CV page**: `_data/cv.yml`; the posts come from `profile.yml` and the projects from `projects.yml`. The PDF of the CV is a separate file, `documents/CV.pdf`.
- **Title and first sentence of a page**: `heading` and `intro` in its front matter.
- **Themes**: `_data/themes.yml` has the name and the sentence of each theme, and `_data/theme-answers.yml` its questions. Each answer starts with the finding, and its note links to the publications. A new theme also needs a drawing in `_includes/drawings/` and two pages like `en/publications/theme/care/index.html`.
- **Buttons and labels**: `_data/i18n.yml`.

### What search engines read

None of this shows on the pages.

- `title` and `description` of each page: in the front matter, in `_data/themes.yml` for the themes, and `meta_description_*` in `_data/profile.yml` for the homepages (160 characters at most). They show in the results, in the tab of the browser and when somebody shares a page.
- The image of a shared page is `og_image` in `_data/profile.yml`.
- Structured data (`_includes/jsonld*.html`): who Felipe is, in every page, and each work and media piece. Everything comes from `_data/`.
- The other spellings of his name (`name_variants`) are only in the structured data, in `llms.txt` and in the authors of a work, as printed.
- `sitemap.xml` and `llms.txt` are generated. `robots.txt` lets every robot in.
- After each publication, the site sends its pages to Bing and other search engines ([IndexNow](https://www.indexnow.org/)); the key is in `indexnow-key.txt`.

## Preview

```bash
bundle install
bundle exec jekyll serve
```

Open <http://localhost:4000/en/>.

## Publishing and checks

Every push to `main` runs `.github/workflows/site.yml`: it builds the site, checks it and, only if there is no problem, publishes it. A pull request runs the same checks and publishes nothing. In Settings, Pages, the source must be GitHub Actions; the domain is set there too, and `CNAME` is only a reminder.

| Check | What it looks at |
|---|---|
| The build | No warnings |
| `scripts/check.py` | Links and images inside the site, pairs of languages, titles and descriptions, structured data, media pieces, theme answers, PDFs, contrast of the colors |
| `scripts/check_a11y.py` | Accessibility of every page (WCAG 2.2 AA), in light and dark, on a laptop and on a phone, with everything open, and with the keyboard |
| `scripts/check_links.py` | Links to other websites: newspapers, DOIs, projects and profiles. Once a month, in `.github/workflows/links.yml`. It does not stop a publication: GitHub sends an email when a link is broken |

To run them on a computer with Google Chrome: `pip install -r scripts/requirements.txt`, build the site, and `python3 scripts/check.py`.

GitHub stops the monthly check after 60 days without changes in the repository, and says so by email. To start it again: Actions, Links to other websites, Enable workflow.

## Design

Design of January 2027. The name on the homepage and the drawings of the themes are made of dots. The rest is quiet: one typeface, white or dark purple, and thin lines between rows.

- `assets/css/tokens.css` has the colors, the font and the sizes shared by several pages. `assets/css/site.css` has the rest: each component in one place, first for phones and then for wider windows (from 761 and from 1181 px). Sizes that grow with the window are written once, with `--grow`. Lengths are in rem, so that the page follows the text size of the browser.
- Colors: `--ink` text, `--muted` secondary text, `--accent` orange for highlighted people and for the line under links, `--open` for words that open something, `--quiet` for the thin line under titles that are links, `--button`. Orange is never text.
- `assets/js/site.js` has the language choice, light and dark, the menu on phones, the filters of Publications and the texts that open. Without JavaScript every page can be read, with everything open.
- The choice of light or dark is kept in the browser (`site-theme`), and the language in the cookie `site_lang`, which the page at `/` reads.
- On wide windows the name of the homepage is as high as the window allows, so that the themes start on the first screen.
- A theme card is one link: the name is the `<a>`, and it covers the card.
- The year of a row shows once per year, and stays in every row for screen readers.
- Font: Archivo, self-hosted, with an open license (SIL OFL 1.1). `scripts/build_fonts.py` rebuilds its two files.
- `images/felipe-g-santos-400.webp` is not in any page. It stays because search engines know its address.
- `en/consultancy/` and `es/consultoria/` are not published (`published: false`) and still have the earlier design.

## Visits

[GoatCounter](https://www.goatcounter.com/) counts visits without cookies (<https://felipegsantos.goatcounter.com>). Clicks have stable names: `cv-download`, `email`, `book-home`, `publication-<id>`, `pdf-<id>`, `media-<id>`, `project-<id>` and `profile-<site>`.
