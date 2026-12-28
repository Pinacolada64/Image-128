#!/usr/bin/env python3
"""htmlcheck.py: the links in a folder of web pages that go nowhere.

    tools/htmlcheck.py DIR

Checks each .html file's links and pictures that stay in DIR: the file is
there, and so is the place in it (#...). Links to other sites aren't
followed. "make html" runs it on build/site: a broken link stops the build.
"""
import os, sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links = set(), []
        with open(path, encoding='utf-8') as f:
            self.feed(f.read())

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == 'id' or (tag == 'a' and name == 'name'):
                self.ids.add(value)
            elif name in ('href', 'src') and value:
                self.links.append((self.getpos()[0], value))


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit(__doc__)
    top = os.path.realpath(sys.argv[1])
    pages = {os.path.join(d, f): None for d, _, fs in os.walk(top) for f in fs if f.endswith('.html')}
    if not pages:
        sys.exit(f'htmlcheck.py: no pages in {top}')
    for p in pages:
        pages[p] = Page(p)
    bad = checked = 0
    for path, page in sorted(pages.items()):
        for line, link in page.links:
            u = urlsplit(link)
            if u.scheme or u.netloc:
                continue
            checked += 1
            to = os.path.realpath(os.path.join(os.path.dirname(path), unquote(u.path))) if u.path else path
            if os.path.commonpath([top, to]) != top or not os.path.exists(to):
                why = 'no such file in the site'
            elif u.fragment and to in pages and unquote(u.fragment) not in pages[to].ids:
                why = 'no such place in the page'
            else:
                continue
            bad += 1
            print(f'{os.path.relpath(path, top)}:{line}: {link}: {why}')
    print(f'htmlcheck.py: {len(pages)} pages, {checked} links checked, {bad} broken')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
