#!/usr/bin/env python3
"""Weekly site check (report only, changes nothing).

1. Every URL in the live sitemap must return HTTP 200.
2. Every internal link in the site's HTML files must point to a page or file
   that exists (or to a path covered by a redirect rule).
Writes a plain-English report to site-check-report.md and exits 1 if anything is wrong.
"""
import argparse, concurrent.futures as cf, os, re, sys, urllib.request, urllib.parse
from html.parser import HTMLParser

ap = argparse.ArgumentParser()
ap.add_argument('--root', required=True, help='folder with the built HTML')
ap.add_argument('--site', required=True, help='https://example.com')
ap.add_argument('--redirects', nargs='*', default=[])
a = ap.parse_args()
SITE = a.site.rstrip('/')
HOST = urllib.parse.urlparse(SITE).netloc
UA = {'User-Agent': 'Mozilla/5.0 (site-check; GitHub Actions)'}

def fetch(url, method='GET'):
    req = urllib.request.Request(url, headers=UA, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, (r.read() if method == 'GET' else b'')
    except urllib.error.HTTPError as e:
        return e.code, b''
    except Exception as e:
        return 0, str(e).encode()

# 1. sitemap
problems_sitemap = []
st, body = fetch(SITE + '/sitemap.xml')
urls = re.findall(r'<loc>([^<]+)</loc>', body.decode('utf-8', 'ignore')) if st == 200 else []
if st != 200:
    problems_sitemap.append(f'sitemap.xml returned {st}')
def chk(u):
    s, _ = fetch(u, 'HEAD')
    if s in (0, 403, 405, 429):
        s, _ = fetch(u, 'GET')
    return u, s
with cf.ThreadPoolExecutor(8) as ex:
    for u, s in ex.map(chk, urls):
        if s != 200:
            problems_sitemap.append(f'{u} -> {s or "no response"}')

# 2. internal links
redirect_prefixes = []
for f in a.redirects:
    if not os.path.exists(f):
        continue
    txt = open(f, encoding='utf-8').read()
    if f.endswith('.toml'):
        srcs = re.findall(r'from\s*=\s*"([^"]+)"', txt)
    else:
        srcs = [l.split()[0] for l in txt.splitlines() if l.strip() and not l.lstrip().startswith('#')]
    for s in srcs:
        redirect_prefixes.append(s.rstrip('*'))

def exists(path):
    path = urllib.parse.unquote(path.split('#')[0].split('?')[0])
    if not path or path == '/':
        return True
    for p in redirect_prefixes:
        if p and (path == p or (p.endswith('/') and path.startswith(p))):
            return True
    full = os.path.join(a.root, path.lstrip('/'))
    if os.path.isfile(full):
        return True
    if os.path.isdir(full) and os.path.isfile(os.path.join(full, 'index.html')):
        return True
    if os.path.isfile(full + '.html'):
        return True
    return False

class P(HTMLParser):
    def __init__(s): super().__init__(); s.links = []
    def handle_starttag(s, tag, attrs):
        d = dict(attrs)
        for k in ('href', 'src'):
            if d.get(k):
                s.links.append(d[k])

broken = {}
pages = 0
for dp, dn, fn in os.walk(a.root):
    dn[:] = [d for d in dn if not d.startswith('.') and d not in ('node_modules', 'tools', 'scripts', 'research', 'docs', 'data', 'partials', 'netlify')]
    for f in fn:
        if not f.endswith('.html'):
            continue
        fp = os.path.join(dp, f)
        pages += 1
        rel_dir = '/' + os.path.relpath(dp, a.root).replace('\\', '/').strip('.').strip('/')
        p = P()
        try:
            p.feed(open(fp, encoding='utf-8', errors='ignore').read())
        except Exception:
            continue
        for l in p.links:
            l = l.strip()
            if not l or l.startswith(('#', 'mailto:', 'tel:', 'sms:', 'javascript:', 'data:')):
                continue
            u = urllib.parse.urlparse(l)
            if u.scheme in ('http', 'https'):
                if u.netloc not in (HOST, 'www.' + HOST):
                    continue
                target = u.path
            elif u.scheme:
                continue
            else:
                target = urllib.parse.urljoin(rel_dir.rstrip('/') + '/', u.path) if not u.path.startswith('/') else u.path
            if not exists(target):
                src = '/' + os.path.relpath(fp, a.root).replace('\\', '/')
                broken.setdefault(target, set()).add(src)

lines = [f'# Weekly site check: {HOST}', '',
         f'- Sitemap URLs checked: {len(urls)}; problems: {len(problems_sitemap)}',
         f'- HTML pages scanned: {pages}; broken internal links: {len(broken)}', '']
if problems_sitemap:
    lines += ['## Sitemap pages not returning 200', ''] + [f'- {x}' for x in problems_sitemap[:200]] + ['']
if broken:
    lines += ['## Broken internal links (target: found on)', '']
    for t, srcs in sorted(broken.items())[:200]:
        s = sorted(srcs)
        lines.append(f'- `{t}` on {", ".join(s[:3])}' + (f' (+{len(s)-3} more)' if len(s) > 3 else ''))
    lines.append('')
if not problems_sitemap and not broken:
    lines.append('All good: every sitemap page returns 200 and no broken internal links.')
open('site-check-report.md', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
sys.exit(1 if (problems_sitemap or broken) else 0)
