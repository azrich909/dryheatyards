#!/usr/bin/env python3
"""Build assets/search-extra.json: businesses that are not in listings.json / pools.json
(pest, scorpion, weed, tree service, nurseries, rock yards), read from their city pages,
so /search/ can find them. Run after any change to those pages (update_counts.py runs it)."""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CATS = {'pest-control': 'pest-control', 'scorpion-control': 'scorpion-control', 'weed-control': 'weed-control',
        'tree-service': 'tree-service', 'nurseries': 'nursery', 'rock-yards': 'rock-yard'}


def txt(x):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<svg.*?</svg>', '', x, flags=re.S))).split())


def build():
    known = set()
    for f in ('assets/listings.json', 'assets/pools.json'):
        for r in json.load(open(f)):
            known.add(r.get('tel'))
    recs = {}
    for top, key in CATS.items():
        for f in sorted(glob.glob(f'{top}/*/index.html')) + [f'{top}/index.html']:
            if not os.path.exists(f):
                continue
            parts = f.split('/')
            city = parts[1] if len(parts) == 3 else None
            s = open(f, encoding='utf-8').read()
            for card in re.findall(r'<article\b.*?</article>', s, re.S):
                t = re.search(r'href="tel:\+?1?(\d{10})"', card)
                n = re.search(r'<h3[^>]*>(.*?)</h3>', card, re.S)
                if not t or not n or t.group(1) in known:
                    continue
                tel = t.group(1)
                r = recs.setdefault(tel, dict(name=txt(n.group(1)), cities=[], svc=[], tel=tel,
                                              phone=f'({tel[:3]}) {tel[3:6]}-{tel[6:]}', maint=False))
                if city and city != 'western-arizona' and city not in r['cities']:
                    r['cities'].append(city)
                if key not in r['svc']:
                    r['svc'].append(key)
                w = re.search(r'class="btn btn-ghost" href="(https?://[^"]+)"', card)
                if w and 'web' not in r:
                    r['web'] = html.unescape(w.group(1))
                rt = re.search(r'<b>(\d\.\d)</b>\s*<span class="rc">\(([\d,]+) Google', card)
                if rt and 'rating' not in r:
                    r['rating'] = rt.group(1); r['reviews'] = int(rt.group(2).replace(',', ''))
                b = re.search(r'<span class="badge[^"]*">(.*?)</span>', card, re.S)
                if b and 'lic' not in r and re.search(r'Licens|ROC|Ag', txt(b.group(1))):
                    r['lic'] = txt(b.group(1))
                    m = re.search(r'ROC[^#]*#\s?(\d{5,7})', r['lic'])
                    if m:
                        r['roc'] = m.group(1)
                based = re.search(r'<span>(Based in [^<]+)</span>', card)
                tags = [txt(x) for x in re.findall(r'<span class="tag">(.*?)</span>', card, re.S)]
                if 'desc' not in r:
                    r['desc'] = '. '.join(x for x in [based.group(1) if based else '', ', '.join(tags)] if x)
    out = sorted(recs.values(), key=lambda r: (-(r.get('reviews') or 0)))
    for r in out:
        if not r['cities']:
            r['cities'] = []
    json.dump(out, open('assets/search-extra.json', 'w', encoding='utf-8'), separators=(',', ':'))
    return len(out)


if __name__ == '__main__':
    print('search-extra.json:', build(), 'businesses')
