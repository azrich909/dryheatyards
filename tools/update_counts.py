#!/usr/bin/env python3
"""Recount the homepage numbers from the live listing pages and update index.html.

Run from the repo root after ANY listing change (add, remove, merge, phone/license fix):
    python3 tools/update_counts.py          # update index.html
    python3 tools/update_counts.py --check  # only report, exit 1 if the homepage is stale

Definitions (counted from what visitors actually see on the pages):
- local businesses: unique business names across every listing card and company page
  (a chain with several stores counts once; "Name (City)" suffixes and LLC/Inc are ignored).
- licenses checked monthly: unique Arizona ROC license numbers + unique AZ Dept. of
  Agriculture pest license numbers shown in listing badges and company pages.
- cities: city folders under /landscapers/ (Western Arizona is shown separately).
- ROC-licensed landscapers: unique ROC license numbers on /landscapers/ city pages.
"""
import glob, html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

SKIP_TOP = {'tools', 'node_modules', '.git'}
# Every way a ROC number is labelled on the site, e.g. "ROC Licensed since 2025 · #356613",
# "ROC license #313230", "ROC contractor license #313230", "ROC license (CR-21) #313230".
ROC_RE = re.compile(r'ROC (?:Licensed since \d{4} · |Licensed · |[Ll]icense |contractor license )?(?:\([^)]*\) ?)?#\s?(\d{5,7})')


def norm(name):
    n = html.unescape(re.sub(r'<[^>]+>', '', name)).lower()
    n = re.sub(r'\s*\([^)]*\)\s*$', '', n)          # "Name (Tucson)"
    n = n.replace('&', ' and ')
    n = re.sub(r'\b(llc|l\.l\.c|inc|co|corp|company|ltd)\b\.?', ' ', n)
    n = re.sub(r'[^a-z0-9]+', ' ', n)
    return ' '.join(n.split())


def count():
    names, roc, ag, land_roc = set(), set(), set(), set()
    for f in glob.glob('**/*.html', recursive=True):
        if f.split('/')[0] in SKIP_TOP:
            continue
        s = open(f, encoding='utf-8', errors='ignore').read()
        if f.startswith('company/'):
            m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
            if m and 'href="tel:' in s:
                names.add(norm(m.group(1)))
            roc.update(ROC_RE.findall(s))
            continue
        for card in re.findall(r'<article\b.*?</article>', s, re.S):
            if 'href="tel:' not in card:
                continue
            m = re.search(r'<h3[^>]*>(.*?)</h3>', card, re.S)
            if m:
                names.add(norm(m.group(1)))
            r = ROC_RE.findall(card)
            roc.update(r)
            ag.update(re.findall(r'AZ Ag Licensed · #\s?(\d{3,7})', card))
            if f.startswith('landscapers/'):
                land_roc.update(r)
    names.discard('')
    cities = [d for d in os.listdir('landscapers')
              if os.path.isdir(os.path.join('landscapers', d)) and d != 'western-arizona']
    return dict(businesses=len(names), licenses=len(roc) + len(ag),
                cities=len(cities), landscapers=len(land_roc))


def city_count(slug):
    """Licensed companies on /landscapers/<slug>/: the page's own 'N licensed landscaping companies' figure."""
    t = open(os.path.join('landscapers', slug, 'index.html'), encoding='utf-8').read()
    m = re.search(r'(\d+) licensed landscaping companies side by side', t)
    if m:
        return int(m.group(1))
    return len([c for c in re.findall(r'<article\b.*?</article>', t, re.S) if 'href="tel:' in c])


def city_rocs(slug):
    t = open(os.path.join('landscapers', slug, 'index.html'), encoding='utf-8').read()
    return set(ROC_RE.findall(t))


def group_headers(s):
    # Homepage region headers: unique ROC licenses across the region's city pages (no double counting).
    def fix(m):
        grid = m.group(2)
        slugs = re.findall(r'href="landscapers/([a-z-]+)/"', grid)
        u = set()
        for sl in slugs:
            u |= city_rocs(sl)
        return f'{m.group(1)}<span>{len(u)} licensed landscapers</span></h3>{grid}'
    return re.sub(r'(<h3 class="azr-h">[^<]*)<span>\d+ licensed landscapers</span></h3>(<div class="azt-grid">.*?</div>)', fix, s, flags=re.S)


def list_page():
    p = os.path.join('landscapers', 'index.html')
    t = open(p, encoding='utf-8').read()
    t2 = re.sub(r'(href="\.\./landscapers/([a-z-]+)/"><b>[^<]*</b></a> · )\d+ (?:verified pros|licensed)',
                lambda m: f'{m.group(1)}{city_count(m.group(2))} licensed', t)
    if t2 != t:
        open(p, 'w', encoding='utf-8').write(t2)


def apply(c, s):
    # Homepage city photo tiles: <!--lc:slug-->N<!--/lc--> = listing cards on /landscapers/<slug>/
    s = group_headers(s)
    gc = len([d for d in glob.glob('guides/*/index.html')])
    s = re.sub(r'<!--gc-->\d+<!--/gc-->', f'<!--gc-->{gc}<!--/gc-->', s)
    s = re.sub(r'<!--lc:([a-z-]+)-->\d+<!--/lc-->', lambda m: f'<!--lc:{m.group(1)}-->{city_count(m.group(1))}<!--/lc-->', s)
    s = re.sub(r'<li><b>[\d,]+</b> local businesses</li>', f'<li><b>{c["businesses"]}</b> local businesses</li>', s)
    s = re.sub(r'<li><b>[\d,]+</b> licenses checked monthly</li>', f'<li><b>{c["licenses"]}</b> licenses checked monthly</li>', s)
    s = re.sub(r'<li><b>\d+</b> cities plus Western Arizona</li>', f'<li><b>{c["cities"]}</b> cities plus Western Arizona</li>', s)
    s = re.sub(r'[\d,]+ local businesses across \d+ Arizona cities plus Western Arizona',
               f'{c["businesses"]} local businesses across {c["cities"]} Arizona cities plus Western Arizona', s)
    s = re.sub(r'<p>[\d,]+ ROC-licensed landscapers\.</p>', f'<p>{c["landscapers"]} ROC-licensed landscapers.</p>', s)
    return s


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import build_search_extra
    print('search-extra.json:', build_search_extra.build(), 'businesses')
    c = count()
    home = open('index.html', encoding='utf-8').read()
    new = apply(c, home)
    print('counts:', c)
    if '--check' in sys.argv:
        print('homepage is', 'UP TO DATE' if new == home else 'STALE')
        sys.exit(0 if new == home else 1)
    list_page()
    gp='guides/index.html'; gt=open(gp,encoding='utf-8').read(); gc=len(glob.glob('guides/*/index.html')); gt2=re.sub(r'<!--gc-->\d+<!--/gc-->', f'<!--gc-->{gc}<!--/gc-->', gt)
    if gt2!=gt: open(gp,'w',encoding='utf-8').write(gt2)
    if new != home:
        open('index.html', 'w', encoding='utf-8').write(new)
        print('index.html updated')
    else:
        print('index.html already up to date')
