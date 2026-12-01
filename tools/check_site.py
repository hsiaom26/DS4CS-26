#!/usr/bin/env python3
"""Check that every lesson in index.html opens and that its links point to files that exist.

    python tools/check_site.py

Starts a local web server for the repository, opens each lesson as a reader would (index.html#ID) in Google Chrome,
and checks the page, PDF, and notebook links. Requires: playwright and an installed Google Chrome.
"""
import functools, http.server, pathlib, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/'
    problems, checked = [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page()
        page.goto(base + 'index.html', wait_until='domcontentloaded')
        lessons = page.evaluate('COURSE.flatMap(m => m.lessons)')
        for lesson in lessons:
            page.goto('about:blank')
            page.goto(base + 'index.html#' + lesson['id'], wait_until='domcontentloaded')
            page.wait_for_function("document.getElementById('content-frame').getAttribute('src')")
            links = {'frame': page.get_attribute('#content-frame', 'src')}
            for name in ['page', 'pdf', 'ipynb', 'colab']:
                element = page.locator(f'#link-{name}')
                if element.evaluate("e => e.style.display !== 'none'"):
                    links[name] = element.get_attribute('href')
            expected = {'frame', 'page'} | ({'pdf'} if lesson.get('pdf') else set()) | ({'ipynb', 'colab'} if lesson.get('ipynb') else set())
            if set(links) != expected:
                problems.append(f"{lesson['id']}: links shown {sorted(links)}, expected {sorted(expected)}")
            for name, href in links.items():
                if name == 'colab':                       # points to GitHub: check the file the link names
                    path = ROOT / href.split('/blob/main/')[1]
                else:
                    path = ROOT / urllib.parse.unquote(href)
                checked += 1
                if not path.is_file():
                    problems.append(f"{lesson['id']}: {name} -> missing {href}")
                elif name != 'colab' and page.request.head(base + href).status != 200:
                    problems.append(f"{lesson['id']}: {name} -> server cannot serve {href}")
        browser.close()
    server.shutdown()
    print(f'{len(lessons)} lessons, {checked} links checked, {len(problems)} problems')
    for line in problems:
        print('  ' + line)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
