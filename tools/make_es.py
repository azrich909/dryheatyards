#!/usr/bin/env python3
"""Build the Spanish (es) pages for Dry Heat Yards from tools/es_content.py.

Run from the repo root:  python3 tools/make_es.py
- Uses guides/frost-protection-arizona-plants/ as the page frame (header, nav, footer).
- Writes es/guias/<slug>/, es/guias/, es/<city>/ and links them from es/.
- Adds hreflang pairs and a "Leer en español" link to each English twin.
Re-running is safe: it rewrites the Spanish pages and only adds markers to English pages once.
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from es_content import GUIDES, CITIES, CATS

SITE = 'https://dryheatyards.com'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FRAME_PATH = '/guides/frost-protection-arizona-plants/'
frame = open(FRAME_PATH.strip('/') + '/index.html', encoding='utf-8').read()


def absolutize(doc, base):
    """Turn relative href/src/srcset URLs into root-absolute ones, resolved against base (a /dir/ path)."""
    def res(u):
        if re.match(r'^(https?:|mailto:|tel:|#|/|data:|javascript:)', u):
            return u
        parts = base.strip('/').split('/') if base.strip('/') else []
        path, _, frag = u.partition('#')
        path, _, q = path.partition('?')
        for seg in path.split('/'):
            if seg == '..':
                parts = parts[:-1]
            elif seg in ('', '.'):
                continue
            else:
                parts.append(seg)
        out = '/' + '/'.join(parts)
        if path.endswith('/') or path == '' or path.endswith('..'):
            out = out.rstrip('/') + '/'
        return out + (('?' + q) if q else '') + (('#' + frag) if frag else '')
    doc = re.sub(r'(\s(?:href|src))="([^"]*)"', lambda m: f'{m.group(1)}="{res(m.group(2))}"', doc)
    doc = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + ', '.join(' '.join([res(p.strip().split(' ')[0])] + p.strip().split(' ')[1:]) for p in m.group(1).split(',')) + '"', doc)
    return doc


FRAME = absolutize(frame, FRAME_PATH)
HEAD_END = FRAME.index('</head>')
MAIN_A = FRAME.index('<main')
MAIN_B = FRAME.index('</main>') + len('</main>')


def fit_desc(d, n=160):
    if len(d) <= n: return d
    cut = max(d.rfind('. ', 0, n), d.rfind(', ', 0, n))
    return d[:cut].rstrip(',') + '.'

def page(path, title, desc, main, alt_en=None, ld=None):
    if len(title) > 65: title = title.replace(' | Dry Heat Yards', '')
    desc = fit_desc(desc)
    head = FRAME[:HEAD_END]
    head = re.sub(r'<html[^>]*>', '<html lang="es">', head, count=1)
    head = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description"[^>]*>', f'<meta name="description" content="{html.escape(desc)}">', head, count=1)
    head = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{SITE}{path}">', head, count=1)
    head = re.sub(r'<meta property="og:title"[^>]*>', f'<meta property="og:title" content="{html.escape(title)}">', head, count=1)
    head = re.sub(r'<meta property="og:description"[^>]*>', f'<meta property="og:description" content="{html.escape(desc)}">', head, count=1)
    head = re.sub(r'<meta property="og:url"[^>]*>', f'<meta property="og:url" content="{SITE}{path}">', head, count=1)
    head = re.sub(r'<link rel="alternate" hreflang[^>]*>', '', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    alts = ''
    if alt_en:
        alts = (f'<link rel="alternate" hreflang="en" href="{SITE}{alt_en}"><link rel="alternate" hreflang="es" href="{SITE}{path}">'
                f'<link rel="alternate" hreflang="x-default" href="{SITE}{alt_en}">')
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    doc = head + alts + lds + FRAME[HEAD_END:MAIN_A] + main + FRAME[MAIN_B:]
    # The frame's page-specific widgets after </main> are kept (footer etc.). Drop the frame's freeze-gear section if present.
    doc = re.sub(r'<section class="wdh2" id="freeze-gear">.*?</section>', '', doc, flags=re.S)
    out = path.strip('/') + '/index.html'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(doc)


def crumbs(items):
    return '<div class="crumbs">' + ' / '.join(f'<a href="{h}">{html.escape(t)}</a>' if h else html.escape(t) for h, t in items) + '</div>'


def bc_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        dict({'@type': 'ListItem', 'position': i + 1, 'name': t}, **({'item': SITE + h} if h else {})) for i, (h, t) in enumerate(items)]}


def count_cards(path):
    f = path.strip('/') + '/index.html'
    if not os.path.exists(f):
        return 0
    t = open(f, encoding='utf-8').read()
    m = re.search(r'(\d+) licensed landscaping companies side by side', t)
    if path.startswith('/landscapers/') and m:
        return int(m.group(1))
    return len([c for c in re.findall(r'<article\b.*?</article>', t, re.S) if 'href="tel:' in c])


def faq_from(body):
    qs = re.findall(r'<summary>(.*?)</summary><p>(.*?)</p>', body, re.S) or re.findall(r'<h3>([^<]*\?)</h3><p>(.*?)</p>', body, re.S)
    if not qs:
        return None
    strip = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': 'es',
            'mainEntity': [{'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in qs]}


CARD_CSS = ('<style id="esg">.esg{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px;margin:18px 0}'
            '.esg a{display:flex;flex-direction:column;background:#fff;border:1px solid #e3dacb;border-radius:12px;overflow:hidden;text-decoration:none!important;color:#1d2420;box-shadow:0 6px 18px rgba(31,59,45,.08)}'
            '.esg a:hover{box-shadow:0 12px 28px rgba(31,59,45,.16)}.esg img{width:100%;aspect-ratio:16/10;height:auto;object-fit:cover;display:block}'
            '.esg .b{padding:12px 16px 16px}.esg h3{font-family:Bitter,serif;color:#1f4d2e;font-size:1.1rem;margin:0 0 6px}.esg p{margin:0;font-size:.92rem;color:#4a463e}'
            '.escat{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:14px 0}.escat a{display:block;background:#fff;border:1px solid #e3dacb;border-radius:12px;padding:14px 16px;text-decoration:none!important;color:#1d2420}'
            '.escat b{display:block;color:#1f4d2e;font-size:1.05rem;margin-bottom:4px}.escat span{font-size:.92rem;color:#4a463e}.escat a:hover{border-color:#1f4d2e}</style>')


def card_img(g):
    p = f'/assets/img/gcover/{g["img"]}.webp'
    if not os.path.exists(p.lstrip('/')):
        p = '/assets/img/scorpion-hero-400.webp' if g['img'] == 'scorpion' else '/assets/img/og-dryheatyards.jpg'
    import hashlib
    return p + '?v=' + hashlib.md5(open(p.lstrip('/'), 'rb').read()).hexdigest()[:8]


# ---- guides ----
for g in GUIDES:
    path = f'/es/guias/{g["slug"]}/'
    bc = [('/es/', 'Inicio'), ('/es/guias/', 'Guías'), (None, g['crumb'])]
    t, d, links = g['pro']
    probox = (f'<div class="probox" style="background:#fff;border:1px solid var(--line,#d9cfbd);border-left:5px solid #1a7f37;border-radius:14px;padding:16px 20px;margin:28px 0">'
              f'<h2 style="margin:0 0 6px;font-size:1.15rem">{html.escape(t)}</h2><p style="margin:0 0 10px">{html.escape(d)} Las listas están en inglés; los teléfonos y licencias son los mismos.</p>'
              f'<p style="margin:0">' + ' · '.join(f'<a href="{h}">{html.escape(n)}</a>' for n, h in links) + '</p></div>')
    others = ''.join(f'<li><a href="/es/guias/{x["slug"]}/">{html.escape(x["title"].split(":")[0])}</a></li>' for x in GUIDES if x is not g)
    main = (f'<main id="main" lang="es"><div class="phead"><div class="wrap">{crumbs(bc)}<h1>{html.escape(g["title"])}</h1>'
            f'<p class="note" style="margin:8px 0 0"><a href="{g["en"]}" lang="en" hreflang="en">Read in English</a></p></div></div>'
            f'<section class="block"><div class="wrap prose">{g["body"]}{probox}'
            f'<div class="box" style="margin:28px 0;padding:18px 20px"><h2 style="margin:0 0 8px;font-size:1.15rem">Más guías en español</h2><ul style="margin:0">{others}</ul>'
            f'<p style="margin:10px 0 0"><a href="/es/guias/">Todas las guías en español</a> · <a href="/es/">Profesionales por ciudad</a></p></div>'
            f'<p class="note">{html.escape(g["note"])} Las fuentes de esta guía están en la <a href="{g["en"]}" lang="en">versión en inglés</a>.</p></div></section></main>')
    ld = [bc_ld([(h or path, t2) for h, t2 in bc])]
    f = faq_from(g['body'])
    if f:
        ld.append(f)
    page(path, f'{g["seo"]} | Dry Heat Yards', g['desc'], main, alt_en=g['en'], ld=ld)

# ---- guides index ----
cards = ''.join(f'<a href="/es/guias/{g["slug"]}/"><img src="{card_img(g)}" alt="" width="480" height="300" loading="lazy"><div class="b"><h3>{html.escape(g["title"].split(":")[0])}</h3><p>{html.escape(g["card"])}</p></div></a>' for g in GUIDES)
bc = [('/es/', 'Inicio'), (None, 'Guías')]
page('/es/guias/', 'Guías de jardinería en español para Arizona | Dry Heat Yards',
     'Guías gratis en español para propietarios en Arizona: fugas de agua, maleza en la roca, heladas y escorpiones, basadas en fuentes oficiales de Arizona.',
     f'<main id="main" lang="es"><div class="phead"><div class="wrap">{crumbs(bc)}<h1>Guías para jardines de Arizona</h1><p>Consejos claros para jardines del desierto. Cada guía también está disponible en inglés.</p></div></div>'
     f'<section class="block"><div class="wrap">{CARD_CSS}<div class="esg">{cards}</div><p><a href="/guides/" lang="en">All guides in English &rarr;</a></p></div></section></main>',
     ld=[bc_ld([('/es/', 'Inicio'), ('/es/guias/', 'Guías')])])

# ---- city pages ----
for c in CITIES:
    path = f'/es/{c["slug"]}/'
    bc = [('/es/', 'Inicio'), (None, c['name'])]
    tiles = ''
    for cat, name, sub in CATS:
        p = f'/{cat}/{c["slug"]}/'
        n = count_cards(p)
        if n:
            tiles += f'<a href="{p}"><b>{html.escape(name)}</b><span>{n} en la lista · {html.escape(sub)}</span></a>'
    gl = ''.join(f'<li><a href="/es/guias/{g["slug"]}/">{html.escape(g["title"].split(":")[0])}</a></li>' for g in GUIDES)
    main = (f'<main id="main" lang="es"><div class="phead"><div class="wrap">{crumbs(bc)}<h1>Profesionales de jardinería con licencia en {html.escape(c["name"])}</h1><p>{html.escape(c["intro"])}</p></div></div>'
            f'<section class="block"><div class="wrap">{CARD_CSS}<h2>Elija un servicio</h2>'
            f'<p>Cada lista muestra negocios locales con su teléfono. Usted llama directamente: no hay formularios ni cargos por cliente. Las listas están en inglés, pero los teléfonos y las licencias son los mismos.</p>'
            f'<div class="escat">{tiles}</div>'
            f'<h2 style="margin-top:28px">Antes de contratar</h2><ul>'
            f'<li>En Arizona, un trabajo de jardinería de $1,000 o más en mano de obra y materiales normalmente requiere un contratista con licencia del <b>ROC</b> (Registrar of Contractors). Verifique la licencia en azroc.gov.</li>'
            f'<li>Quien rocía herbicidas o trata plagas y escorpiones por pago necesita licencia del <b>Departamento de Agricultura de Arizona</b>.</li>'
            f'<li>Pida 2 o 3 cotizaciones por escrito, pida comprobante de seguro y nunca pague todo por adelantado.</li></ul>'
            f'<h2 style="margin-top:28px">Guías en español</h2><ul>{gl}</ul>'
            f'<p class="note" style="margin-top:22px">¿Tiene un negocio de jardinería en {html.escape(c["name"])}? <a href="/es/anunciar/">Anúncielo gratis</a>.</p>'
            f'</div></section></main>')
    page(path, f'Jardineros con licencia en {c["name"]}, Arizona | Dry Heat Yards',
         f'Directorio gratis de jardineros con licencia del ROC, control de maleza, escorpiones, plagas y piscinas en {c["name"]}, Arizona. Llame directamente, sin cargos por cliente.',
         main, ld=[bc_ld([('/es/', 'Inicio'), (path, c['name'])])])

# ---- link from /es/ ----
hub = 'es/index.html'
t = open(hub, encoding='utf-8').read()
block = ('<!--esx:s--><section class="block" lang="es"><div class="wrap"><h2>Guías en español</h2><ul>'
         + ''.join(f'<li><a href="/es/guias/{g["slug"]}/">{html.escape(g["title"].split(":")[0])}</a></li>' for g in GUIDES)
         + '</ul><h2>Profesionales por ciudad</h2><p>' + ' · '.join(f'<a href="/es/{c["slug"]}/">{html.escape(c["name"])}</a>' for c in CITIES)
         + '</p></div></section><!--esx:e-->')
if '<!--esx:s-->' in t:
    t = re.sub(r'<!--esx:s-->.*?<!--esx:e-->', block, t, flags=re.S)
else:
    t = t.replace('</main>', block + '</main>', 1)
open(hub, 'w', encoding='utf-8').write(t)

# ---- English twins: hreflang + "Leer en español" ----
for g in GUIDES:
    f = g['en'].strip('/') + '/index.html'
    t = open(f, encoding='utf-8').read()
    es = f'/es/guias/{g["slug"]}/'
    t = re.sub(r'<!--esalt-->.*?<!--/esalt-->', '', t, flags=re.S)
    alt = (f'<!--esalt--><link rel="alternate" hreflang="en" href="{SITE}{g["en"]}"><link rel="alternate" hreflang="es" href="{SITE}{es}">'
           f'<link rel="alternate" hreflang="x-default" href="{SITE}{g["en"]}"><!--/esalt-->')
    t = t.replace('</head>', alt + '</head>', 1)
    t = re.sub(r'<!--eslink-->.*?<!--/eslink-->', '', t, flags=re.S)
    t = re.sub(r'(<h1[^>]*>.*?</h1>)', lambda m: m.group(1) + f'<!--eslink--><p class="note" style="margin:8px 0 0"><a href="{es}" lang="es" hreflang="es">Leer en español</a></p><!--/eslink-->', t, count=1, flags=re.S)
    open(f, 'w', encoding='utf-8').write(t)

print('Spanish pages:', len(GUIDES), 'guides,', len(CITIES), 'cities, plus /es/guias/')

# Spanish menu (Dec 18, 2026)
import subprocess, sys
subprocess.run([sys.executable, "tools/apply_es_nav1218.py"], check=True)
