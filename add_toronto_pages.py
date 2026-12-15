#!/usr/bin/env python3
"""Copies the Toronto team's pages and files into this site before it is built.

The Toronto team edits a separate repository (policyprocessresearch/toronto-2028):
    pages/*.md   -> become the pages under /2028/ (a page with 'draft: yes' in its header is left out)
    media/*      -> are published under /media/toronto/

Run:  python3 add_toronto_pages.py <folder holding a copy of that repository>
Only those two kinds of file are taken, so nothing else on the site can be changed from there.
"""
import os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
YEAR = '2028'
SAFE_NAME = re.compile(r'^[a-z0-9][a-z0-9._-]*$')
MEDIA_TYPES = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.pdf'}
MAX_MEDIA_BYTES = 25 * 1024 * 1024


def plain_files(folder):
    """Regular files directly inside folder (no sub-folders, no links)."""
    if not os.path.isdir(folder):
        return []
    out = []
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if os.path.isfile(path) and not os.path.islink(path):
            out.append((name, path))
    return out


def title_only(text):
    """Keep only the title from a page's header; other header settings are for this repository alone."""
    if not text.startswith('---'):
        return text
    parts = text.split('---', 2)
    if len(parts) < 3:
        return text
    title = [l for l in parts[1].splitlines() if l.strip().lower().startswith('title:')][:1]
    return '---\n' + '\n'.join(title) + '\n---' + parts[2]


def is_draft(text):
    """True when the page's header has a line such as 'draft: yes'."""
    if not text.startswith('---') or text.count('---') < 2:
        return False
    for line in text.split('---', 2)[1].splitlines():
        if line.strip().lower().startswith('draft:'):
            return line.split(':', 1)[1].strip().strip('"\'').lower() not in ('', 'no', 'false')
    return False


def main(src):
    pages = [(n, p) for n, p in plain_files(os.path.join(src, 'pages')) if n.endswith('.md')]
    skipped = []
    drafts = []
    good = []
    for name, path in pages:
        if SAFE_NAME.match(name):
            good.append((name, path))
        else:
            skipped.append('pages/%s (use lowercase letters, numbers and hyphens in the file name)' % name)
    if 'index.md' not in [n for n, _ in good]:
        sys.exit('STOPPED: the Toronto repository has no pages/index.md, so the site was left as it is.')

    dest = os.path.join(ROOT, 'content', YEAR)
    os.makedirs(dest, exist_ok=True)
    for old in os.listdir(dest):
        if old.endswith('.md'):
            os.remove(os.path.join(dest, old))
    published = 0
    for name, path in good:
        with open(path, encoding='utf-8', errors='replace') as f:
            text = f.read()
        if name != 'index.md' and is_draft(text):
            drafts.append(name)
            continue
        published += 1
        with open(os.path.join(dest, name), 'w', encoding='utf-8') as f:
            f.write(title_only(text))

    media_dest = os.path.join(ROOT, 'docs', 'media', 'toronto')
    shutil.rmtree(media_dest, ignore_errors=True)
    os.makedirs(media_dest)
    media = 0
    for name, path in plain_files(os.path.join(src, 'media')):
        ext = os.path.splitext(name)[1].lower()
        if name.lower().startswith('readme'):
            continue
        if ext not in MEDIA_TYPES:
            skipped.append('media/%s (only jpg, png, gif, webp and pdf files are published)' % name)
        elif not SAFE_NAME.match(name):
            skipped.append('media/%s (use lowercase letters, numbers and hyphens in the file name)' % name)
        elif os.path.getsize(path) > MAX_MEDIA_BYTES:
            skipped.append('media/%s (larger than 25 MB)' % name)
        else:
            shutil.copyfile(path, os.path.join(media_dest, name))
            media += 1

    print('Toronto: %d pages and %d media files added.' % (published, media))
    for d in drafts:
        print('Toronto: draft, not published yet: pages/%s' % d)
    for s in skipped:
        print('Toronto: SKIPPED %s' % s)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: python3 add_toronto_pages.py <folder>')
    main(sys.argv[1])
