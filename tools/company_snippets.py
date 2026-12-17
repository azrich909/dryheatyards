"""Give each company page a unique meta description from its own ROC facts.
Only rewrites descriptions still using the generic template. Safe to re-run."""
import re, glob, html, sys
GENERIC = "Services, contact info, and license details."
changed = skipped = 0
for f in sorted(glob.glob('company/*/index.html')):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    g = re.match(r'(.*?) is an? ROC-licensed (.+?) serving (.+?), Arizona\. ', html.unescape(m.group(1))) if m else None
    if not g:
        skipped += 1; continue
    old = m.group(1)
    body = re.sub(r'<script.*?</script>|<style.*?</style>', '', s[s.find('<main'):], flags=re.S)
    txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', body)))
    name, kind, city = g.group(1), g.group(2), g.group(3)
    roc = re.search(r'ROC license #(\d+)(?: \(([A-Z0-9\-]+)\))?', txt)
    since = re.search(r'licensed since ([A-Z][a-z]+ \d{4})', txt)
    checked = re.search(r'License checked ([A-Z][a-z]{2} \d{4})', txt)
    sv = re.search(r' Services (.+?) (?:How |Similar |More |Compare |Nearby |Is this )', txt)
    services = []
    if sv:
        services = [x.strip() for x in re.split(r'\s{1}(?=[A-Z])', sv.group(1)) if x.strip()]
    parts = [f"{name}{' (' + city + ', AZ)' if city else ''}:"]
    if roc:
        lic = f"ROC license #{roc.group(1)}" + (f" ({roc.group(2)})" if roc.group(2) else '')
        parts.append(lic + (f", licensed since {since.group(1)}" if since else '') + '.')
    if checked:
        parts.append(f"Checked {checked.group(1)}.")
    pk = re.search(r'\((pool [^)]+)\)', kind)
    tail = (pk.group(1)[0].upper() + pk.group(1)[1:] + ". Phone and license details.") if pk else "Phone, services and license details."
    d = ' '.join(parts + [tail])
    if len(d) > 160:
        d = ' '.join(parts[:2] + [tail])
    if len(d) > 160:
        d = d[:157].rsplit(' ', 1)[0] + '…'
    if not roc:
        skipped += 1; continue
    new = html.escape(d, quote=True)
    s2 = s.replace(f'content="{old}"', f'content="{new}"')
    if s2 != s:
        if '--dry' not in sys.argv:
            open(f, 'w', encoding='utf-8').write(s2)
        changed += 1
        if changed <= 6: print(len(d), d)
print('changed', changed, 'skipped', skipped)
