"""Dec 18, 2026: new header (4 dropdowns + house Home + Verify a Pro), mobile drawer
with ZIP search and accordions, 4-column footer. All menu links are plain <a href>
tags in the HTML, so search engines can crawl them without JavaScript.
Run from the repo root: python3 tools/apply_nav1218.py
"""
import glob, re

def menus(P, H):
    V = H + '#verify'
    return [
        ('Find a Pro', ['services', 'tree-service', 'pest-control', 'scorpion-control', 'pools', 'weed-control', 'search', 'top-rated', 'company', 'how-we-verify'], [
            ('Services', [
                ('Landscaping', 'landscapers/'),
                ('Artificial turf', 'services/artificial-turf/'),
                ('Pavers &amp; hardscape', 'services/pavers-hardscape/'),
                ('Irrigation &amp; drip', 'services/irrigation/'),
                ('Tree &amp; palm service', 'tree-service/'),
                ('Pest control', 'pest-control/'),
                ('Scorpion control', 'scorpion-control/'),
                ('Weed control', 'weed-control/'),
                ('Pools', 'pools/'),
            ]),
            ('Quick shortcuts', [
                ('Top Rated picks', 'top-rated/'),
                ('Verify a license', V),
                ('Search all pros', 'search/'),
                ('How we choose businesses', 'how-we-verify/'),
            ]),
        ]),
        ('Yard Guides', ['guides', 'book', 'yard-problems', 'this-month', 'yard-of-the-month'], [
            ('Care &amp; maintenance', [
                ('All guides', 'guides/'),
                ('Fix a yard problem', 'yard-problems/'),
                ('Weeds in rock yards', 'guides/weeds-in-rock-yards-arizona/'),
                ('Watering desert plants', 'guides/how-to-water-desert-plants/'),
                ('Best trees for Arizona', 'guides/best-trees-for-arizona-yards/'),
                ('Low-maintenance yards', 'guides/low-maintenance-desert-landscaping-arizona/'),
            ]),
            ('Seasonal checklists', [
                ("This month's yard to-do list", 'this-month/'),
                ('Frost protection', 'guides/frost-protection-arizona-plants/'),
                ('When to put down pre-emergent', 'weed-control/pre-emergent/'),
                ('Monsoon storm cleanup', 'guides/monsoon-storm-cleanup-arizona/'),
                ('Yard of the Month', 'yard-of-the-month/'),
            ]),
            ('Our handbooks', [
                ('Arizona Desert Yard Handbook', 'book/'),
            ]),
        ]),
        ('Tools &amp; Costs', ['rock-calculator', 'yard-planner', 'costs', 'rock-yards', 'nurseries', 'gear'], [
            ('Free tools', [
                ('Rock calculator', 'rock-calculator/'),
                ('Arizona Yard Planner', 'yard-planner/'),
                ('What Arizona homeowners paid', 'costs/'),
                ('Grass removal rebates', 'guides/arizona-grass-removal-rebates/'),
            ]),
            ('Supplies', [
                ('Rock yards &amp; landscape supply', 'rock-yards/'),
                ('Plant nurseries', 'nurseries/'),
                ('Yard tools &amp; gear', 'gear/'),
            ]),
        ]),
        ('For Pros', ['for-pros', 'add-your-business', 'verified-pro', 'badge'], [
            ('For Arizona businesses', [
                ('Add a free listing', 'add-your-business/'),
                ('Featured placement ($29/mo)', 'for-pros/#featured'),
                ('Verified Pro badge ($9/mo)', 'verified-pro/'),
                ('Pro account login', 'https://billing.stripe.com/p/login/9B6cN5c354xVgoAf8V0Ba00'),
            ]),
        ]),
    ]

def header(P, H, path, search_html):
    sec = path.split('/')[0] if '/' in path else ''
    here = '/' + (path[:-10] if path.endswith('index.html') else path)
    out = []
    for n, (label, secs, groups) in enumerate(menus(P, H), 1):
        on = ' on' if sec in secs else ''
        g = []
        for gh, links in groups:
            li = []
            for t, u in links:
                full = u if u.startswith(('http', H)) else P + u
                cur = ' aria-current="page"' if ('/' + u) == here else ''
                ext = ' target="_blank" rel="noopener"' if u.startswith('http') else ''
                li.append(f'<li><a href="{full}"{cur}{ext}>{t}</a></li>')
            g.append(f'<div class="ddg"><p class="ddh">{gh}</p><ul>{"".join(li)}</ul></div>')
        out.append(f'<li class="dd{on}"><button type="button" class="ddb" aria-expanded="false" aria-controls="dd{n}">{label}</button><div class="ddp" id="dd{n}">{"".join(g)}</div></li>')
    home_cur = ' aria-current="page"' if here == '/' else ''
    return (
        '<header class="top dhh"><div class="wrap">'
        f'<a class="logo" href="{H}" aria-label="Dry Heat Yards home"><img src="{P}assets/img/logo-header.webp?v=3" alt="DryHeatYards.com" width="420" height="180"></a>'
        '<nav class="dnav" id="dnav" aria-label="Main menu"><button type="button" class="dclose" aria-label="Close menu">&times;</button>'
        f'<form class="dzip" action="{P}search/" method="get" role="search"><label for="dzip-q">Find pros by ZIP code</label><div class="dzipr"><input id="dzip-q" name="q" type="search" inputmode="numeric" placeholder="e.g. 85383" autocomplete="postal-code"><button type="submit">Search</button></div></form>'
        f'<ul class="dlist"><li class="dhome-li"><a class="dhome" href="{H}"{home_cur}>Home</a></li><li class="dland{" on" if sec == "landscapers" else ""}"><a class="dlink" href="{P}landscapers/">Landscapers</a></li>{"".join(out)}</ul>'
        f'<a class="dcta dcta-m" href="{H}#verify">Verify a Pro</a>'
        '</nav>'
        f'{search_html}'
        f'<a class="dcta dcta-d" href="{H}#verify">Verify a Pro</a>'
        '<button class="dburger" type="button" aria-expanded="false" aria-controls="dnav" aria-label="Open menu"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#1f2421" stroke-width="2" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg><span>Menu</span></button>'
        '</div></header>'
    )

def footer_cols(P):
    def col(h, links):
        li = ''.join(f'<li><a href="{P}{u}"{extra}>{t}</a></li>' for t, u, extra in links)
        return f'<div><h3 class="fh">{h}</h3><ul>{li}</ul></div>'
    return ('<div class="cols dfc">'
        + col('Major cities', [(c.title(), f'landscapers/{c}/', '') for c in ['phoenix', 'tucson', 'mesa', 'chandler', 'gilbert', 'glendale']] + [('All cities', 'landscapers/', '')])
        + col('Core services', [('Landscapers', 'landscapers/', ''), ('Tree &amp; palm service', 'tree-service/', ''), ('Pools', 'pools/', ''), ('Pest control', 'pest-control/', ''), ('Scorpion control', 'scorpion-control/', ''), ('Weed control', 'weed-control/', '')])
        + col('Homeowner tools', [('Yard care guides', 'guides/', ''), ('Rock calculator', 'rock-calculator/', ''), ('What homeowners paid', 'costs/', ''), ('Monthly newsletter', 'newsletter/', ''), ('Deals &amp; discounts', 'deals/', ''), ('En español', 'es/', ' lang="es"')])
        + col('Company &amp; pros', [('About &amp; how we verify', 'about/', ''), ('List your business', 'add-your-business/', ''), ('Pro plans', 'for-pros/', ''), ('Contact', 'contact/', ''), ('Privacy', 'privacy/', ''), ('Terms', 'terms/', '')])
        + '</div>')

def footer_brand(P, H, vet, fb):
    return (f'<div class="dfb"><a class="logo" href="{H}" aria-label="Dry Heat Yards home"><img src="{P}assets/img/logo-footer.webp?v=3" alt="DryHeatYards.com" width="373" height="160" class="flogo" loading="lazy"></a>'
            f'{vet}<p class="dfb-l">{fb}<a href="{P}about/rich-moon/" style="color:inherit">Meet the founder</a></p></div>')

def run():
    files = sorted(f for f in glob.glob('**/*.html', recursive=True))
    n = 0
    for f in files:
        s = open(f, encoding='utf-8').read()
        m = re.search(r'<header class="top">.*?</header>', s, re.S)
        ft = re.search(r'<footer>.*?</footer>', s, re.S)
        if not m or not ft:
            print('skip', f); continue
        h = m.group(0)
        logo = re.search(r'<a class="logo" href="([^"]*)"', h).group(1)
        P = '' if logo == './' else logo
        H = logo
        srch = re.search(r'<a class="hsearch".*?</a>', h, re.S).group(0)
        s = s.replace(h, header(P, H, f, srch), 1)
        fo = ft.group(0)
        cols = re.search(r'<div class="cols">.*?</div>\s*(?=<div class="morefrom")', fo, re.S).group(0)
        vet = re.search(r'<p class="vet">.*?</p>', cols, re.S).group(0)
        fbm = re.search(r'<p><a href="https://www.facebook.com/dryheatyards".*?</a></p>', cols, re.S)
        fb = fbm.group(0)[3:-4] + ' · ' if fbm else ''
        new = fo.replace(cols, footer_cols(P) + footer_brand(P, H, vet, fb), 1)
        new = re.sub(r'<p class="aimade".*?</p>', '', new, flags=re.S)
        s = s.replace(fo, new, 1)
        s = s.replace('style.css?v=r1216F', 'style.css?v=r1218N').replace('style.css?v=r1215F', 'style.css?v=r1218N').replace('site.js?v=b199', 'site.js?v=b200')
        open(f, 'w', encoding='utf-8').write(s)
        n += 1
    print('updated', n, 'of', len(files))

if __name__ == '__main__':
    run()
