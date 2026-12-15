#!/usr/bin/env python3
"""Builds the COPPR website: content/*.md + templates/ -> docs/ (the published site).
Run:  python3 build.py      Needs:  pip install markdown jinja2
"""
import json, os, re, shutil, glob, html, hashlib
import markdown
from jinja2 import Environment, FileSystemLoader

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'docs')
CFG = json.load(open(os.path.join(ROOT, 'site.json'), encoding='utf-8'))
env = Environment(loader=FileSystemLoader(os.path.join(ROOT, 'templates')), autoescape=False)

# Order and menu labels of the pages inside a conference folder.
SECTION = [('index', 'Overview'), ('program', 'Program'), ('registration', 'Registration'),
           ('session-types', 'Session types'), ('evaluation-criteria', 'Evaluation criteria'),
           ('pre-conference-workshop', 'Pre-conference workshop'), ('zurich-satellite', 'Zürich satellite'),
           ('venue', 'Venue'), ('travel-and-lodging', 'Travel and lodging'),
           ('organizing-team', 'Organizing team'), ('sponsors', 'Sponsors'),
           ('partner-journals', 'Partner journals'), ('sponsorship-opportunities', 'Sponsorship opportunities')]
CITY = {'2023': 'Denver', '2024': 'Syracuse', '2026': 'Bern', '2028': 'Toronto'}
# Old WordPress addresses with no page of their own on the new site.
EXTRA_REDIRECTS = {'/save-the-date-coppr-2028-toronto/': '/2028/', '/coppr26-sponsorship-opportunities/': '/2026/sponsors/', '/venue/': '/',
                   '/program/': '/', '/travel-and-lodging/': '/', '/coppr-blog/': '/', '/1307-2/': '/',
                   '/2024-conference-submission-registration/': '/2024/', '/conference-participation-fund/': '/2024/'}

def read(path):
    text = open(path, encoding='utf-8').read()
    meta = {}
    if text.startswith('---') and text.count('---') >= 2:
        _, head, text = text.split('---', 2)
        for line in head.strip().splitlines():
            if ':' not in line:
                continue
            k, v = line.split(':', 1)
            try:
                meta[k.strip()] = json.loads(v.strip())
            except ValueError:          # forgiving: a title typed without quotes still works
                meta[k.strip()] = v.strip().strip('"\'')
    return meta, text.strip()

def signup(label):
    if not CFG.get('signup_url'):
        return '<p><em>The sign-up form is moving to a new home and will be back here shortly.</em></p>'
    return '<p><a class="button" href="%s">%s</a></p>' % (html.escape(CFG['signup_url']), label)

def people(body):
    """On team pages, turn photo + name + affiliation into a grid of cards."""
    pat = re.compile(r'<p><img ([^>]*?)/?></p>\s*<h[1-6]>(.*?)</h[1-6]>\s*<p>(.*?)</p>', re.S)
    def card(m):
        aff = re.sub(r'</?(em|strong)>|\*', '', m.group(3)).strip()
        img = re.sub(r'alt="[^"]*"', '', m.group(1))
        return '<div class="person"><img alt="" loading="lazy" %s><h3>%s</h3><p>%s</p></div>' % (img, m.group(2), aff)
    body = pat.sub(card, body)
    body = re.sub(r'((?:<div class="person">.*?</div>\s*)+)', r'<div class="people">\1</div>\n', body, flags=re.S)
    return body

def render_md(text, rel):
    body = markdown.markdown(text, extensions=['tables', 'sane_lists'])
    body = body.replace('<p>[[signup-student]]</p>', signup('Join the student network'))
    if rel.endswith('organizing-team'):
        body = people(body)
    body = body.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    body = re.sub(r'<img (?![^>]*loading=)', '<img loading="lazy" ', body)
    return body.replace('"/media/', '"' + CFG['media_base'])

def write(url, page_html):
    path = os.path.join(OUT, url.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(page_html)

def main():
    # Rebuild docs/ from scratch, but keep docs/media (images and PDFs) and docs/CNAME (the domain setting).
    os.makedirs(OUT, exist_ok=True)
    for name in os.listdir(OUT):
        if name not in ('media', 'CNAME'):   # CNAME is the custom-domain file GitHub adds
            p = os.path.join(OUT, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    shutil.copytree(os.path.join(ROOT, 'static'), os.path.join(OUT, 'static'))
    shutil.copy(os.path.join(ROOT, 'robots.txt'), os.path.join(OUT, 'robots.txt'))   # rules for crawlers
    pages, redirects = [], dict(EXTRA_REDIRECTS)
    for path in sorted(glob.glob(os.path.join(ROOT, 'content', '**', '*.md'), recursive=True)):
        rel = os.path.relpath(path, os.path.join(ROOT, 'content'))[:-3].replace(os.sep, '/')
        meta, text = read(path)
        url = '/' + re.sub(r'(^|/)index$', '', rel) + '/'
        url = url.replace('//', '/')
        year = rel.split('/')[0] if rel[:4].isdigit() else None
        default_title = dict(SECTION).get(rel.split('/')[-1], rel.split('/')[-1].replace('-', ' ').capitalize())
        title = meta.get('title') or default_title
        if year:
            title = re.sub(r'^COPPR ?\d\d(\d\d)?\s+', '', title)
        pages.append(dict(rel=rel, url=url, year=year, slug=rel.split('/')[-1], title=title, meta=meta, text=text))
        if meta.get('old_url') and meta['old_url'] != url:
            redirects[meta['old_url']] = url
    by_year = {}
    for p in pages:
        if p['year']:
            by_year.setdefault(p['year'], {})[p['slug']] = p
    # Changes whenever the stylesheet changes, so browsers fetch the new one instead of a saved copy.
    css_version = hashlib.md5(open(os.path.join(ROOT, 'static', 'site.css'), 'rb').read()).hexdigest()[:8]
    ctx = dict(cfg=CFG, years=sorted(by_year, reverse=True), city=CITY, css_version=css_version)
    for p in pages:
        subnav = []
        if p['year']:
            sib = by_year[p['year']]
            subnav = [dict(url=sib[s]['url'], label=l, here=(s == p['slug'])) for s, l in SECTION if s in sib]
            if p['slug'] == 'index':
                p['title'] = 'COPPR %s: %s' % (p['year'], CITY.get(p['year'], ''))
                if p['year'] == CFG['next']['year']:
                    p['title'] = p['meta']['title']
        write(p['url'], env.get_template('page.html').render(page=p, body=render_md(p['text'], p['rel']),
              subnav=subnav if len(subnav) > 1 else [], **ctx))
    write('/', env.get_template('home.html').render(page=dict(title=None, url='/', year=None), **ctx))
    write('/conferences/', env.get_template('conferences.html').render(
        page=dict(title='Conferences', url='/conferences/', year=None), **ctx))
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(
        env.get_template('404.html').render(page=dict(title='Page not found', url='/404.html', year=None), **ctx))
    for old, new in redirects.items():
        write(old, '<!doctype html><meta charset="utf-8"><title>Moved</title>'
              '<link rel="canonical" href="%s"><meta http-equiv="refresh" content="0; url=%s">'
              '<p>This page has moved to <a href="%s">%s</a>.</p>' % (new, new, new, new))
    print('Built %d pages and %d redirects into docs/' % (len(pages) + 2, len(redirects)))

if __name__ == '__main__':
    main()
