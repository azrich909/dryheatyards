#!/usr/bin/env python3
"""Add a plain Google Maps "Directions" link to walk-in cards only: rock yards / landscape supply (card ncard rcard)
and plant nurseries (card ncard). Service-area trades are never touched.
A link is added only when the card already shows a street address (a meta <span> starting with a number).
Query = business name + street + city (only if the card shows one) + AZ. No ZIP is added because cards don't store one.
Nothing is geocoded or guessed. Idempotent: links between <!--dir--> markers are removed and rewritten every run."""
import glob, html, os, re, sys
from urllib.parse import quote_plus
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = re.compile(r'<!--dir-->.*?<!--/dir-->', re.S)
CARD = re.compile(r'<article class="card ncard[^"]*"[^>]*>.*?</article>', re.S)
per_file = {}

def fix(m):
    c = DIR.sub('', m.group(0))
    name = re.search(r'<h3>(.*?)</h3>', c, re.S)
    meta = re.search(r'<div class="meta">(.*?)</div>', c, re.S)
    if not name or not meta or '<div class="actions">' not in c:
        return c
    addr = [html.unescape(s).strip() for s in re.findall(r'<span>([^<]*)</span>', meta.group(1)) if re.match(r'\d', s.strip())]
    if not addr:
        return c
    nm = html.unescape(re.sub(r'<[^>]+>', '', name.group(1))).strip()
    street, _, city = addr[0].partition(',')
    street, city = street.strip(), city.strip()
    q = ', '.join(x for x in (nm, street, city, 'AZ') if x)
    label = f'Directions to {nm} in {city}' if city else f'Directions to {nm} at {street}'
    link = (f'<!--dir--><a data-co="{html.escape(nm)}" class="btn btn-ghost btn-dir" href="https://www.google.com/maps/search/?api=1&amp;query={quote_plus(q)}" '
            f'aria-label="{html.escape(label)}" target="_blank" rel="noopener noreferrer">Directions</a><!--/dir-->')
    i = c.index('<div class="actions">'); j = c.index('</div>', i)
    per_file[cur] = per_file.get(cur, 0) + 1
    return c[:j] + link + c[j:]

for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
    if '/tools/' in f:
        continue
    s = open(f, encoding='utf-8').read()
    if 'class="card ncard' not in s and '<!--dir-->' not in s:
        continue
    cur = os.path.relpath(f, ROOT)
    n = CARD.sub(fix, s)
    if n != s:
        open(f, 'w', encoding='utf-8').write(n)
for k, v in sorted(per_file.items()):
    print(f'{k}: {v} links')
print('TOTAL', sum(per_file.values()), 'links in', len(per_file), 'files')
