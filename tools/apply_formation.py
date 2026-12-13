#!/usr/bin/env python3
"""Show 'AZ business registered since YYYY' from tools/acc_formation.json.
Cards: appended to the card's '✓ ROC license checked' footer. Company pages: a 'Registered in Arizona' fact.
Idempotent: old lines (between <!--acc--> markers) are removed and rewritten every run."""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, 'tools', 'acc_formation.json')))['listings']
ACC = re.compile(r'<!--acc-->.*?<!--/acc-->', re.S)
CARD = re.compile(r'<article class="card[^"]*"[^>]*>.*?</article>', re.S)
year = lambda slug: data[slug]['formed'][:4]
changed = cards = pages = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
    s = open(f, encoding='utf-8').read(); o = s
    def fix(m):
        global cards
        c = ACC.sub('', m.group(0))
        sl = re.search(r'/company/([a-z0-9-]+)/', c)
        if sl and sl.group(1) in data and '<p class="cardfoot">' in c:
            cards += 1
            c = re.sub(r'(<p class="cardfoot">[^<]*)</p>', lambda k: k.group(1) + f'<!--acc--> · AZ business registered since {year(sl.group(1))}<!--/acc--></p>', c, count=1)
        return c
    if '<article class="card' in s:
        s = CARD.sub(fix, s)
    m = re.match(r'.*/company/([a-z0-9-]+)/index\.html$', f)
    if m:
        s = ACC.sub('', s)
        if m.group(1) in data:
            pages += 1
            s = s.replace('<div class="fact"><span>License checked</span>', f'<!--acc--><div class="fact"><span>Registered in Arizona</span><b>Since {year(m.group(1))} · <a href="https://arizonabusinesscenter.azcc.gov/businesssearch" target="_blank" rel="noopener">Corporation Commission</a></b></div><!--/acc--><div class="fact"><span>License checked</span>', 1)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); changed += 1
print(f'{len(data)} companies; {cards} cards; {pages} company pages; {changed} files changed')
