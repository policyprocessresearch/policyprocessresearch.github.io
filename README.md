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

1. Edit the file in `content/` (or `site.json`).
2. Run `python3 build.py` (needs `pip install markdown jinja2` once).
3. Commit and push everything, including the `docs/` folder. The live site updates in a minute or two.

## Common jobs

- **Edit a page:** change its file in `content/`, rebuild.
- **Add the sign-up form:** paste the form's link into `signup_url` in `site.json`, rebuild. Buttons appear on the homepage, footer and student page.
- **Start a new conference year:** copy an existing year folder, rename it, edit the pages, then update `next` and `past` in `site.json` and the `CITY` list near the top of `build.py`.
- **Add a page to a conference:** add a `.md` file in that year's folder. If its file name is new, add it to the `SECTION` list in `build.py` so it shows in the side menu.

## Still to do

- Host the two typefaces (Archivo, Libre Franklin) in `static/` instead of loading them from Google Fonts.
- Rebuild automatically on GitHub when a content file changes, so step 2 above goes away.
