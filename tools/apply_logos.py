#!/usr/bin/env python3
"""Swap the initials badge for the company's logo wherever assets/img/logos/<domain>.webp exists for the
website shown on that card or company page. Logos come only from each company's own website."""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAVE = {f[:-5] for f in os.listdir(os.path.join(ROOT, 'assets/img/logos'))}
dom = lambda u: re.sub(r'^www\.', '', u.split('/')[2].lower())
CARD = re.compile(r'<article class="card[^"]*"[^>]*>.*?</article>', re.S)
INIT = re.compile(r'<div class="avatar( big)?" style="(--c:[^"]*)">[^<]{1,4}</div>')
n_cards = n_pages = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
    if '/tools/' in f: continue
    rel = os.path.relpath(f, ROOT); up = '../' * rel.count('/')
    s = open(f, encoding='utf-8').read(); o = s
    def card(m):
        global n_cards
        c = m.group(0); w = re.search(r'class="btn btn-ghost" href="(https?://[^"]+)"[^>]*>Website<', c)
        if not w or dom(w.group(1)) not in HAVE or not INIT.search(c): return c
        n_cards += 1
        return INIT.sub(lambda k: f'<div class="avatar logo{k.group(1) or ""}" style="{k.group(2)}"><img src="{up}assets/img/logos/{dom(w.group(1))}.webp" alt="" width="96" height="96" loading="lazy" decoding="async"></div>', c, count=1)
    s = CARD.sub(card, s)
    if rel.startswith('company/'):
        w = re.search(r'<span>Website</span><b><a href="(https?://[^"]+)"', s); h = re.search(r'<div class="detail-head">(<!--[^>]*-->)?<div class="avatar big" style="(--c:[^"]*)">[^<]{1,4}</div>', s)
        if w and h and dom(w.group(1)) in HAVE:
            d = dom(w.group(1)); n_pages += 1
            s = s[:h.start()] + f'<div class="detail-head">{h.group(1) or ""}<div class="avatar logo big" style="{h.group(2)}"><img src="{up}assets/img/logos/{d}.webp" alt="{d} logo" width="96" height="96"></div>' + s[h.end():]
    if s != o: open(f, 'w', encoding='utf-8').write(s)
print(f'{n_cards} cards and {n_pages} company pages switched to logos')
