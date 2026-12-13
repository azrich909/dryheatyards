#!/usr/bin/env python3
"""Use Google place IDs (tools/place_ids.json, each confirmed by phone or website) for:
- a 'Read reviews on Google' link in the Google rating fact on company pages
- exact-place Directions links on rock yard and nursery cards (adds query_place_id).
Only place IDs are kept from Google, as its terms allow. Idempotent (<!--gpr--> markers, query_place_id replaced)."""
import glob, html, json, os, re
from urllib.parse import quote_plus
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(ROOT, 'tools', 'place_ids.json')))
byname = {}
for k, v in P.items():
    if '/' in k: byname.setdefault(k.split('/')[-1], v)
GPR = re.compile(r'<!--gpr-->.*?<!--/gpr-->', re.S)
pages = links = 0
for f in glob.glob(os.path.join(ROOT, 'company', '*', 'index.html')):
    slug = f.split('/')[-2]; s = open(f, encoding='utf-8').read(); o = s; s = GPR.sub('', s)
    if slug in P:
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S); nm = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip()
        url = f'https://www.google.com/maps/search/?api=1&amp;query={quote_plus(nm)}&amp;query_place_id={P[slug]}'
        s, n = re.subn(r'(<div class="fact"><span>Google rating</span><b>.*?)(</b></div>)', lambda m: m.group(1) + f'<!--gpr--> · <a href="{url}" target="_blank" rel="noopener noreferrer">Read reviews on Google</a><!--/gpr-->' + m.group(2), s, count=1, flags=re.S)
        pages += n
    if s != o: open(f, 'w', encoding='utf-8').write(s)
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
    if '/tools/' in f: continue
    s = open(f, encoding='utf-8').read()
    if 'btn-dir' not in s: continue
    o = s
    def fix(m):
        global links
        a = m.group(0); nm = html.unescape(re.search(r'data-co="([^"]*)"', a).group(1))
        pid = byname.get(nm)
        a = re.sub(r'&amp;query_place_id=[^"&]*', '', a)
        if pid: a = a.replace('" aria-label=', f'&amp;query_place_id={pid}" aria-label=', 1); links += 1
        return a
    s = re.sub(r'<a data-co="[^"]*" class="btn btn-ghost btn-dir" href="[^"]*" aria-label=', fix, s)
    if s != o: open(f, 'w', encoding='utf-8').write(s)
print(f'{pages} company pages got a Google reviews link; {links} Directions links now point at the exact place')
