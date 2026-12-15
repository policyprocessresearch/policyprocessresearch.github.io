# COPPR website

The website of the Conference on Policy Process Research, policyprocessresearch.org.

## How it works

- `content/` holds every page as a plain text (Markdown) file. Permanent pages sit at the top; each conference has its own folder (`2023/`, `2024/`, `2026/`, `2028/`).
- `site.json` holds the settings: the next conference's city and dates, the past-conference list on the homepage, the sign-up form link, and where images are loaded from.
- `templates/` and `static/` hold the page layout, styles and logo.
- `docs/media/` holds the images and PDFs, in the same year/month folders WordPress used. Add new files there and link to them as `/media/...`.
- `robots.txt` asks crawlers that train AI models to stay out. Search engines, and AI assistants that read a page to answer a question, are allowed. Add new training-crawler names there as they appear.
- `build.py` turns all of that into the finished site in `docs/`. GitHub Pages publishes the `docs/` folder.

## Changing something

1. Edit the file in `content/` (or `site.json`) on GitHub and commit the change.
2. GitHub rebuilds and publishes the site by itself, usually within two minutes. The **Actions** tab shows a green check when it is done, or a red X if the build failed (the live site then stays as it was).

The rebuild is defined in `.github/workflows/publish.yml`. To build on your own computer instead, run `python3 build.py` (needs `pip install markdown jinja2` once).

## The Toronto 2028 pages

The Toronto pages are not edited here. They live in a separate repository, `policyprocessresearch/toronto-2028`, so that the Toronto team can be given access to those pages alone.

- Every 15 minutes the publishing workflow checks that repository, and republishes the site if it has changed.
- `add_toronto_pages.py` copies its `pages/*.md` into `content/2028/` and its `media/` files into `/media/toronto/`. Nothing else is taken from it. A page with `draft: yes` in its header is left out until that line is deleted.
- The copy of `content/2028/` in this repository is only a fallback for building on your own computer.
- To publish a Toronto change at once: **Actions** tab, **Publish website**, **Run workflow**.
- GitHub pauses scheduled checks after 60 days without any change in this repository, and emails the owners first. Re-enable them from the **Actions** tab.
- For the next host, create a new repository the same way and change `TORONTO_REPO` in the workflow and `YEAR` in `add_toronto_pages.py`.

## Common jobs

- **Edit a page:** change its file in `content/`.
- **Add the sign-up form:** paste the form's link into `signup_url` in `site.json`. Buttons appear on the homepage, footer and student page.
- **Start a new conference year:** copy an existing year folder, rename it, edit the pages, then update `next` and `past` in `site.json` and the `CITY` list near the top of `build.py`.
- **Add a page to a conference:** add a `.md` file in that year's folder. If its file name is new, add it to the `SECTION` list in `build.py` so it shows in the side menu.

## Still to do

- Host the two typefaces (Archivo, Libre Franklin) in `static/` instead of loading them from Google Fonts.
