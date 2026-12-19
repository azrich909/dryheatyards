"""Dec 18, 2026: Spanish header for the /es/ pages (the English header from
apply_nav1218.py is swapped for this one). make_es.py runs this at the end.
Run from the repo root: python3 tools/apply_es_nav1218.py
"""
import glob, re

CITIES = [('Phoenix', 'phoenix'), ('Tucson', 'tucson'), ('Yuma', 'yuma')]
GUIDES = [
    ('Proteger plantas de la helada', 'como-proteger-plantas-de-la-helada-arizona'),
    ('Detectar una fuga de agua', 'como-saber-si-tiene-una-fuga-de-agua-arizona'),
    ('Escorpiones en Arizona', 'escorpiones-en-arizona'),
    ('Maleza en jardines de roca', 'como-eliminar-la-maleza-en-jardines-de-roca-arizona'),
]


def header(here):
    def li(t, u):
        cur = ' aria-current="page"' if u == here else ''
        return f'<li><a href="{u}"{cur}>{t}</a></li>'
    menus = [
        ('Ciudades', any(here == f'/es/{c}/' for _, c in CITIES),
         [('Profesionales por ciudad', [(n, f'/es/{c}/') for n, c in CITIES] + [('Todas las ciudades (en inglés)', '/landscapers/')])]),
        ('Guías', here.startswith('/es/guias/'),
         [('Guías en español', [(t, f'/es/guias/{g}/') for t, g in GUIDES] + [('Todas las guías', '/es/guias/')])]),
        ('Para negocios', here.startswith('/es/anunciar/'),
         [('Para negocios en Arizona', [('Anuncie su negocio gratis', '/es/anunciar/'), ('Planes para profesionales (en inglés)', '/for-pros/')])]),
    ]
    dds = ''
    for n, (label, on, groups) in enumerate(menus, 1):
        g = ''.join(f'<div class="ddg"><p class="ddh">{gh}</p><ul>{"".join(li(t, u) for t, u in links)}</ul></div>' for gh, links in groups)
        dds += f'<li class="dd{" on" if on else ""}"><button type="button" class="ddb" aria-expanded="false" aria-controls="dd{n}">{label}</button><div class="ddp" id="dd{n}">{g}</div></li>'
    home_cur = ' aria-current="page"' if here == '/es/' else ''
    return (
        '<header class="top dhh"><div class="wrap">'
        '<a class="logo" href="/es/" aria-label="Dry Heat Yards, inicio"><img src="/assets/img/logo-header.webp?v=3" alt="DryHeatYards.com" width="420" height="180"></a>'
        '<nav class="dnav" id="dnav" aria-label="Menú principal"><button type="button" class="dclose" aria-label="Cerrar menú">&times;</button>'
        '<form class="dzip" action="/search/" method="get" role="search"><label for="dzip-q">Buscar por código postal</label><div class="dzipr"><input id="dzip-q" name="q" type="search" inputmode="numeric" placeholder="Ej. 85383" autocomplete="postal-code"><button type="submit">Buscar</button></div></form>'
        f'<ul class="dlist"><li class="dhome-li"><a class="dhome" href="/es/"{home_cur}>Inicio</a></li>{dds}<li class="dland"><a class="dlink" href="/" lang="en" hreflang="en">English</a></li></ul>'
        '<a class="dcta dcta-m" href="/es/anunciar/">Anuncie su negocio</a></nav>'
        '<a class="hsearch" href="/search/" aria-label="Buscar en el sitio" title="Buscar" style="display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:999px;background:#fff;border:2px solid #1f3b2d;color:#1f3b2d;flex:none;margin:0 6px"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg></a>'
        '<a class="dcta dcta-d" href="/es/anunciar/">Anuncie su negocio</a>'
        '<button class="dburger" type="button" aria-expanded="false" aria-controls="dnav" aria-label="Abrir menú" data-l-open="Abrir menú" data-l-close="Cerrar menú"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#1f2421" stroke-width="2" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg><span>Menú</span></button>'
        '</div></header>'
    )


def run():
    n = 0
    for f in sorted(glob.glob('es/**/*.html', recursive=True)):
        s = open(f, encoding='utf-8').read()
        m = re.search(r'<header class="top[^"]*">.*?</header>', s, re.S)
        if not m:
            print('skip', f); continue
        here = '/' + f[:-len('index.html')]
        s = s.replace(m.group(0), header(here), 1)
        open(f, 'w', encoding='utf-8').write(s)
        n += 1
    print('Spanish headers:', n)


if __name__ == '__main__':
    run()
